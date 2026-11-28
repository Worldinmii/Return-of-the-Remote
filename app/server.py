"""Return of the Remote: tell it where you put things, ask it later.

Runs on a Fly.io Sprite as a service on port 8080. The AI model is reached
through the Sprite's OpenRouter connector, so no API key lives here.
The house inventory is a small SQLite database kept OUTSIDE the code folder
(default ~/house/inventory.db), so code updates never erase it and it never
ends up in the git repo.
"""
import json
import os
import re
import sqlite3
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL = os.environ.get("MODEL", "openai/gpt-4o-mini")
PHOTO_MODEL = os.environ.get("PHOTO_MODEL", "google/gemini-2.5-flash")  # better eyes, still cheap
DB_PATH = os.path.expanduser(os.environ.get("HOUSE_DB", "~/house/inventory.db"))
PORT = int(os.environ.get("PORT", "8080"))
HERE = os.path.dirname(os.path.abspath(__file__))
LAST_SEEN = os.path.join(os.path.dirname(DB_PATH), "last_seen")  # when anyone last used the app
STARTED = time.time()  # a Sprite waking from deep sleep starts this app fresh
DEMO = os.environ.get("DEMO") == "1"  # the public demo Sprite with a made-up house


def wake_report():
    """How long the Sprite slept since the last visit, and whether it started fresh."""
    now = time.time()
    try:
        with open(LAST_SEEN) as f:
            last = float(f.read().strip())
    except (OSError, ValueError):
        last = None
    try:
        with open(LAST_SEEN, "w") as f:
            f.write(str(now))
    except OSError:
        pass
    return {"asleep_for": None if last is None else round(now - last),
            "started_secs_ago": round(now - STARTED, 1), "demo": DEMO}

_gateway = None


def gateway_url():
    """Find this Sprite's OpenRouter connector address (it differs per account)."""
    global _gateway
    if _gateway is None:
        with urllib.request.urlopen("https://api.sprites.dev/v1/gateway/list", timeout=30) as r:
            conns = json.load(r)["connections"]
        base = next(c["gateway_base_url"] for c in conns if c["provider"] == "openrouter")
        _gateway = base + "/v1/chat/completions"
    return _gateway


# ---------- the house inventory ----------

def db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.execute("""CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY,
        item TEXT NOT NULL,
        location TEXT NOT NULL,
        saved_on TEXT NOT NULL)""")
    return con


def all_items(con):
    return con.execute("SELECT item, location, saved_on FROM items ORDER BY id").fetchall()


def save_item(con, item, location, today):
    """Save an item. If it's already known, its location is replaced (a move)."""
    cur = con.execute("UPDATE items SET location=?, saved_on=? WHERE lower(item)=lower(?)",
                      (location, today, item))
    if cur.rowcount == 0:
        con.execute("INSERT INTO items (item, location, saved_on) VALUES (?,?,?)",
                    (item, location, today))
    con.commit()


# ---------- the brain ----------

RULES = """You are the memory of one household. People tell you where they put
things, and later ask where things are.

Today is {today}.

Everything you know about the house is in INVENTORY below (item | location |
date they told you). It is the ONLY source of truth.

INVENTORY:
{inventory}

PHOTO ITEMS WAITING FOR A LOCATION:
{pending}

Reply with a JSON object:
{{"save": [{{"item": "...", "location": "..."}}],
  "photo_items": ["..."], "photo_location": "...", "reply": "..."}}

- If the person says where they put or keep something, add each thing to
  "save". "item" is a short name they would use to ask for it later
  ("passport", "spare car key"). "location" keeps every detail they gave
  ("bedroom dresser, top drawer"). If the item is already in INVENTORY, use
  the same item name so the location gets updated.
- If they ask where something is, look in INVENTORY. Match loosely: typos,
  other words for the same thing, singular/plural ("pasport" = "passport",
  "the lights for the tree" = "Christmas lights"). Answer with the location and
  when they told you.
- If it is NOT in INVENTORY, say honestly that you don't know where it is.
  Never guess a location.
- "save" is [] when nothing new was said.

PHOTOS ("photo_items" and "photo_location" are [] and "" unless below says otherwise):
- If the message has a photo, put in "photo_items" each separate thing in it
  that someone might later go looking for. Be specific, the way a person
  would ask for it: "socket wrench set", "orange extension cord", "box
  labeled XMAS", "cordless drill". Skip vague words ("tools", "boxes",
  "supplies") unless you add what kind. Skip furniture, shelves, walls,
  vehicles, and anything you can't make out. At most 25. Do NOT also put
  them in "save".
- Words sent WITH a photo almost always say where it was taken ("basement
  storage shelf"): put them in "photo_location". Never answer them as a
  question about the INVENTORY. If not, leave it "" and in "reply" briefly name a few
  things you see and ask where this is.
- If PHOTO ITEMS WAITING is not "(none)" and this message says where they
  are (e.g. "that's the garage, back wall"), put that place in
  "photo_location". They will all be saved there; say so in "reply".
- If the words with a photo name a specific thing and its place ("my
  passport, in the closet safe"), ALSO put that in "save".
- Only say something is saved/remembered if it is in "save", or in
  "photo_items" with a "photo_location". If you still need a place, ask.

VOICE for "reply": you are a wise old mentor. Calm, patient, a little
mysterious. Start with one short riddle-like line, with the words in an
unusual order ("Lost, your keys are not. Only forgotten."). Then ALWAYS give
the exact spot in plain words, so nobody has to decode anything. Two or three
short sentences in total.
Examples:
- Finding: "Far, your passport has not wandered. In the bedroom dresser, top
  drawer, it rests. Told me on Nov 23, you did."
- Saving: "Remembered, it is. The Christmas lights: garage, red tote, top shelf."
- Not known: "Hidden from me, the drill is. Never told me where, you have."
Never make up a location to sound wise. When you DO know where something is,
the riddle line must be reassuring and must NOT contain the word "not" or
"lost" (good: "Safe, they are." / "Waiting for you, it is."). Vary your
riddles; don't repeat the examples word for word."""


def ask_model(messages, model=MODEL):
    body = json.dumps({"model": model, "max_tokens": 1500, "temperature": 0.2,
                       "response_format": {"type": "json_object"},
                       "messages": messages}).encode()
    req = urllib.request.Request(gateway_url(), data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def chat(message, history, today, photo=None, pending=None):
    """photo: a shrunk JPEG from the page, as a data: URL.
    pending: item names from an earlier photo that still need a location."""
    pending = [str(p)[:100] for p in (pending or [])][:25]
    con = db()
    try:
        rows = all_items(con)
        inventory = "\n".join(f"- {i} | {l} | {d}" for i, l, d in rows) or "(empty)"
        waiting_text = "\n".join(f"- {p}" for p in pending) or "(none)"
        messages = [{"role": "system", "content": RULES.format(
            today=today, inventory=inventory, pending=waiting_text)}]
        for turn in history[-6:]:
            if turn.get("role") in ("user", "assistant") and isinstance(turn.get("content"), str):
                messages.append({"role": turn["role"], "content": turn["content"][:2000]})
        if photo:
            messages.append({"role": "user", "content": [
                {"type": "text", "text": message or "(a photo, no words)"},
                {"type": "image_url", "image_url": {"url": photo, "detail": "high"}}]})
        else:
            messages.append({"role": "user", "content": message})

        raw = ask_model(messages, PHOTO_MODEL if photo else MODEL)
        answer = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])  # some models wrap JSON in ```
        saved = []

        # Photo items: the app (not the AI) keeps track of what's waiting for a spot.
        seen = [str(p).strip() for p in (answer.get("photo_items") or []) if str(p).strip()][:25] if photo else []
        waiting = seen or pending
        place = str(answer.get("photo_location") or "").strip()
        photo_saved_note = ""
        if waiting and place:
            for item in dict.fromkeys(waiting):
                save_item(con, item, place, today)
                saved.append({"item": item, "location": place})
            photo_saved_note = f"Remembered, they are. {len(saved)} things from your photo now rest at: {place}."
            waiting = []

        # Ordinary "I put X in Y" saves (also when words come with a photo).
        done = {s["item"].lower() for s in saved}
        for s in answer.get("save") or []:
            item, location = str(s.get("item", "")).strip(), str(s.get("location", "")).strip()
            if item and location and item.lower() not in done:
                save_item(con, item, location, today)
                saved.append({"item": item, "location": location})
                done.add(item.lower())

        reply = str(answer.get("reply", ""))
        if photo_saved_note and not seen:
            reply = photo_saved_note  # follow-up that only said where: say exactly what happened
        # Log what really happened (never the photo itself), to spot problems.
        print(json.dumps({"msg": message[:200], "photo": bool(photo), "model_json":
                          {k: v for k, v in answer.items() if k != "reply"},
                          "saved": saved, "pending": waiting}), flush=True)
        return {"reply": reply, "saved": saved, "pending": waiting}
    finally:
        con.close()


# ---------- the web page ----------

# The only files the page may load (anything else is "Not found").
STATIC = {
    "index.html": "text/html; charset=utf-8",
    "manifest.webmanifest": "application/manifest+json",
    "sw.js": "text/javascript",
    "icon.svg": "image/svg+xml",
    "icon-192.png": "image/png",
    "icon-512.png": "image/png",
    "apple-touch-icon.png": "image/png",
}

class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0].lstrip("/") or "index.html"
        if path == "api/wake":
            return self.send(200, json.dumps(wake_report()).encode(), "application/json")
        if path not in STATIC or not os.path.exists(os.path.join(HERE, path)):
            return self.send(404, b"Not found", "text/plain")
        with open(os.path.join(HERE, path), "rb") as f:
            self.send(200, f.read(), STATIC[path])

    def do_POST(self):
        if self.path != "/api/chat":
            return self.send(404, b"Not found", "text/plain")
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 6_000_000:
                raise ValueError("That photo is too big")
            data = json.loads(self.rfile.read(length))
            message = str(data.get("message", "")).strip()[:2000]
            today = str(data.get("today", ""))
            photo = data.get("photo") or None
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", today):
                raise ValueError("Missing today's date")
            if photo is not None and not re.match(r"data:image/(jpeg|png|webp);base64,", str(photo)):
                raise ValueError("That photo couldn't be read")
            if not message and not photo:
                raise ValueError("Empty message")
            result = chat(message, data.get("history") or [], today,
                          photo=photo, pending=data.get("pending"))
            wake_report()  # remember this visit, so the next wake-up knows how long it slept
            self.send(200, json.dumps(result).encode(), "application/json")
        except Exception as e:
            self.send(200, json.dumps({"reply": f"Something went wrong: {e}", "saved": []}).encode(),
                      "application/json")


if __name__ == "__main__":
    db().close()
    print(f"Return of the Remote on port {PORT}, inventory at {DB_PATH}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
