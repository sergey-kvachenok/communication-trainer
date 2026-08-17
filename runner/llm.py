"""Provider-agnostic LLM wrapper: model-tier routing + optional web search.

Nothing else in this codebase knows which company serves the models. All of it
is decided in config.yaml:

    provider:    gemini | anthropic | openai      # openai = any OpenAI-compatible
    api_key_env: LLM_API_KEY                      # any env var name you like
    base_url:    https://...                      # openai provider only
    models:      {cheap: ..., mid: ..., strong: ...}

Callers only ever use call(tier, system, messages, search=, long=) and get a
string back. Swapping providers is a config edit, not a code edit.

CLI helpers:
    python runner/llm.py check     smoke-test the key + all three tiers
    python runner/llm.py models    list model IDs your key can actually see
"""
import os, re, json, time, pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = yaml.safe_load((ROOT / "config.yaml").read_text())

# Env vars checked, in order, when config's api_key_env is unset/empty. Generic
# name first; the vendor-specific ones are only a convenience for keys you may
# already have exported.
KEY_FALLBACKS = ["LLM_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
                 "ANTHROPIC_API_KEY", "OPENAI_API_KEY"]

_client = None


def load_env(path: pathlib.Path = None):
    """Read KEY=value lines from .env into os.environ.

    .env is gitignored, so this is where your API key lives — never in
    config.yaml, never in a shell rc file, never in a commit. Real environment
    variables win, so `LLM_API_KEY=... python runner/pipeline.py build` still
    overrides the file for a one-off.
    """
    path = path or ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:                                # blank placeholder != a key
            os.environ.setdefault(k.strip(), v)


load_env()


def provider() -> str:
    return CONFIG.get("provider", "gemini").lower()


def api_key() -> str:
    names = [CONFIG.get("api_key_env")] + KEY_FALLBACKS
    for n in names:
        if n and os.environ.get(n):
            return os.environ[n]
    want = CONFIG.get("api_key_env") or "LLM_API_KEY"
    raise RuntimeError(
        f"No API key found (config.yaml provider = {provider()}).\n"
        f"  Put it in the gitignored .env file at the repo root:\n"
        f"      {want}=your-key-here\n"
        f"  Checked, in order: "
        + ", ".join(dict.fromkeys(n for n in names if n)))


def client():
    global _client
    if _client is None:
        _client = _BUILDERS[provider()]()
    return _client


def _normalize(messages):
    """-> [{'role': 'user'|'assistant', 'content': str}]"""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    out = []
    for m in messages:
        role = "assistant" if m["role"] in ("assistant", "model") else "user"
        out.append({"role": role, "content": m["content"]})
    return out


def call(tier: str, system: str, messages, search: bool = False,
         long: bool = False) -> str:
    """messages: str (single user turn) or list of {role, content}."""
    model = CONFIG["models"][tier]
    max_tokens = CONFIG["max_tokens"]["long" if long else "default"]
    msgs = _normalize(messages)
    fn = _PROVIDERS[provider()]
    attempts = int(CONFIG.get("retries", 4))
    for i in range(attempts):
        try:
            return fn(model, system, msgs, max_tokens, search)
        except Exception as e:
            if "limit: 0" in str(e).lower():
                raise RuntimeError(
                    f"Tier '{tier}' -> model '{model}' is not available on this "
                    f"key's plan: the API reports a quota of 0.\n"
                    f"  Fix: enable billing for the key's project, or point "
                    f"'{tier}' at a model with free quota in config.yaml.\n"
                    f"  Check what your key can reach: python runner/llm.py models"
                ) from None
            if i == attempts - 1 or not _transient(e):
                raise
            wait = min(60, 4 * 2 ** i)
            print(f"  [retry] {type(e).__name__}: {str(e)[:160]} "
                  f"— waiting {wait}s ({i + 1}/{attempts - 1})")
            time.sleep(wait)


def _transient(e) -> bool:
    """Rate limits / overload / transport hiccups are worth another try.

    A quota of *zero* is not: it means this key's plan cannot call this model
    at all (e.g. Pro models have no free-tier allowance), so backing off just
    wastes minutes before the same failure. Fail fast on those instead.
    """
    s = f"{type(e).__name__} {e}".lower()
    if "limit: 0" in s:
        return False
    code = getattr(e, "code", None) or getattr(e, "status_code", None)
    if code in (408, 409, 429, 500, 502, 503, 504):
        return True
    return any(k in s for k in (
        "429", "rate limit", "resource_exhausted", "quota", "overloaded",
        "unavailable", "503", "500", "timeout", "timed out", "connection"))


# --------------------------------------------------------------------- gemini
def _gemini_client():
    from google import genai
    v = CONFIG.get("vertex") or {}
    if v.get("enabled"):
        # Vertex authenticates with Application Default Credentials, not a key:
        #     gcloud auth application-default login
        # Same Gemini models, but billed as Google Cloud (so the $300 trial
        # credit applies, unlike the AI Studio Gemini API) and covered by
        # enterprise data terms.
        return genai.Client(vertexai=True, project=v["project"],
                            location=v.get("location", "global"))
    return genai.Client(api_key=api_key())


def _gemini(model, system, msgs, max_tokens, search):
    from google.genai import types
    contents = [
        types.Content(role="model" if m["role"] == "assistant" else "user",
                      parts=[types.Part.from_text(text=m["content"])])
        for m in msgs
    ]
    cfg = types.GenerateContentConfig(
        system_instruction=system,
        max_output_tokens=max_tokens,
        tools=[types.Tool(google_search=types.GoogleSearch())] if search else None,
    )
    resp = client().models.generate_content(model=model, contents=contents,
                                            config=cfg)
    parts = []
    for cand in (resp.candidates or []):
        for p in (getattr(cand.content, "parts", None) or []):
            if getattr(p, "thought", False):      # reasoning summary, not answer
                continue
            if getattr(p, "text", None):
                parts.append(p.text)
    text = "\n".join(parts).strip()
    if not text:
        reason = getattr(resp.candidates[0], "finish_reason", "?") \
                 if resp.candidates else "no candidates"
        hint = ""
        if str(reason).endswith("MAX_TOKENS"):
            hint = ("\n  Reasoning tokens count against max_output_tokens on "
                    "Gemini 3.x — raise max_tokens in config.yaml.")
        raise RuntimeError(f"Empty reply from {model} (finish_reason={reason})"
                           f"{hint}")
    return text


# ------------------------------------------------------------------ anthropic
def _anthropic_client():
    import anthropic
    return anthropic.Anthropic(api_key=api_key())


def _anthropic(model, system, msgs, max_tokens, search):
    kwargs = dict(model=model, max_tokens=max_tokens, system=system,
                  messages=msgs)
    if search:
        kwargs["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]
    resp = client().messages.create(**kwargs)
    return "\n".join(b.text for b in resp.content
                     if getattr(b, "type", "") == "text").strip()


# --------------------------------------------------- openai / any compatible
def _openai_client():
    import openai
    return openai.OpenAI(api_key=api_key(), base_url=CONFIG.get("base_url"))


def _openai(model, system, msgs, max_tokens, search):
    if search:
        print("  [note] provider 'openai' has no web-search tool wired up; "
              "running this phase ungrounded.")
    resp = client().chat.completions.create(
        model=model, max_completion_tokens=max_tokens,
        messages=[{"role": "system", "content": system}] + msgs)
    return (resp.choices[0].message.content or "").strip()


_BUILDERS = {"gemini": _gemini_client, "anthropic": _anthropic_client,
             "openai": _openai_client}
_PROVIDERS = {"gemini": _gemini, "anthropic": _anthropic, "openai": _openai}


def list_models():
    p = provider()
    if p == "gemini":
        return [m.name.replace("models/", "") for m in client().models.list()]
    if p == "anthropic":
        return [m.id for m in client().models.list(limit=100).data]
    return [m.id for m in client().models.list().data]


def extract_json(text: str):
    """Pull the first JSON object out of a model reply."""
    m = re.search(r"```json\s*(.*?)```", text, re.S)
    raw = m.group(1) if m else None
    if raw is None:
        start = text.find("{")
        if start == -1:
            raise ValueError("No JSON found in model output")
        depth = 0
        for i, ch in enumerate(text[start:], start):
            if ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    raw = text[start:i + 1]
                    break
    return json.loads(raw)


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "models":
        for n in sorted(list_models()):
            print(n)
    elif cmd == "check":
        print(f"provider = {provider()}")
        try:
            api_key()
        except RuntimeError as e:
            print(e)
            sys.exit(1)
        print("api key  = found")
        for tier in ("cheap", "mid", "strong"):
            model = CONFIG["models"][tier]
            try:
                r = call(tier, "Reply with exactly: OK", "ping")
                print(f"  {tier:6} {model:32} {r.strip()[:40]}")
            except Exception as e:
                print(f"  {tier:6} {model:32} FAILED: {str(e)[:200]}")
    else:
        print(__doc__)
