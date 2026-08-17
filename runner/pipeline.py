"""Character build pipeline. Usage:
    python runner/pipeline.py build [--pin key=value ...]
Runs Phase C (lazy codex) -> 0 (seed) -> 1 (research) -> 2 (panel) ->
3 (synthesis) -> 4 (assembly) -> 5 (critic). Every artifact is saved as it is
produced; rerunning skips phases whose output file already exists (delete a
file to redo that phase).
"""
import sys, json, random, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm, storage
from storage import CODEX

# ---------------------------------------------------------------- seed tables
OCCUPATIONS = [  # (bucket, weight) — realistic labor-force shape, tech small
    ("service/hospitality", 14), ("retail", 12), ("trades/construction", 11),
    ("logistics/warehouse/driver", 11), ("admin/office", 10),
    ("healthcare", 9), ("education", 7), ("manufacturing", 7),
    ("self-employed/small business", 6), ("student", 5),
    ("between jobs", 4), ("tech/IT", 4),
]
CULTURES = [  # plausible Warsaw population mix (background, migrant?, weight)
    # Every entry MUST be a concrete nationality, never a category. The codex
    # is cached as culture-<slug(background)>.md and reused by every later
    # character, so a bucket like "non-European" would freeze whichever single
    # culture the first draw happened to resolve to.
    # Weighted to the owner's practice priorities: Poles first, then Ukrainians,
    # then other Europeans. Americans kept at a low weight for English practice.
    (("Polish", False), 46),
    (("Ukrainian", True), 20),
    (("Belarusian", True), 7), (("Russian", True), 6),
    (("Lithuanian", True), 3), (("Romanian", True), 3),
    (("German", True), 4), (("Italian", True), 3),
    (("Spanish", True), 2), (("French", True), 2),
    (("British", True), 2), (("American", True), 2),
]
ATTACHMENT = [("secure", 55), ("anxious", 20), ("avoidant", 23), ("fearful", 2)]
EXPRESSION = [("concealment-behind-humor", 20), ("flattening/neutrality", 20),
              ("dramatization/support-seeking", 12), ("irritable-conversion", 15),
              ("over-functioning-chattiness", 15), ("somatic-leaks", 18)]
NORM_REL = ["conformist", "quiet dissenter", "ambivalent", "homesick idealizer",
            "rebel", "performs-publicly-lives-differently"]
ACCULT = ["fresh arrival", "adapting", "bicultural", "more-local-than-locals"]

def wchoice(table):
    items, weights = zip(*table)
    return random.choices(items, weights=weights, k=1)[0]

def roll_seed(pinned: dict) -> dict:
    culture, migrant = wchoice(CULTURES)
    draws = {
        "culture": {
            "background": culture, "nationality": culture,
            "migrant": migrant,
            "acculturation": random.choice(ACCULT) if migrant else None,
            "norm_relationship": random.choice(NORM_REL),
        },
        "age": random.randint(21, 58),
        "gender": random.choice(["woman", "man"]),
        "orientation": wchoice([("straight", 80), ("gay", 10),
                                ("bisexual", 10)]),
        "occupation": {"bucket": wchoice(OCCUPATIONS), "note": ""},
        "big_five": {t: random.choice(["low", "mid", "high"])
                     for t in "OCEAN"},
        "attachment": wchoice(ATTACHMENT),
        "expression_style": wchoice(EXPRESSION),
        "difficulty": "medium",
        "languages": list(llm.CONFIG["languages"]),
        "locale": {"city": "Warsaw", "country": "PL"},
    }
    draws["type_preferences"] = ["(let P2 derive from profile)"]
    for k, v in pinned.items():          # owner pins override draws
        node, key = draws, k
        while "." in key:
            head, key = key.split(".", 1)
            node = node[head]
        node[key] = v
    return draws

# ------------------------------------------------------------- phase runners
def read(p: pathlib.Path) -> str:
    return p.read_text() if p.exists() else ""

def run_phase(name, prompt_name, tier, inputs, out_path, subs=None,
              search=False, long=True, char_dir=None):
    if out_path.exists():
        print(f"  [skip] {name} (exists: {out_path.name})")
        return read(out_path)
    system = storage.prompt(prompt_name)
    for k, v in (subs or {}).items():
        system = system.replace("{" + k + "}", str(v))
    user = "\n\n".join(f"=== INPUT: {p.name} ===\n{read(p)}" for p in inputs) \
           or "Begin."
    print(f"  [run ] {name} -> {out_path.name} (tier={tier}, search={search})")
    text = llm.call(tier, system, user, search=search, long=long)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text)
    if char_dir:
        storage.append_log(char_dir, f"- {datetime.datetime.now():%H:%M} "
                                     f"{name} -> {out_path.name}")
    return text

def ensure_codex(seed):
    CODEX.mkdir(parents=True, exist_ok=True)
    run_phase("codex C1 universal", "codex-c1-universal", "codex", [],
              CODEX / "universal.md")
    c = seed["draws"]["culture"]
    tag = storage.slug(c["background"])
    bg = (f"{c['background']}, urban, born ~{2026 - seed['draws']['age']}s"
          + (", living in Poland" if c["migrant"] else ", Poland"))
    run_phase("codex C2 culture", "codex-c2-culture", "codex", [],
              CODEX / f"culture-{tag}.md", subs={"BACKGROUND": bg},
              search=True)
    slice_ = (f"{seed['draws']['occupation']['bucket']}, "
              f"{seed['draws']['age'] // 10 * 10}s, Warsaw")
    run_phase("codex C3 texture", "codex-c3-texture", "codex", [],
              CODEX / f"texture-{storage.slug(slice_)}.md",
              subs={"SLICE": slice_, "LANGS": "Polish and English"},
              search=True)
    run_phase("codex C4 chemistry", "codex-c4-chemistry", "codex", [],
              CODEX / f"chemistry-{tag}.md",
              subs={"CULTURE CONTEXT": bg}, search=True)
    return tag, storage.slug(slice_)

def build(pinned: dict):
    random.seed()  # true entropy
    draws = roll_seed(pinned)
    print(f"[seed draws] {json.dumps(draws, ensure_ascii=False)}")
    d = storage.new_character_dir(
        f"{draws['culture']['background']}-{draws['age']}")
    if not (d / "seed.json").exists():   # a resumed build keeps its original dice
        storage.append_log(d, f"# Build log — {d.name}\n"
                              f"Started {datetime.datetime.now():%Y-%m-%d %H:%M}\n"
                              f"## Phase 0 literal draws\n"
                              f"```json\n{json.dumps(draws, indent=2, ensure_ascii=False)}\n```")
    seed_text = run_phase(
        "phase 0 seed", "seed", "cheap", [], d / "seed.json",
        subs={"DRAWS": json.dumps(draws, ensure_ascii=False),
              "PINNED": json.dumps(pinned)}, long=False, char_dir=d)
    seed = llm.extract_json(seed_text)
    (d / "seed.json").write_text(json.dumps(seed, indent=2, ensure_ascii=False))

    ctag, stag = ensure_codex(seed)
    cx = lambda n: CODEX / n
    P = d / "packs"

    run_phase("R1 social context", "r1-social-context", "cheap",
              [d / "seed.json"], P / "r1.md", search=True, char_dir=d)
    for lang in seed["draws"]["languages"]:
        run_phase(f"R2 speech ({lang})", "r2-speech", "cheap",
                  [d / "seed.json"], P / f"r2-{lang}.md",
                  subs={"LANG": lang}, search=True, char_dir=d)

    base = [d / "seed.json", cx("universal.md"), cx(f"culture-{ctag}.md"),
            P / "r1.md"]
    run_phase("P1 personality", "panel-p1-personality", "mid", base,
              P / "p1.md", char_dir=d)
    run_phase("P2 attachment", "panel-p2-attachment", "mid",
              base + [cx(f"chemistry-{ctag}.md")], P / "p2.md", char_dir=d)
    run_phase("P3 coping", "panel-p3-coping", "mid", base, P / "p3.md",
              char_dir=d)
    run_phase("P4 micro-behavior", "panel-p4-microbehavior", "mid",
              [d / "seed.json", P / "p1.md", P / "p2.md", P / "p3.md"],
              P / "p4.md", char_dir=d)
    run_phase("Chief psychologist", "chief-psychologist", "strong",
              [d / "seed.json", P / "p1.md", P / "p2.md", P / "p3.md",
               P / "p4.md", cx("universal.md")], P / "psyche.md", char_dir=d)

    run_phase("S1 biographer", "s1-biographer", "mid",
              [d / "seed.json", P / "r1.md", P / "psyche.md",
               cx(f"culture-{ctag}.md"), cx(f"texture-{stag}.md")],
              P / "s1.md", char_dir=d)
    run_phase("S2 appearance", "s2-appearance", "mid",
              [d / "seed.json", P / "s1.md", P / "psyche.md", P / "r1.md"],
              P / "s2.md", char_dir=d)
    r2s = [P / f"r2-{l}.md" for l in seed["draws"]["languages"]]
    run_phase("S3 voice casting", "s3-voice-casting", "mid",
              [d / "seed.json", *r2s, P / "s1.md", P / "p4.md"],
              P / "s3.md", char_dir=d)
    run_phase("S4 state engine", "s4-state-engine", "mid",
              [d / "seed.json", P / "psyche.md", P / "s1.md",
               cx("universal.md"), cx(f"chemistry-{ctag}.md")],
              P / "s4.md", char_dir=d)

    asm = run_phase("Assembly", "assembly", "strong",
                    [d / "seed.json", *sorted(P.glob("*.md"))],
                    d / "assembly-raw.md", char_dir=d)
    card = llm.extract_json(asm)
    (d / "card.json").write_text(json.dumps(card, indent=2, ensure_ascii=False))
    (d / "conflict-log.md").write_text(asm.split("```", 2)[-1]
                                       if "```" in asm else asm)
    run_phase("Critic (fresh)", "critic", "strong", [d / "card.json"],
              d / "critique.md", char_dir=d)
    print(f"\nDone. Character at {d}\nRead critique.md before playing; "
          f"apply PATCH verdicts by editing the guilty pack, deleting "
          f"downstream files, and rerunning build.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        pins = dict(a.split("=", 1) for a in sys.argv[2:]
                    if "=" in a and a.startswith("--pin") is False)
        build(pins)
    else:
        print(__doc__)
