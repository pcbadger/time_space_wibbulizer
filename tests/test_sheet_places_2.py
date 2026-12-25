#!/usr/bin/env python3
"""The Dude's second set of sheet notes (25 Dec 2026, 11:49). Method: docs/research/sheet_places_2_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WANT = {"BT-006541": ("England", 2021, "low", "low"), "BT-006622": ("A hospital, England", 2020.5, "low", "medium"), "BT-005536": ("Shakespeare's lodgings, London", 1599, "low", "low"), "BT-005689": ("Paloma Centre", 3110.5, "low", "low"), "BT-006547": ("London", 2024.5, "medium", "medium"), "BT-006505": ("An unnamed alien planet", 1958, "medium", "low"), "BT-007666": ("Satellite Five, Earth orbit", 199909, "medium", "medium"), "BT-007667": ("Central Park, Manhattan, New York", 1932.62, "medium", "medium")}
bad = [(t, B[t]["location"], B[t]["year"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"]) for t, w in WANT.items() if (B[t]["location"], B[t]["year"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"]) != w or B[t]["v2"].get("unknownLocationProxy")]
check("each place, year and rating is as recorded", not bad, bad)
check("guessed dates and places are marked as assumed", all("date-assumed" in B[t]["flags"] for t in ("BT-006541", "BT-005536", "BT-006505", "BT-007668", "BT-007669")) and all("place-assumed" in B[t]["flags"] for t in ("BT-006541", "BT-005536", "BT-006622")))
check("places resting on The Dude's reading say so", all("The Dude" in B[t]["v2"]["locationStatus"] for t in ("BT-006541", "BT-006622")))
check("Amy's History Hunt shares its place and year with The War of Art", (B["BT-005689"]["location"], B["BT-005689"]["year"]) == (B["BT-005688"]["location"], B["BT-005688"]["year"]))
check("Apply Within and A Good Man stay unknown, with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and w in B[t]["v2"]["placeRatingReview"] for t, w in (("BT-005921", "Brilliant Book 2012"), ("BT-006344", "his copy"))))
rd = lambda f: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig")) for k in ("beat id (new)", "beat id") if k in x}
CW, ID = rd("beat_story_crosswalk_v1.csv"), rd("beat_ids_v1.csv")
NEW = {"BT-007666": (2, "Satellite Five, Earth orbit", 199909, "medium", "year"), "BT-007667": (3, "Central Park, Manhattan, New York", 1932.62, "medium", "day"), "BT-007668": (4, "Regnidorch II", 2025, "low", "range"), "BT-007669": (5, "New New York, New Earth", None, "low", None)}
bad = []
for t, (n, loc, y, r, p) in NEW.items():
    b = B[t]; i = "SPL-GL02-0004-%d" % n
    if not (b["id"] == ID[t]["legacy beat id"] == CW[t]["beat id (legacy)"] == i and ID[t]["file"] == CW[t]["file"] == "doctor_13.json" and ID[t]["status"].startswith("active") and b["storyId"] == CW[t]["story id"] == B["BT-006547"]["storyId"]): bad.append((t, "identity"))
    if b["location"] != loc or (y is not None and b["year"] != y) or b["v2"]["dateRating"] != r or (p and b["v2"]["datePrecision"] != p) or "An Unlikely Heist" not in b["v2"]["dateSource"] + b["v2"]["dateRatingReview"]: bad.append((t, b["location"], b["year"], b["v2"]["dateRating"], b["v2"]["datePrecision"]))
    if b["friends"] != "Yasmin Khan" or b["v2"]["castRating"] != "low" or not b["v2"]["castSource"].startswith("INFERRED"): bad.append((t, "cast"))
check("all five settings of An Unlikely Heist agree in data, registry and crosswalk, with date source, precision and scene cast", not bad, bad)
sys.exit(1 if fails else 0)
