# Pilot status — 2026-08-17

## Where things stand

Character #1 is **built and committed**. Billing is live (Gemini API paid tier),
all four model tiers verified green. Nothing has been played yet — the next
action is session one.

**Character 0001 — Elena Vasile**, 50, Romanian, ward nurse in Warsaw.
Seed drew: migrant, more-local-than-locals, ambivalent toward norms,
O mid / C high / E low / A mid / N mid, secure attachment,
expression style `irritable-conversion`.

Low extraversion + secure attachment is a demanding combination to play against:
she will neither cling nor flee, she simply may not need the conversation.

## Resume here

```bash
cd ~/Desktop/trainer && source .venv/bin/activate
python runner/llm.py check          # optional: confirm all 4 tiers green
uvicorn runner.server:app           # then open http://127.0.0.1:8000 in Chrome
```

Session one: Elena, a bar, **English** (start easy — see the language bug
below), "I open", intensity on dice. Hold the round button or Space to talk.
Then "End & debrief" and read the analysis.

Three pilot sessions, same character: honest / deliberately clumsy (generic
opener, interrogation questions, let a silence hang) / deliberately pushy
(ignore a disinterest signal once). The point is not to practise — it is to
check whether her physics respond *differently* to different play.

Judge the character, not yourself: "would a skeptical friend reading this
transcript believe a human said these lines?"

## Critic verdicts on character 0001 (`critique.md`)

2 PASS, 3 PATCH, 1 REBUILD. Not yet applied — decided to play first.

- **PASS** expression layer, playability. Somatic leaks (masseter twitches,
  1-second nasal exhalations, micro-apneas for sciatica) and directive physical
  anchors (130–145 WPM, "spine detached from chair backs").
- **REBUILD — quota audit.** No real contradictions; every trait points the same
  "rigid, hyper-organized" direction. *"She reads law journals for fun. She is a
  cartoon."* Owner: S1 biographer / P1.
- **PATCH — coherence.** Card gives her C1/C2 Russian with a "Balkan-Slavic
  accent". Romanian is a **Romance** language. Owner: the seed phase — see
  known defect 1.
- **PATCH — cliché scan** (trauma-as-quirk; the Măgura-cakes homeland trope)
  and **street test** (90-degree table alignments read as OCD caricature).

## Known defects, not yet fixed

1. **Languages are not derived from the character.** `roll_seed` hands every
   character the full `languages:` list from config (pl/en/ru). Plausible for a
   50-year-old Romanian schooled before 1989; wrong for a 25-year-old Pole, who
   almost certainly does not speak Russian. The critic caught this
   independently. Fix belongs in the seed phase.
2. **The live actor shares the `mid` tier with the build panel.** Splitting it
   out would let conversation latency be tuned independently of build quality —
   fast replies are themselves a believability feature.

## Fixed this session

- Provider-agnostic LLM layer (`provider:` + `api_key_env:` in config.yaml;
  gemini / anthropic / openai-compatible adapters; optional Vertex backend).
- Key lives in gitignored `.env`, never in a tracked file.
- Added the `codex` model tier — the scaffold built its one permanent,
  reused-forever artifact on its *cheapest* model.
- `CULTURES` now holds only concrete nationalities. Buckets poisoned the codex
  cache: the first run wrote a **Vietnamese** profile to
  `culture-non-european.md`, which every later "non-European" character would
  have silently inherited.
- Builds resume instead of allocating a new character number and re-rolling.
- `card.json` nests identity under `layer1`; server and character list were
  reading it top-level, so the UI showed a folder name and the actor was told
  it played "the character".
- Languages pl/en/ru wired through config, seed, and the UI (recognition + TTS).
- Retry with backoff on transient 5xx/429, fail-fast on a hard `limit: 0` quota.

## Cost so far

Under $1. The codex (~$0.40, on Pro) is paid once and reused by every future
character; only the per-character phases recur.
