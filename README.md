# Practice Room — conversation trainer POC (Stage 1)

Voice-based practice conversations with psychologically realistic characters,
plus honest coaching afterward. Single-user POC. The **git repo is the
database**: every workflow version, prompt, character, session transcript,
state trajectory, recording and analysis is a file in this folder.

## Privacy first

- Everything runs locally + direct calls to ONE model provider with YOUR key
  (which provider is your choice — see `config.yaml`). No other network calls,
  no telemetry, no remotes.
- `characters/**/sessions/**/audio/` contains your voice. It is gitignored by
  default so recordings never reach a remote even if you add one later.
- Do not add a remote until you decide to. `git init` alone gives you full
  local versioning.

## Setup (once)

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # then paste your key into .env
git init && git add -A && git commit -m "workflow v2 scaffold"
```

**Your API key goes in `.env` and nowhere else.** That file is gitignored, so
it cannot reach a remote even if you add one. Never put the key in
`config.yaml` — that file IS committed. A real environment variable still wins
over `.env` if you want a one-off: `LLM_API_KEY=... python runner/pipeline.py build`.

`config.yaml` owns everything vendor-specific: which `provider:` (gemini,
anthropic, or any OpenAI-compatible endpoint), which env var holds the key
(`api_key_env:`), and the model ID per tier. No code outside `runner/llm.py`
names a provider, so switching is a config edit.

```bash
python runner/llm.py models    # model IDs your key can actually reach
python runner/llm.py check     # smoke-test the key + every configured tier
```

Tiers: `cheap` (per-character research), `mid` (panel, synthesis, live actor),
`strong` (chief psychologist, assembly, critic, analyzer, session state), and
`codex`. **The codex tier is special** — its four files are built once and
reused by every character ever built, so a weak model there poisons everything
downstream permanently. It is also the cheapest thing in the system (~4 calls).
Never economise on it.

## Build character #1

```bash
python runner/pipeline.py build
```

What happens (full spec: `workflow/workflow-v2.md`):
1. **True random seed draws** (age, culture, occupation, Big Five,
   attachment, expression style) — printed and written to the build log.
   Pin fields: `python runner/pipeline.py build culture.background=Ukrainian age=34`
2. **Lazy Codex** — universal physics, cultural profile, life-texture bank,
   chemistry evidence built only if missing (cached in `codex/v1/`, reused by
   every future character).
3. Research (R1, R2 per language) -> psychologist panel (P1-P4 + chief) ->
   synthesis (biography + pressure points, appearance, voice casting, state
   engine) -> assembly (`card.json` + conflict log) -> adversarial critic.
4. Every phase's output saves to `characters/0001-*/packs/` as produced.
   **Rerunning skips existing files** — to redo a phase, delete its output
   (and downstream files) and run build again. If the previous character has
   no `card.json` it is treated as incomplete and *resumed* (original dice
   kept); delete its folder to force a fresh roll.

Character nationalities must stay **concrete** in `CULTURES` (`pipeline.py`).
The codex is cached as `culture-<nationality>.md`, so a category like
"non-European" would freeze whichever culture the first draw resolved to and
silently mislabel every later character that rolled it.

**Read `critique.md` before playing.** Apply PATCH verdicts by editing the
guilty pack, deleting downstream artifacts, rerunning. Then commit.

## Talk to them

```bash
uvicorn runner.server:app
# open http://127.0.0.1:8000 in Chrome
```

- Pick character, scenario, language (en/pl), who opens, intensity (leave on
  "dice decide" unless deliberately testing the charged case).
- **Hold the round button (or Space) to talk.** Chrome transcribes you (its
  speech recognition uses Google servers — needs internet); the character
  answers in a synthesized voice. Typing always works.
- The character's hidden state line `[[state ...]]` is stripped by the server
  into `state-trajectory.json` — you never see it during play.
- The character can genuinely leave. "End & debrief" runs the analyzer; the
  coaching report is shown and saved.

Session folder: `characters/<id>/sessions/<date-sNN>/` — transcript.md,
state-trajectory.json, session-state.json (incl. the hidden chemistry roll),
analysis.md, audio/.

## The pilot loop (workflow-v2.md sections 13-14)

1. Play >=3 sessions: honest / deliberately clumsy / deliberately pushy.
2. After each, map least-real moments to the defect taxonomy (section 14) ->
   which phase owns the fix.
3. Patch prompts in `workflow/prompts/`, commit, rebuild or build character
   #2. The factory improves run over run — that is the point of the POC.

## Known POC limits

- Browser TTS voice is generic — the casting sheet (Section B) is specced
  for real TTS (e.g. ElevenLabs) next stage.
- Sessions live in server memory + files; server restart = new session
  (files persist).
- Polish speech recognition in Chrome is decent but imperfect; the text box
  is always there.

## Layout

```
config.yaml                 provider, key env var, model tiers, languages
runner/llm.py               the only file that knows a provider's SDK
workflow/workflow-v2.md     the full spec — source of truth
workflow/prompts/*.md       every agent, one file each (edit these to evolve)
codex/v1/                   evidence infrastructure (built lazily, reused)
characters/<id>/            seed, packs/, card.json, critique, build-log,
                            sessions/<sid>/ (transcript, states, audio, analysis)
runner/pipeline.py          build command
runner/server.py            localhost session server
ui/index.html               the Practice Room page
```
