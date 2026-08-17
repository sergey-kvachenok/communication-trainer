"""Filesystem layout helpers. The git repo is the database."""
import json, pathlib, datetime, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "workflow" / "prompts"
CODEX = ROOT / "codex" / "v1"
CHARS = ROOT / "characters"

def prompt(name: str) -> str:
    return (PROMPTS / f"{name}.md").read_text()

def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def new_character_dir(name_hint: str = "unnamed") -> pathlib.Path:
    """Directory for the character being built.

    Reuses the newest INCOMPLETE character (no card.json) instead of starting a
    fresh one, so rerunning `build` after a crash continues where it stopped —
    which is what the README promises. Without this, every rerun allocated a new
    number and re-rolled the dice, silently abandoning the half-built character.
    """
    existing = sorted(CHARS.glob("[0-9]*"))
    if existing and not (existing[-1] / "card.json").exists():
        d = existing[-1]
        print(f"[resume] continuing incomplete character {d.name} "
              f"(delete it to start fresh)")
    else:
        d = CHARS / f"{len(existing) + 1:04d}-{slug(name_hint)}"
    (d / "packs").mkdir(parents=True, exist_ok=True)
    (d / "sessions").mkdir(exist_ok=True)
    return d

def identity(card: dict) -> dict:
    """Assembly nests identity under layer1; tolerate a top-level one too."""
    return (card.get("layer1", {}).get("identity")
            or card.get("identity") or {})


def characters():
    out = []
    for d in sorted(CHARS.glob("[0-9]*")):
        card = d / "card.json"
        if card.exists():
            i = identity(json.loads(card.read_text()))
            out.append({"id": d.name,
                        "name": i.get("name", d.name),
                        "age": i.get("age")})
    return out

def new_session_dir(char_dir: pathlib.Path) -> pathlib.Path:
    stamp = datetime.datetime.now().strftime("%Y-%m-%d")
    n = len(list((char_dir / "sessions").glob(f"{stamp}*"))) + 1
    d = char_dir / "sessions" / f"{stamp}-s{n:02d}"
    (d / "audio").mkdir(parents=True, exist_ok=True)
    return d

def append_log(char_dir: pathlib.Path, text: str):
    log = char_dir / "build-log.md"
    with log.open("a") as f:
        f.write(text + "\n")
