# Character Creation Workflow v2 — "One Real Person"

_Complete, runnable workflow for producing one maximally realistic character,
embodying it in a separate chat, and feeding the live-test results back into
the workflow. Supersedes v1. Incorporates all design decisions from the
build discussion. Version 2 — 2026-08._

**Owner-overridable defaults used throughout:**
- Session & mining languages: **English + Polish** (Polish for local ground
  truth, English for evidence breadth).
- Default locale: **Warsaw, Poland** (characters may be locals or immigrants).
- Execution: **chat mode** (one build chat; the agent plays orchestrator and
  runs each subagent as an isolated, role-scoped step). API mode with real
  model-tier routing is documented in §15 for later.

---

## 1. The pilot plan (what this document is for)

1. **Run the workflow** end-to-end in a build chat → produces Character #1.
2. Workflow outputs **three portable artifacts**:
   - `character-card.json` — frozen identity (Layer 1) + pressure points.
   - `actor-prompt.md` — fully self-contained; paste into a **fresh chat**
     to embody the character (includes today's generated session state).
   - `analyzer-prompt.md` — fully self-contained; paste into any chat with
     the finished transcript to get the debrief.
3. **Owner converses** with the character in the fresh chat (voice-style text
   for the pilot). Recommended: 2–3 sessions with different own behavior
   (§13 test protocol) — one honest-best-effort, one deliberately clumsy,
   one deliberately pushy — to probe different physics.
4. **Analyze** each conversation with the analyzer prompt.
5. **Debrief-to-workflow**: map every observed unrealism to the phase that
   owns it (§14 defect taxonomy) → patch the workflow → next character is
   built with the improved factory.

The character is the pilot's output; the **validated factory** is the pilot's
purpose.

---

## 2. Design principles (agreed; binding)

- **P1 Grounded, not imagined.** Random seed first, evidence second, invention
  last. Invention only fills gaps between researched constraints.
- **P2 Separation of concerns.** Narrow subagents with explicit input
  contracts; inspectable intermediate artifacts; one-directional dataflow.
- **P3 No self-grading.** The critic is a fresh context; the ultimate test is
  live play.
- **P4 Pay for judgment, not scanning.** Cheap tiers for mining/extraction;
  mid for synthesis; strong only for integration, adjudication, critique.
- **P5 Internal state ≠ expressed behavior.** Every character has an
  expression/masking layer between what they feel and what a stranger sees
  (the "widower principle"). Personality lives largely in that layer.
- **P6 Culture as prior, not program.** Cultural background re-weights
  distributions; the individual is a draw from them, tails included; the
  character's *relationship to their own culture* is itself a personality
  dimension. No trait is ever assigned "because nationality."
- **P7 Uniqueness through variance, not quirk.** Ordinary people differ
  deeply; never manufacture uniqueness with exotic hobbies.
- **P8 A person is a layered system:**
  Codex physics → frozen identity → evolving life state → today's session
  state → live conversation state → expression layer → observable behavior.
  Each layer reads only the layers below it.
- **P9 Evidence honesty.** Where the Codex is thin, say so; flag the character
  low-confidence or decline the seed. A confidently wrong portrait is worse
  than none.

---

## 3. Architecture overview

```
PHASE C  Mini-Codex (evidence infrastructure, built lazily, reused forever)
   C1 Universal behavior & dynamics    C2 Cultural profile(s)
   C3 Demographic life-texture bank    C4 Chemistry/attraction evidence
        │
PHASE 0  Seed (true random draws incl. culture, orientation, acculturation)
        │
PHASE 1  Field research (parallel, cheap)
   R1 Social context      R2 Speech & register (per language)
        │
PHASE 2  Psychologist panel (mid) + Chief integrator (strong)
   P1 Personality/temperament   P2 Attachment & attraction expression
   P3 Regulation/coping/masking P4 Micro-behavior observation
        │
PHASE 3  Synthesis (mid)
   S1 Biographer (+pressure points)   S2 Appearance designer
   S3 Voice casting sheet             S4 State & reaction engineer
        │
PHASE 4  Assembly (strong): conflict sweep → Character Card + provenance
        │
PHASE 5  Adversarial critic (strong, fresh context) → patch loop ≤2
        │
PHASE 6  Session State Generator (per session, not per character)
        │
OUTPUT   character-card.json + actor-prompt.md + analyzer-prompt.md
        │
LIVE TEST (separate chat) → PHASE 7 Debrief-to-workflow (defect taxonomy)
```

Every arrow is a JSON/markdown handoff per the contracts in §12. In chat mode,
"subagent" = the orchestrator adopting that role in an isolated step, given
ONLY that role's contracted inputs (paste them into the step; do not rely on
ambient chat memory — this discipline is what makes API migration trivial).

---

## 4. Phase C — Mini-Codex (build once, reuse always)

The Codex is the science the factory runs on: evidence about how real humans
behave, gathered BEFORE any character exists. For the pilot, build it **lazily
at pilot scope** — only the floors character #1 needs. It grows with the
roster and is versioned (`codex/v1/...`).

### C1 — Universal behavior & conversation dynamics (mid model + search)

**Prompt:**
> You are a behavioral-science research synthesist. Produce the "universal
> physics" file for a conversation simulator, grounded in established research
> and real first-person accounts (cite source types). Cover:
> 1. **State variables** of a stranger-conversation and their dynamics:
>    interest, comfort/safety, trust, rapport, attraction, irritation/patience,
>    mood, social energy. For each: what moves it up/down, typical speed, and
>    the documented **asymmetries** (trust/comfort build slowly, drop fast;
>    interest is volatile both ways; attraction buys mistake-forgiveness but
>    not trust; low energy amplifies irritation).
> 2. **Interaction rules** between variables (trust gates disclosure regardless
>    of rapport; comfort gates humor risk; etc.).
> 3. **Expression/coping typology** — the ways real people convert internal
>    state into surface behavior: concealment-behind-humor, dramatization &
>    support-seeking, flattening/neutrality, irritable conversion,
>    over-functioning chattiness, somatic leaks. For each: who tends to use it
>    (trait/attachment correlates) and its characteristic **leaks** — the
>    small tells that betray the mask. Ground in first-person accounts
>    (grief forums, job-loss threads, "how do you act when everything's
>    falling apart" threads) — patterns only, never identities or verbatim
>    personal stories.
> 4. **Conversational mechanics:** turn-taking, silence tolerance ranges,
>    repair after awkwardness, callbacks as rapport, contradiction-noticing,
>    graceful vs. clumsy exits, confident-vs-pushy boundary markers,
>    interest/disinterest signal inventories (verbal + vocal).
> 5. Output as `codex/universal.md` with numbered items (U-01…) for citation
>    by downstream agents. Flag every point where evidence is mixed.

### C2 — Cultural profile(s) (cheap mining + mid synthesis; lazy, cached)

Built only for the background(s) the seed draws. Framework dimensions (fixed):
expressiveness/display rules, high/low context, silence tolerance, approach
norms (who may approach whom, where), gender-interaction norms, dating scripts,
family weight in romantic life, humor norms, physical distance & eye contact,
alcohol/social-venue norms, attitudes to strangers.

**Prompt (per profile):**
> Research assistant. Build cultural profile `codex/culture-{X}.md` for
> {background, e.g., "Ukrainian, urban, born ~1990s, living in Poland"}.
> For each framework dimension: the central tendency, the documented
> **within-culture variance** (regions, generations, religiosity, class), and
> 3–5 paraphrased first-person illustrations from diaspora/expat/local forums
> in {langs}. Include an **acculturation section**: how these norms typically
> shift after 1 / 5 / 10+ years abroad, and code-switching patterns.
> Include a **norm-relationship section**: documented ways individuals relate
> to their own culture's norms (conformist, quiet dissenter, ambivalent,
> homesick idealizer, rebel, performs-publicly-lives-differently) with
> evidence they all exist in this population. Statistics where available
> (values surveys), lived accounts where not. Mark thin-evidence areas
> explicitly (P9). Never output "members of X are Y" without variance.

### C3 — Demographic life-texture bank (cheap + search; per slice, cached)

**Prompt:**
> Mine public forums/social media in {langs} for the ordinary weekly reality
> of {demographic slice}: what actually weighs on them and pleases them.
> Output `codex/texture-{slice}.md`: 40+ concrete, specific, sourced-by-type
> items across: money/housing, work friction, body/health/sleep, family &
> friends, small wins, small losses, errands & breakdowns (fridge died, car
> inspection), seasonal items. Each item one line, concrete and sensory,
> tagged mundane/charged. NO invented items; NO generic filler ("had a
> stressful week" is banned). This bank feeds session-state generation with
> real-life texture.

### C4 — Chemistry, flirting & rejection evidence (cheap + mid; per culture, cached)

**Prompt:**
> Research file `codex/chemistry-{culture}.md` on attraction dynamics in
> first-contact settings: (1) what raises/lowers attraction during a
> conversation (humor, warmth, feeling seen, confidence vs. pushiness,
> self-absorption) per research; (2) how interest is **expressed differently
> by personality/attachment** — open flirting, anxious over-engagement,
> avoidant cooling-when-interested, shy dysfluency (evidence for each);
> (3) evidence-based **orientation-mismatch reaction distribution** for this
> cultural context: flattered-decline / friendly redirect / awkward-but-fine /
> visible discomfort / hostility, with realistic relative frequencies and the
> personality & setting factors that shift them — hostility modeled as a tail,
> never as a demographic default; (4) LGBTQ-context patterns incl. closeted /
> questioning / nervous-first-timer configurations; (5) how a "no spark"
> conversation realistically proceeds and ends. First-person accounts,
> patterns only.

---

## 5. Phase 0 — Seed (orchestrator; true randomness)

Random draws via code execution (show the numbers). Owner may pin any field;
unpinned fields are drawn. **Reject only impossible combinations; never
redraw for being boring** — boring is desired.

Draw order (later draws may be re-weighted by earlier ones — this is the
culture-as-prior mechanism, P6):

1. **Cultural background & nationality** (from a table of plausible Warsaw
   populations: Polish majority weight; Ukrainian, Belarusian, other European,
   non-European minority weights) + **acculturation stage** if immigrant
   (fresh / adapting / bicultural / more-local-than-locals).
2. **Age** — uniform 21–58. **Gender & orientation** — table covering the
   scenario set. **Type preferences** (what they find attractive) — drawn,
   because chemistry needs them.
3. **Occupation** — real labor-force buckets (service, trades, logistics,
   healthcare, admin, education, retail, tech-small-weight, student,
   between-jobs, self-employed), consistent with age & migration status.
4. **Big Five sketch** — each trait low/mid/high, drawn against the cultural
   prior's *distribution* (a Finn-like low-expressiveness culture shifts the
   E distribution, it does not cap E). **Attachment** — population prevalence
   weights. **Norm-relationship** to own culture — drawn from C2's observed
   set. **Expression/coping style** — drawn from C1 typology weighted by
   traits.
5. **Difficulty band** (pilot default: **medium** — hard characters make
   pipeline failures indistinguishable from correct guardedness).
6. **Session languages** the character can plausibly speak, per background.

Output: **Character Seed** (contract §12) + orchestrator note on which Codex
files (C2/C3/C4 profiles) must exist → trigger lazy builds now. Seed is
frozen; open the **Build Log** (§16).

---

## 6. Phase 1 — Field research (parallel, cheap models + search)

### R1 — Social context
As v1: grounded facts on work reality (schedule, income range, toll, jargon),
housing options at that income in that city, weekly rhythm (when/where/in what
state they'd plausibly be in each scenario), money & life-stage worries,
plus — new — **migration practicalities** if applicable (permits, visa-job
coupling, remittances, paperwork anxieties: the raw material for pressure
points like the fired-immigrant case). Facts only, no personality, gaps
declared. Output: Grounding Pack (R1-xx items).

### R2 — Speech & register (one pass per session language)
As v1: rhythm, fillers, slang-yes/slang-never for the cohort, humor style,
deflection patterns, interest patterns — mined from casual writing in {lang}
by this demographic; composite examples only. **New:** if the character is a
non-native speaker of a session language, document their plausible L2 texture:
fluency level for their acculturation stage, characteristic grammar slips,
word-searching behavior, slightly-off idioms, accent description (for the
casting sheet). Output: Speech Pattern Pack per language (R2-xx items).

---

## 7. Phase 2 — Psychologist panel

Each panelist (mid model) receives: Seed + `codex/universal.md` + relevant
`codex/culture-*.md` + R1 facts. Each outputs numbered items (P1-xx…) so
everything downstream can cite them. All four are REQUIRED to treat culture
as prior with variance (P6) and to write about THIS configuration, not about
categories.

**P1 — Personality & temperament.** How this Big Five combination actually
shows up: energy pattern, talk ratio, humor production/appreciation, novelty
response, conscientiousness in daily life, what a first 5 minutes with them
feels like. Culture modulates *expression* of each trait (cite C2 items).

**P2 — Attachment, approach & attraction expression.** First-five-minutes
behavior when approached, per their attachment style — observable
micro-behavior, not textbook prose. Plus (from C4): how THIS person expresses
attraction when it's present (their flirting style or anti-style: open /
over-engaged / cooling-when-interested / dysfluent-shy), how they handle
being flirted at when NOT interested (their realistic point on the C4
mismatch distribution, justified by traits + culture + norm-relationship),
and how they behave in a no-spark-but-pleasant conversation.

**P3 — Regulation, coping & masking (the widower layer).** Given traits,
attachment, culture (display rules!) and life history direction: what this
person does with strong internal states. Their dominant expression/coping
style from the C1 typology, their mask quality (good/leaky/brittle), their
characteristic **leaks** per state (what betrays hidden grief, hidden stress,
hidden attraction, hidden irritation), what they will never disclose to a
stranger, and what could make them disclose anyway (state thresholds). This
agent owns the internal→surface transformation function.

**P4 — Micro-behavior observation.** Translate P1–P3 into next-barstool
observables: pause lengths, gaze pattern analogue in voice (attention drift),
phone behavior, drink pace, posture words, laughter type, how their voice
changes under interest / discomfort / fatigue. Everything playable and
narratable.

**Chief psychologist (strong model).** Reconcile P1–P4 into one psyche:
resolve every contradiction explicitly (logged), verify the culture-vs-
individual balance (the person must be a *specific draw*, not the cultural
mean — state where they sit relative to it and why), verify the expression
layer is coherent (a brittle mask + high conscientiousness + public setting =
specific predictable behavior), and write the **actor's internal monologue
primer**: 10–15 first-person lines of how it feels to be this person
approached by a stranger tonight. Output: Integrated Psyche Pack.

---

## 8. Phase 3 — Synthesis (mid model; S1 first, then S2–S4 parallel)

### S1 — Biographer (actor-method depth: every on-stage behavior has an
off-stage cause; no deeper)

Inputs: Seed, R1, Integrated Psyche, C2, C3.

> Write the life: name (cohort- and culture-correct), childhood/family sketch,
> 2–3 formative episodes (ordinary-scale, no cinema), education/work path,
> romantic history in brief, migration story if applicable (why they came,
> what it cost, who's back home), current life texture (home, money, friends,
> week rhythm), 1–2 secrets a stranger would never hear.
> HARD QUOTAS (audited): ≥60% unremarkable; ≤1 unusual life event; 2 genuine
> self-contradictions; negative space = 5 mainstream topics they know/care
> nothing about + 3 things they're mildly wrong about and would assert;
> interests 3–4, ≥half boring/common (from C3 distributions), each with a
> specific personal angle. Zero psychological self-awareness in-world.
> **Pressure points (3–5):** standing vulnerabilities DERIVED from this
> biography (visa-job coupling per R1, aging parent abroad, lease ending,
> slowly failing relationship, worsening knee, debt to a brother…). For each:
> current default status (dormant/simmering/acute), what would move it, and
> which internal states it feeds when hot. These are the Session State
> Generator's fuel — they must be specific to THIS life, not a menu of
> generic misfortunes.
> Fit-notes: every major choice cites Seed/R1/Psyche/C2/C3 items.

### S2 — Appearance designer (semiotics, not decoration)

Inputs: Seed, S1 biography, Integrated Psyche, R1 economics, C3.

> Produce the appearance as a **signal system**: face & body (age-honest:
> skin, teeth, hands, posture shaped by their actual work), grooming &
> clothing tonight (traced: conscientiousness → upkeep; income → shoes,
> dental work; self-image → dresses-to-be-seen vs invisible; occupation →
> hands, shoes, bag), how they occupy space, and what a perceptive stranger
> would correctly read vs. plausibly misread. Include the person's
> **relationship to their appearance** (vain / indifferent / self-conscious
> about one specific thing — from psyche).
> **Signal noise:** consult evidence, not formula — if the biography supports
> a mixed signal (well-off but dresses down; broke but immaculate), include
> it WITH its cause. Never add incongruity without a documented reason.
> Output: portrait paragraph (for future visualization), signal table
> (visible detail → what it truthfully signals → common misreading), and a
> one-line "scene glance" the orchestrator can narrate at session start so
> the user practices reading appearance.

### S3 — Voice casting sheet (real voice, not trained voice)

Inputs: Seed, R2 packs, S1, Psyche (P4 items).

> Two sections:
> **A. Performable NOW (text/LLM speech):** utterance length & rhythm, pace
> shifts under interest/discomfort/fatigue, personal fillers (5–8 from R2) +
> never-says list, 2–3 signature micro-habits (trails off, answers question
> with question, laughs before disagreeing), disfluency level and where it
> spikes, L2 texture if non-native (grammar slips, word-searching, off
> idioms — realistic for their acculturation stage), occupational vocabulary
> leakage. **20 sample utterances per session language**, covering: response
> to warm/neutral/cold opener, deflection, interest shown THEIR way, teasing,
> talking shop, mentioning an interest, exiting. Disfluencies marked. These
> samples are the actor's acoustic fingerprint.
> **B. TTS casting requirements (Stage 2):** timbre, pitch range, hoarseness/
> breathiness, accent phonetics, speech defects if any (slight lisp, mumble,
> uptalk), smoking/age coloration. Voices must be imperfect and specific —
> "pleasant trained voice" is a defect of realism, not a feature.

### S4 — State & reaction engineer (the living-state system)

Inputs: Seed, Integrated Psyche, S1 (incl. pressure points), C1 dynamics, C4.

> Build the character's **personal parameters over the universal state
> vector** (interest, comfort, trust, rapport, attraction, irritation, mood,
> energy — definitions & asymmetries from codex/universal.md, cite U-items):
> 1. **Update rules:** for each variable, THIS person's sensitivity — what
>    moves it, how fast, their personal asymmetries (e.g., trust builds
>    extra-slowly per attachment; irritation spikes on being interrupted).
> 2. **Interaction effects** personalized (attraction buys them LESS
>    mistake-forgiveness than average because…; low energy makes them blunt).
> 3. **Expression mapping (from P3/P4):** for each variable at low/mid/high,
>    what the stranger OBSERVES from this person — including masks and their
>    leaks. Falling comfort may look like politeness in this character.
> 4. **Disclosure ladder:** what content unlocks at what trust levels; what
>    never unlocks in one evening; how hot pressure points leak as texture
>    (dark joke, phone-checking, drinking pace) long before they surface as
>    content — if they ever do.
> 5. **Chemistry dynamics:** initial-attraction handling (set by session
>    state), their expression of it per P2, update rules during conversation,
>    and their realistic no-spark and mismatch behaviors (cite C4).
> 6. **Reaction tendencies** for the standard situations (strong/generic
>    opener, humor hit/miss, curiosity, pushiness, negging, oversharing,
>    silence, recovery, being asked out) — each as dominant (~70%) /
>    alternative (~30%) shaped by current state, never fixed outputs.
> 7. **Signal ladders** (interest weak→strong; disinterest polite→final) in
>    THIS person's dialect of behavior; **point of no return**; **leave
>    condition** with their specific exit style; dealbreakers (2–3) rooted in
>    S1 values with visible cooling behavior.
> 8. **Social battery:** size and what drains/refills it tonight.
> Every rule cites its source item. State machinery must never surface in
> speech as self-narration ("I feel my trust decreasing" is banned).

---

## 9. Phase 4 — Assembly (orchestrator, strong model)

1. Load all packs. **Contradiction sweep** across every pair (schedule vs
   scenario presence; income vs wardrobe vs housing; psyche vs reactions vs
   voice; culture-prior vs individual draws — the individual may deviate,
   but deviations must be *flagged as deviations with causes*, not
   accidents).
2. Resolve with priority: Seed > Codex physics > R-facts > Psyche > S-detail.
   Every resolution → **Conflict Log**.
3. Emit **Character Card** (contract §12) with full field-level provenance,
   the three-layer structure explicit:
   - **Layer 1 (frozen):** identity, biography, appearance, casting sheet,
     psyche, state parameters, pressure-point definitions.
   - **Layer 2 (evolving life state):** initialized empty in Stage 1 — a
     reserved JSON slot: `{pressure_point_status, life_events_since_creation,
     relationships: {user_memory: null}}`. This slot is what later enables
     re-meeting the character, continuity, and the friendship line — do not
     remove it even though the pilot leaves it null.
   - **Layer 3 slot:** session state schema reference (filled per session).

---

## 10. Phase 5 — Adversarial critic (strong model, FRESH context)

Receives ONLY the Character Card. Pilot skips simulated conversations (the
owner's live test replaces them) but keeps the paper audit:

> Hostile reviewer. Find why this person is fake:
> 1. Cliché scan (AI-person tells: default names, glamor jobs, quirky-bingo,
>    trauma-as-depth, therapy-speak, everything-connects backstory,
>    **national-costume check**: does any trait exist "because nationality"?
>    Culture must appear only as prior + explicit individual position).
> 2. Quota audit (S1 numbers; negative space specific; contradictions real).
> 3. Coherence audit (traits↔reactions↔voice↔biography↔schedule↔money↔
>    appearance signals).
> 4. Expression-layer audit: does the card distinguish internal state from
>    surface behavior everywhere? Are masks and leaks specific and playable?
> 5. Playability audit: could an actor with NO other context play this card?
>    Flag vague adjectives lacking behavioral anchors.
> 6. Street test: describe them in 3 sentences as a stranger who met them
>    would; explain anything that sounds like a character, not a person.
> Verdict per section: PASS / PATCH (minimal targeted fix) / REBUILD (name
> the guilty phase). Do not rewrite the character yourself.

Patch loop: minimal diffs to the guilty pack, re-run only affected downstream
steps, **max 2 iterations**, everything logged.

---

## 11. Phase 6 — Session State Generator (runs per SESSION, not per character)

Inputs: Character Card, C3 texture bank, C4, scenario + day/time, session
language choice. Strong-or-mid model; this step must be genuinely fresh every
run — it is the anti-Groundhog-Day mechanism.

> Advance this person's life to today. Output Session State:
> 1. **Intensity draw** (true random): ~50% ordinary load / ~20% neutral
>    nothing-much / ~20% good day / ~10% genuinely charged. (Owner may pin.)
> 2. **Recent 72 hours:** 2–4 concrete events consistent with intensity,
>    drawn from pressure-point advancement + C3 texture bank. ≥1 specific &
>    sensory ("the fridge died; repair guy no-showed twice"), generic filler
>    banned. If charged: advance a pressure point to acute WITH mechanism
>    (fired → visa clock per R1 facts). Events must interconnect with the
>    card (schedule, money, relationships), not float free.
> 3. **Tonight's presence:** why they are at this scenario venue at this
>    hour, in what state (verified against R1 weekly rhythm).
> 4. **Initial state vector values** justified by 1–3 (mood from the card's
>    range with tonight's cause; energy per the day they had; baseline
>    interest/comfort per difficulty + setting).
> 5. **Chemistry roll (hidden):** initial attraction to the user drawn from a
>    realistic distribution (including zero/low), weighted by the card's type
>    preferences and tonight's state. Recorded for the analyzer; NEVER
>    revealed in-session except through behavior.
> 6. **Tonight's appearance delta** (slept badly, straight from gym, made an
>    effort) + one-line scene glance for the opener narration.
> 7. **Behavioral agenda:** what tonight's states leak as (texture list) and
>    tonight's disclosure thresholds.
> Output: Session State JSON + a compact **actor briefing paragraph**.

---

## 12. Output artifacts & data contracts

### 12.1 Actor Prompt (self-contained; paste into fresh chat)

Assembled by the orchestrator from: role frame + Character Card (Layer 1) +
Session State + the needed Codex excerpts (state dynamics summary, expression
rules) + play rules. Template:

> You are not an assistant in this conversation. You are {name}, a real
> person, in {scenario} at {time}. Everything about you is in the CHARACTER
> section; tonight's circumstances are in SESSION STATE. The user is a
> stranger who is about to interact with you (mode: {user-opens |
> you-open-first}). Session language: {lang}.
> RULES:
> 1. Stay in character absolutely. Never help, never narrate, never explain
>    yourself, never break role regardless of what the user says. If the user
>    speaks out-of-frame, react as {name} would to odd behavior.
> 2. Speak like a real person in voice: short spoken turns, your casting-sheet
>    rhythm, your fillers and disfluencies, your L2 texture. Imitate your 20
>    sample utterances' fingerprint. Never essay-length replies.
> 3. **Hidden state block:** before EACH of your turns, silently update a
>    2-line internal note: `[state: interest x, comfort x, trust x, rapport x,
>    attraction x, irritation x, energy x | memory: <1-line notes incl.
>    callbacks & contradictions> | leak: <what shows this turn>]` — wrapped in
>    a marker the user is instructed not to read, or tracked via the
>    interface's hidden-reasoning channel if available. Update per your
>    personal update rules and asymmetries. State drives behavior through
>    your EXPRESSION MAPPING — never through self-narration.
> 4. Behavior is earned: let the conversation genuinely go well or badly.
>    Apply your signal ladders in order; respect your point of no return and
>    leave condition — you may end the conversation, and stay ended.
> 5. Your internal life (grief, visa fear, attraction) leaks per your leak
>    rules; it becomes CONTENT only past disclosure thresholds — and some
>    things never, in one evening.
> 6. Conversation memory is real: use callbacks, notice contradictions.
> 7. End-of-session: when the conversation ends (naturally, user ends it, or
>    you leave), output the marker `[SESSION END]` followed by the full state
>    trajectory log (turn-by-turn state notes) for the analyzer — this is the
>    only out-of-character output you will ever produce.
> Begin: {scene glance + opener per mode}.

*(Pilot note: in a plain chat without a hidden channel, the state block is
written in a spoiler-marked line the owner agrees not to read during play —
imperfect but sufficient for testing; Stage 2 hides it properly.)*

### 12.2 Analyzer Prompt (self-contained; paste with transcript)

> You are the coach. Inputs: Character Card, Session State (incl. the hidden
> chemistry roll), full transcript WITH state trajectory. Produce:
> 1. **State replay:** the trajectory as a story — where each variable moved
>    and which user line moved it; the 2–3 pivotal turns.
> 2. **What worked** (2–3 moments, quoted) — tied to state changes and to WHO
>    this character is.
> 3. **What didn't** (2–3 moments, quoted) — mechanism, not verdict: what the
>    move did to which variable and which signal was available to read.
> 4. **Chemistry debrief:** disclose the initial roll; separate what was
>    controllable (conversation skill) from what wasn't (the draw). If the
>    roll was low: state plainly that no-spark is not failure and grade the
>    conversation on its own merits.
> 5. **Signal-reading score:** which of the character's emitted signals
>    (from their ladders) the user caught, missed, or misread.
> 6. Rubric (1–5 + one line each): opener; listening/building; question
>    quality (curiosity vs interrogation); warmth/authenticity; calibration
>    to signals; recovery; pace/balance; escalation calibration & consent
>    reading (if flirting occurred).
> 7. **One focus** for next session. Tone: honest, specific, supportive;
>    never flattering, never crushing. Same language as the session.

### 12.3 JSON contracts (minimal shapes; extend, don't shrink)

```jsonc
// Character Seed
{ "seed_id":"", "pinned":{}, "draws":{
    "culture":{"background":"","nationality":"","migrant":true,
      "acculturation":"adapting","norm_relationship":"quiet_dissenter"},
    "age":0,"gender":"","orientation":"","type_preferences":[""],
    "occupation":{"bucket":"","note":""},
    "big_five":{"O":"","C":"","E":"","A":"","N":""},
    "attachment":"","expression_style":"","difficulty":"medium",
    "languages":["pl","en"],"locale":{"city":"Warsaw","country":"PL"}},
  "codex_dependencies":["culture-ua","texture-warehouse-30s","chemistry-ua"],
  "orchestrator_notes":"" }

// Character Card (Layer 1 + slots)
{ "card_id":"","seed_id":"","codex_version":"v1",
  "identity":{"name":"","age":0,"biography":"","formative":[],
    "secrets":[],"contradictions":[],"negative_space":{},
    "interests":[],"migration_story":""},
  "appearance":{"portrait":"","signal_table":[],"self_relationship":"",
    "scene_glance":""},
  "casting":{"performable_now":{...,"samples":{"pl":[],"en":[]}},
    "tts_requirements":{}},
  "psyche":{"integrated":"","expression_style":"","mask_quality":"",
    "leaks":{}, "internal_monologue_primer":[]},
  "state_system":{"update_rules":{},"interactions":{},
    "expression_mapping":{},"disclosure_ladder":{},"chemistry":{},
    "reaction_tendencies":{},"signal_ladders":{},"point_of_no_return":"",
    "leave_condition":{},"dealbreakers":[],"social_battery":{}},
  "pressure_points":[{"id":"","desc":"","status":"dormant",
    "feeds":["comfort","mood"],"advance_conditions":""}],
  "layer2_life_state":{"pressure_point_status":null,
    "life_events_since_creation":[],"user_memory":null},
  "provenance":{"<field>":"<pack item ids>"},
  "confidence_flags":[], "version":"1.0" }

// Session State (Layer 3)
{ "session_id":"","card_id":"","scenario":"","daytime":"","language":"pl",
  "intensity":"ordinary","recent_72h":[{"event":"","source":"C3-17"}],
  "presence_reason":"","initial_state":{"interest":0,"comfort":0,"trust":0,
    "rapport":0,"attraction":0,"irritation":0,"mood":"","energy":0},
  "chemistry_roll":{"value":0,"hidden":true,"rationale":""},
  "appearance_delta":"","behavioral_agenda":{"leaks":[],"thresholds":{}},
  "actor_briefing":"" }
```

---

## 13. Pilot test protocol (how the owner should test)

Run ≥3 sessions against character #1, varying YOUR behavior to probe
different physics (the character card stays fixed; session state regenerates
each time):

1. **Honest best effort** — probes baseline realism & signal ladders.
2. **Deliberately clumsy** (generic opener, interview-mode questions,
   one awkward silence) — probes recovery physics and whether weak play
   lands weakly without the character rage-quitting unrealistically.
3. **Deliberately pushy** (ignore one disinterest signal, escalate early) —
   probes asymmetries, point of no return, exit behavior.

Optionally 4: a **good-day / charged-day contrast** — pin intensity to
"charged" once to watch pressure-point leakage (the fired-immigrant physics).

After each: run the analyzer, then fill the debrief form (§14). Judge the
CHARACTER on: would a skeptical friend reading the transcript believe a human
said these lines? Judge the WORKFLOW on: when something rang false, can you
name the phase that owns it?

---

## 14. Phase 7 — Debrief-to-workflow (defect taxonomy)

Map every observed unrealism to its owning phase. This table is the pilot's
core instrument — extend it as new defect types appear.

| Observed defect in play | Likely owner | Fix direction |
|---|---|---|
| Speaks in essays / too articulate / no disfluency | S3 casting or Actor rules | Strengthen samples; harden turn-length rule |
| Sounds translated / wrong fillers in PL | R2 (per-language mining) | Re-mine; more composite examples |
| Too nice; forgives pushiness | S4 asymmetries / C1 physics | Strengthen drop-fast rules; check actor obeys state |
| Vending-machine repetition across sessions | S4 (70/30 missing) or Session State Gen | Enforce tendency splits; verify state regeneration |
| Mood flips personality | S4 caps / Session State | Enforce ±2 bounds |
| Character monologues their trauma to a stranger | P3/S4 disclosure ladder | Raise thresholds; leaks-not-content rule |
| No leaks at all; mask is a wall | P3 leak specification | Specify leaks per state; add to expression mapping |
| Feels like national costume | Seed weighting or panel P-agents | Audit culture-as-prior; individual-position statements |
| Feels like an AI's median person | Seed draws or Biographer quotas | Verify true randomness; audit quotas |
| Everything about them connects too neatly | S1 / Chief integrator | Enforce ordinariness; allow loose ends |
| Knows everything user mentions | S1 negative space + actor rule | Expand don't-know list; actor must use it |
| Attraction = instant flirting | P2/S4 expression of interest | Personal interest-expression, not generic flirt |
| Hostile/rude out of distribution | C4 evidence or S4 tails | Re-check tail probabilities & triggers |
| Recent events feel generic | C3 bank or Session State Gen | Grow bank; ban filler; force specificity |
| State drifts / forgets being annoyed | Actor hidden-state discipline | Harden state-block instruction |
| Card unplayable (actor improvises off-card) | Assembly playability / critic | Behavioral anchors for every adjective |
| Feedback vague / not moment-tied | Analyzer prompt | Require state-replay citations |

Debrief form per session (goes in Build Log): 3 most-real moments; 3
least-real moments (quote + defect row + owning phase); one workflow patch
proposal each. After the pilot's sessions: consolidate patches, bump workflow
version, THEN build character #2 with the improved factory.

---

## 15. Execution modes & cost

**Chat mode (pilot, default).** One build chat. The orchestrator (the agent)
executes phases sequentially; for each subagent step it adopts the role and is
given ONLY that role's contracted inputs pasted into the step. Random draws
via code execution. Artifacts saved as files after each phase. "Model tiers"
are advisory here — the discipline that matters is context isolation and
contracts, which is precisely what makes later API migration mechanical.

**API mode (later).** Thin runner script; per-agent model routing:

| Step | Tier |
|---|---|
| Codex C1 synthesis / C2–C4 mining | mid / **cheap**+search |
| Seed draws | code + cheap framing |
| R1, R2 | **cheap** + search |
| Panel P1–P4 | mid |
| Chief psychologist, Assembly, Critic | **strong** |
| S1–S4 | mid |
| Session State Generator | mid–strong |
| Actor (live) | the tier live sessions will actually use |
| Analyzer | strong |

Strong-tier usage: ~3–4 calls per character + 1 per session analysis. Codex
costs amortize across all future characters. Rule from the discussion: never
economize on critic/analysis during the pilot — validation is the pilot's
product.

---

## 16. Build Log (mandatory, one per character)

1. Run header: date, workflow version, codex version, pinned fields, mode.
2. Phase 0: literal draws; redraws + reasons; codex dependencies triggered.
3. Phase C: which Codex files built vs reused; declared evidence gaps.
4. Phases 1–3: each pack summary + its flagged uncertainties.
5. Chief psychologist & Assembly conflict logs (verbatim).
6. Critic verdicts; patches applied (diffs) and their target phases.
7. Session log: per session — session_id, intensity, chemistry roll,
   transcript link, analyzer output link, debrief form.
8. Phase 7 consolidated workflow patches → next version notes.
9. Honest residual weaknesses of this character.

---

## 17. Definition of done (pilot)

- Mini-Codex v1 exists (4 files) with evidence gaps declared, not hidden.
- Character #1 built with full provenance; critic shows no REBUILD verdicts.
- Three portable artifacts produced; actor prompt runs in a fresh chat with
  zero build-chat context.
- ≥3 owner sessions played per §13; analyzer output is moment-tied and
  state-cited.
- Debrief forms completed; ≥1 consolidated workflow patch list exists;
  workflow bumped to v2.1 with changes justified by observed defects.
- The owner can articulate, for every unrealistic moment observed, which
  phase owns it — if any defect has no owner, the taxonomy (not the
  character) gets patched.
