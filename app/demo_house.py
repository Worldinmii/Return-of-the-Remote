"""Fill a Sprite with a made-up house, for the public demo.

Nothing here is a real hiding place. Run it on the demo Sprite only:
    python3 demo_house.py
It adds (or moves back) these items in the inventory database.
"""
from server import DB_PATH, db, save_item

MADE_UP_HOUSE = [
    ("passport", "bedroom dresser, top drawer, under the sock pile", "2026-11-23"),
    ("TV remote", "living room, inside the popcorn bowl on the coffee table", "2026-11-25"),
    ("spare car key", "kitchen junk drawer, in the old mint tin", "2026-11-20"),
    ("Christmas lights", "garage, red tote, top shelf", "2026-11-22"),
    ("HDMI cable", "hall closet, blue bin labeled CABLES", "2026-11-21"),
    ("good scissors", "home office desk, top drawer, hidden behind the stapler", "2026-11-24"),
    ("birth certificates", "bedroom closet, fireproof box, top shelf", "2026-11-19"),
    ("winter boots", "basement, blue bin on the left shelf", "2026-11-18"),
    ("cordless drill", "garage workbench, second drawer", "2026-11-22"),
    ("AA batteries", "kitchen, drawer left of the stove", "2026-11-24"),
    ("beach towels", "linen closet, bottom shelf", "2026-11-17"),
    ("Halloween decorations", "attic, orange bins by the window", "2026-11-02"),
    ("birthday candles", "pantry, top shelf, in the cake-stuff basket", "2026-11-16"),
    ("dog leash", "hook by the back door", "2026-11-25"),
    ("tape measure", "garage, pegboard above the workbench", "2026-11-21"),
]

if __name__ == "__main__":
    con = db()
    for item, place, day in MADE_UP_HOUSE:
        save_item(con, item, place, day)
    con.close()
    print(f"Made-up house loaded: {len(MADE_UP_HOUSE)} items in {DB_PATH}")
