#!/usr/bin/env python3
"""Five more places from reviews and neighbouring episodes (The Dude, 26 Dec 2026, 09:07). Method: docs/research/last_places_pass_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
P = {"BT-001190": ("Earth, place not named", "medium"), "BT-002913": ("A Sontaran training planet, not named", "low"), "BT-007185": ("London", "low"), "BT-006993": ("Geneva, Switzerland", "low"), "BT-004586": ("Kyloska", "low")}
bad = [t for t, w in P.items() if (B[t]["location"], B[t]["v2"]["placeRating"]) != w or ("place-assumed" in B[t]["flags"]) != (w[1] == "low")]
check("five placed; the four assumptions are rated low and flagged", not bad, bad)
check("Inside Story stays unknown (Chas, 09:20)", B["BT-003642"]["v2"]["placeRating"] == "none")
check("an assumption says so in its source", all(B[t]["v2"]["locationSource"].startswith("assumed: ") for t, w in P.items() if w[1] == "low"))
check("The End Is the Beginning Is the End starts from Castaways, 1860, assumed", B["BT-007185"]["year"] == 1860 and B["BT-007185"]["v2"]["dateRating"] == "low" and "date-assumed" in B["BT-007185"]["flags"])
sys.exit(1 if fails else 0)
