"""Localhost session server. Run:  uvicorn runner.server:app --reload
Then open http://127.0.0.1:8000
"""
import json, random, re, pathlib, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm, storage
from storage import CODEX, CHARS, ROOT
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI(title="practice-room")
SESSIONS = {}  # sid -> dict(state)

STATE_RE = re.compile(r"^\s*\[\[state(.*?)\]\]\s*", re.S)
INTENSITY = [("ordinary", 50), ("neutral", 20), ("good", 20), ("charged", 10)]
CHEM_WEIGHTS = [7, 9, 11, 13, 13, 12, 10, 8, 7, 6, 4]  # 0..10, low-mid heavy


class StartReq(BaseModel):
    character: str
    scenario: str = "a neighborhood bar"
    daytime: str = "Friday, around 9 pm"
    language: str = "en"
    mode: str = "user-opens"          # or "character-opens"
    intensity: str | None = None      # optional pin


class TurnReq(BaseModel):
    text: str


def wchoice(table):
    items, weights = zip(*table)
    return random.choices(items, weights=weights, k=1)[0]


def state_rules() -> str:
    uni = CODEX / "universal.md"
    if uni.exists():
        txt = uni.read_text()
        return txt[:4000] + ("\n[...truncated; full physics in codex]"
                             if len(txt) > 4000 else "")
    return ("Trust and comfort build slowly and drop fast. Interest is "
            "volatile both ways. Attraction buys mistake-forgiveness but "
            "never trust. Low energy amplifies irritation. Trust gates "
            "disclosure regardless of rapport.")


def save_transcript(s):
    lines = []
    for t in s["visible"]:
        lines.append(f"**{t['role']}:** {t['text']}\n")
    (s["dir"] / "transcript.md").write_text("\n".join(lines))
    (s["dir"] / "state-trajectory.json").write_text(
        json.dumps(s["trajectory"], indent=2, ensure_ascii=False))


@app.get("/", response_class=HTMLResponse)
def index():
    return (ROOT / "ui" / "index.html").read_text()


@app.get("/api/characters")
def characters():
    return storage.characters()


@app.post("/api/sessions")
def start(req: StartReq):
    char_dir = CHARS / req.character
    card_path = char_dir / "card.json"
    if not card_path.exists():
        raise HTTPException(404, "character has no card.json — run the build")
    card = json.loads(card_path.read_text())

    intensity = req.intensity or wchoice(INTENSITY)
    chem = random.choices(range(11), weights=CHEM_WEIGHTS, k=1)[0]

    sdir = storage.new_session_dir(char_dir)
    sys_prompt = storage.prompt("session-state")
    for k, v in {"SCENARIO": req.scenario, "DAYTIME": req.daytime,
                 "LANGUAGE": req.language, "INTENSITY_DRAW": intensity,
                 "CHEMISTRY_DRAW": chem}.items():
        sys_prompt = sys_prompt.replace("{" + k + "}", str(v))
    tex = "\n\n".join(p.read_text() for p in CODEX.glob("texture-*.md"))
    chx = "\n\n".join(p.read_text() for p in CODEX.glob("chemistry-*.md"))
    ss_text = llm.call("strong", sys_prompt,
                       f"=== card.json ===\n{card_path.read_text()}\n\n"
                       f"=== texture bank ===\n{tex[:6000]}\n\n"
                       f"=== chemistry evidence ===\n{chx[:4000]}", long=True)
    (sdir / "session-state-raw.md").write_text(ss_text)
    try:
        ss = llm.extract_json(ss_text)
    except Exception:
        ss = {"raw": ss_text}
    ss["chemistry_roll"] = {"value": chem, "hidden": True}
    ss["intensity"] = intensity
    (sdir / "session-state.json").write_text(
        json.dumps(ss, indent=2, ensure_ascii=False))

    layer1 = {k: v for k, v in card.items() if k != "layer2_life_state"}
    actor = storage.prompt("actor")
    for k, v in {
        "NAME": card.get("identity", {}).get("name", "the character"),
        "SCENARIO": req.scenario, "DAYTIME": req.daytime, "MODE": req.mode,
        "LANGUAGE": req.language, "STATE_RULES": state_rules(),
        "CARD_LAYER1": json.dumps(layer1, ensure_ascii=False),
        "SESSION_STATE": json.dumps(ss, ensure_ascii=False),
    }.items():
        actor = actor.replace("{" + k + "}", str(v))

    sid = sdir.name + "@" + req.character
    s = SESSIONS[sid] = {
        "dir": sdir, "char_dir": char_dir, "actor_system": actor,
        "messages": [], "visible": [], "trajectory": [],
        "language": req.language, "ended": False,
    }
    glance = ss.get("appearance_delta") or ss.get("scene_glance") or ""
    opener = None
    if req.mode == "character-opens":
        opener = _actor_turn(s, "[The scene begins. You noticed the "
                                "stranger. Open naturally, per rule 7.]")
    save_transcript(s)
    return {"session_id": sid, "scene_glance": glance, "opener": opener,
            "intensity": intensity}


def _actor_turn(s, user_text: str) -> str:
    s["messages"].append({"role": "user", "content": user_text})
    raw = llm.call("mid", s["actor_system"], s["messages"])
    s["messages"].append({"role": "assistant", "content": raw})
    m = STATE_RE.match(raw)
    visible = raw
    if m:
        s["trajectory"].append({"turn": len(s["visible"]) + 1,
                                "state": m.group(1).strip()})
        visible = STATE_RE.sub("", raw, count=1).strip()
    if "[SESSION END]" in visible:
        visible = visible.replace("[SESSION END]", "").strip()
        s["ended"] = True
    s["visible"].append({"role": "them", "text": visible})
    return visible


@app.post("/api/sessions/{sid}/turns")
def turn(sid: str, req: TurnReq):
    s = SESSIONS.get(sid)
    if not s:
        raise HTTPException(404, "unknown session (server restarted?)")
    s["visible"].append({"role": "you", "text": req.text})
    reply = _actor_turn(s, req.text)
    save_transcript(s)
    return {"reply": reply, "ended": s["ended"]}


@app.post("/api/sessions/{sid}/end")
def end(sid: str):
    s = SESSIONS.get(sid)
    if not s:
        raise HTTPException(404, "unknown session")
    save_transcript(s)
    card = (s["char_dir"] / "card.json").read_text()
    ss = (s["dir"] / "session-state.json").read_text()
    transcript = (s["dir"] / "transcript.md").read_text()
    traj = json.dumps(s["trajectory"], ensure_ascii=False)
    analysis = llm.call(
        "strong", storage.prompt("analyzer"),
        f"=== card.json ===\n{card}\n\n=== session-state.json ===\n{ss}\n\n"
        f"=== transcript ===\n{transcript}\n\n=== state trajectory ===\n{traj}",
        long=True)
    (s["dir"] / "analysis.md").write_text(analysis)
    return {"analysis": analysis, "folder": str(s["dir"])}


@app.post("/api/sessions/{sid}/audio")
async def audio(sid: str, turn: int = 0, file: UploadFile = File(...)):
    s = SESSIONS.get(sid)
    if not s:
        raise HTTPException(404, "unknown session")
    stamp = datetime.datetime.now().strftime("%H%M%S")
    path = s["dir"] / "audio" / f"turn-{turn:03d}-{stamp}.webm"
    path.write_bytes(await file.read())
    return {"saved": path.name}
