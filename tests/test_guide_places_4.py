#!/usr/bin/env python3
"""Fifth batch of places (The Dude, 25 Dec 2026, 14:11). Method: docs/research/guide_places_4_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
# id: place, place rating, year, from, to, date rating, place assumed, date assumed (the last two are added scenes of Wild Ride)
WANT = {
    'BT-000598': ('A street with a police box, not named', 'low', 1965.0, 1963, 1967, 'low', 1, 1), 
    'BT-000673': ('A street with a police box, not named', 'low', 1966.0, 1964, 1968, 'low', 1, 1), 
    'BT-003181': ('A jungle, not named', 'low', 1989.0, 989, 2989, 'low', 1, 1), 
    'BT-003195': ('The Ratcave', 'medium', 1986.0, 1984, 1988, 'low', 0, 1), 
    'BT-003589': ('A riverside, Earth', 'medium', 1988.0, 1986, 1990, 'low', 0, 1), 
    'BT-003590': ('Greenwich, London', 'medium', 2000.0, 1999, 2001, 'low', 0, 1), 
    'BT-004726': ('Salem Village, Massachusetts', 'medium', 1692.5, None, None, 'medium', 0, 0), 
    'BT-004950': ('An art gallery, the Moon', 'medium', 2016.0, 1016, 3016, 'low', 0, 1), 
    'BT-005055': ('New Colorado', 'low', 1974.0, 974, 2974, 'low', 1, 1), 
    'BT-005156': ('A deserted farm, Earth', 'medium', 1970.0, 1964, 1976, 'low', 0, 1), 
    'BT-005452': ('Brooklyn, New York', 'medium', 2050.0, None, None, 'medium', 0, 0), 
    'BT-006142': ('An alien planet, not named', 'low', 2052.0, 1052, 3052, 'low', 1, 1), 
    'BT-006146': ('India', 'low', 2600.0, 1600, 3600, 'low', 1, 1), 
    'BT-006189': ('On top of the TARDIS, in space', 'medium', 1652.0, 652, 2652, 'low', 0, 1), 
    'BT-006479': ('A treehouse, Earth', 'medium', 1962.5, None, None, 'medium', 0, 0), 
    'BT-006703': ('The sky above the Western Front', 'medium', 1917.5, None, None, 'medium', 0, 0), 
    'BT-006741': ('York Castle, Yorkshire', 'medium', 1739.27, None, None, 'medium', 0, 0), 
    'BT-007678': ('Hastings, England', 'medium', 1066.79, None, None, 'medium', 0, 0), 
    'BT-007679': ('The sky above London', 'medium', 1974.5, 1970, 1979, 'medium', 0, 0)}
got = lambda b: (b["location"], b["v2"]["placeRating"], b["year"], b["v2"].get("yearFrom"), b["v2"].get("yearTo"), b["v2"]["dateRating"], int("place-assumed" in b["flags"]), int("date-assumed" in b["flags"]))
bad = [t for t, w in WANT.items() if got(B[t]) != w or B[t]["v2"].get("unknownLocationProxy")]
check("seventeen entries and two added scenes: place, year, ratings and assumed flags", len(WANT) == 19 and not bad, bad)
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id")
check("Wild Ride: both added scenes share its story, with inferred cast", all(B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] == B["BT-006703"]["storyId"] and B[t]["friends"] == "Donna Noble" and B[t]["v2"]["castRating"] == "low" for t in ("BT-007678", "BT-007679")))
check("Worlds Collide is present-day (sheet note)", (B["BT-006548"]["v2"]["yearFrom"], B["BT-006548"]["v2"]["yearTo"]) == (2017, 2021) and "date-assumed" in B["BT-006548"]["flags"])
STILL = ['BT-000363', 'BT-001365', 'BT-001458', 'BT-002172', 'BT-002608', 'BT-002921', 'BT-003182', 'BT-003197', 'BT-003591', 'BT-004951', 'BT-004961', 'BT-005714', 'BT-006402', 'BT-006707', 'BT-006740', 'BT-006784', 'BT-007254', 'BT-007305']
check("looked up and still unknown, with what was found on file", all(t not in B or (B[t]["v2"]["placeRating"] == "none" and "still unknown" in B[t]["v2"]["placeRatingReview"]) for t in STILL))
GONE = {"BT-006707": "BT-006703", "BT-006402": "BT-006189", "BT-003182": "BT-003181", "BT-004961": "BT-004950", "BT-006549": "BT-006548"}
check("five entries retired on 25 Dec 2026, 14:22, IDs reserved, each held by the entry kept", all(t not in B and ID[t]["status"].startswith("retired") and k in B for t, k in GONE.items()))
m = B["BT-001973"]
check("Mind Snatch: the Doctor's cottage in Wales, 1976 (The Dude, 14:34)", (m["location"], m["year"], m["v2"]["placeRating"], m["v2"]["dateRating"]) == ("The Doctor's cottage, Wales", 1976.5, "medium", "medium") and not {"date-assumed", "place-assumed", "placeholder-location"} & set(m["flags"]))
sys.exit(1 if fails else 0)
