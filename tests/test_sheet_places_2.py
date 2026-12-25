#!/usr/bin/env python3
"""The Dude's second set of sheet notes (25 Dec 2026, 11:49). Method: docs/research/sheet_places_2_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WANT = {"BT-006541": ("England", 2021, "low", "low"), "BT-006622": ("A hospital, England", 2020.5, "low", "medium"), "BT-005536": ("Shakespeare's lodgings, London", 1599, "low", "low"), "BT-005689": ("Paloma Centre", 3110.5, "low", "low"), "BT-006547": ("London", 2024.5, "medium", "medium"), "BT-006505": ("An unnamed alien planet", 1958, "medium", "low"), "BT-007666": ("Satellite Five, Earth orbit", 199909, "medium", "medium"), "BT-007667": ("Central Park, Manhattan, New York", 1932.62, "medium", "medium")}
bad = [(t, B[t]["location"], B[t]["year"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"]) for t, w in WANT.items() if (B[t]["location"], B[t]["year"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"]) != w or B[t]["v2"].get("unknownLocationProxy")]
check("each place, year and rating is as recorded", not bad, bad)
check("guesses are marked as assumed", all("date-assumed" in B[t]["flags"] for t in ("BT-006541", "BT-005536", "BT-006505")) and "place-assumed" in B["BT-006541"]["flags"])
check("Amy's History Hunt shares its place and year with The War of Art", (B["BT-005689"]["location"], B["BT-005689"]["year"]) == (B["BT-005688"]["location"], B["BT-005688"]["year"]))
check("50 Years is a trailer with no setting", B["BT-001619"]["location"] == "No setting (trailer)" and "no-setting" in B["BT-001619"]["flags"])
check("Ascension, Apply Within and A Good Man stay unknown, with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and w in B[t]["v2"]["placeRatingReview"] for t, w in (("BT-003860", "Perfect Timing"), ("BT-005921", "Brilliant Book 2012"), ("BT-006344", "his copy"))))
CW = {x["beat id (new)"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))}
check("the two new scenes belong to An Unlikely Heist in data and crosswalk", all(B[t]["storyId"] == CW[t]["story id"] == B["BT-006547"]["storyId"] for t in ("BT-007666", "BT-007667")))
sys.exit(1 if fails else 0)
