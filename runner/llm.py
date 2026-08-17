"""Anthropic API wrapper with model-tier routing and optional web search."""
import os, re, json, pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = yaml.safe_load((ROOT / "config.yaml").read_text())

_client = None

def client():
    global _client
    if _client is None:
        import anthropic
        key = os.environ.get(CONFIG["api_key_env"])
        if not key:
            raise RuntimeError(
                f"Set {CONFIG['api_key_env']} in your environment "
                "(https://docs.claude.com/en/api/overview)")
        _client = anthropic.Anthropic(api_key=key)
    return _client

def call(tier: str, system: str, messages, search: bool = False,
         long: bool = False) -> str:
    """messages: str (single user turn) or list of {role, content}."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    kwargs = dict(
        model=CONFIG["models"][tier],
        max_tokens=CONFIG["max_tokens"]["long" if long else "default"],
        system=system,
        messages=messages,
    )
    if search:
        kwargs["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]
    resp = client().messages.create(**kwargs)
    return "\n".join(b.text for b in resp.content if getattr(b, "type", "") == "text")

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
