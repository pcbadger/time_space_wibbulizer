#!/usr/bin/env python3
"""Fourth batch of places (The Dude, 25 Dec 2026, 13:53). Method: docs/research/guide_places_3_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
# id: place, place rating, from, to, place assumed
WANT = {
    'BT-000576': ("The cult's planet, not named", 'low', 990, 2990, 1), 
    'BT-000592': ('Golgauth', 'medium', 3363, 4063, 0), 
    'BT-001582': ('A scientific laboratory, not named', 'low', 982, 2982, 1), 
    'BT-001788': ('Whitepoint, England', 'low', 1972, 1976, 1), 
    'BT-002418': ('A large mansion, not named', 'low', 861, 2861, 1), 
    'BT-002734': ('The Space Citadel', 'medium', 985, 2985, 0), 
    'BT-002772': ("The Doctor's TARDIS", 'low', 521, 2521, 0), 
    'BT-003105': ('The Solar System, near Mars', 'low', 2452, 4452, 0), 
    'BT-004247': ('A dead rogue planet', 'medium', None, None, 0), 
    'BT-004261': ('A Kubthukian court, not named', 'low', 1011, 3011, 1), 
    'BT-004538': ('A strange hospital, not named', 'low', 1018, 3018, 1), 
    'BT-005089': ('Howling Hill', 'low', 1004, 3004, 1), 
    'BT-005378': ("The Doctor's TARDIS", 'low', 920, 2920, 0), 
    'BT-005445': ('A comedy stage, not named', 'low', 926, 2926, 1), 
    'BT-005446': ('A comedy stage, not named', 'low', 926, 2926, 1), 
    'BT-005447': ('A comedy stage, not named', 'low', 926, 2926, 1), 
    'BT-005448': ('A radio station, not named', 'low', 966, 2966, 1), 
    'BT-005449': ('A radio station, not named', 'low', 966, 2966, 1), 
    'BT-005450': ('A radio station, not named', 'low', 966, 2966, 1), 
    'BT-006368': ("The Doctor's TARDIS", 'low', 1011, 3011, 0)}
bad = [t for t, w in WANT.items() if (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["v2"].get("yearFrom"), B[t]["v2"].get("yearTo"), int("place-assumed" in B[t]["flags"])) != w or B[t]["v2"].get("unknownLocationProxy")]
check("twenty entries: place, rating, date range and assumed flag", len(WANT) == 20 and not bad, bad)
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id"); n = B["BT-007677"]
check("Lost Amongst the Stars: the Nautilus is a second scene of the same story and year", (n["location"], n["year"], n["storyId"]) == ("The Nautilus, spaceship", B["BT-004247"]["year"], B["BT-004247"]["storyId"]) and CW["BT-007677"]["story id"] == ID["BT-007677"]["story id"] == n["storyId"] and n["v2"]["castRating"] == "low")
check("four looked up (New Starhome was placed on 26 Dec; two more were placed at 18:15 and three at 19:00) and still unknown, with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and "still unknown" in B[t]["v2"]["placeRatingReview"] for t in ("BT-002913", "BT-007185", "BT-005997", "BT-003086")))
check("Zygon and the Tenth Doctor is retired as a scene from The Day of the Doctor, ID reserved", "BT-005463" not in B and ID["BT-005463"]["status"].startswith("retired") and B["BT-000785"]["title"] == "The Day of the Doctor")
check("the webcast Zygon is retired as a scene from The Zygon Invasion, ID reserved", "BT-006343" not in B and ID["BT-006343"]["status"].startswith("retired") and B["BT-006294"]["title"] == "The Zygon Invasion")
sys.exit(1 if fails else 0)
