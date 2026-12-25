#!/usr/bin/env python3
"""Places from TARDIS Guide and TARDIS.wiki, first two batches (The Dude, 25 Dec 2026, 12:23 and 12:33). Method: docs/research/guide_places_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
# id: place, place rating, from, to, precision
WANT = {"BT-006291": ("A doll factory, England", "medium", 1970, 1999, "range"), "BT-004914": ("Garazone Bazaar", "medium", 3052, 5052, "range"), "BT-006361": ("Seventh Transept, The Maldovarium", "medium", None, None, "approximate"), "BT-005572": ("Lake District, England", "medium", 1254, 3254, "range"), "BT-005573": ("A family starship near the Horsehead Nebula", "medium", 1256, 3256, "range"), "BT-002558": ("Hartlewick, England", "medium", None, None, "year"), "BT-006548": ("ChronosCorp HQ, Earth", "medium", 2017, 2021, "range"), "BT-006550": ("London", "medium", None, None, None), "BT-002646": ("Talgier", "medium", 867, 2867, "range"), "BT-004452": ("Odyssey Prime", "medium", 892, 2892, "range"), "BT-006721": ("Earth", "low", 2004, 2008, "range"), "BT-005783": ("England", "low", 2009, 2013, "range"), "BT-001117": ("London", "low", 1599, 1602, "range")}
bad = [t for t, (p, r, a, z, pr) in WANT.items() if (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["v2"].get("yearFrom"), B[t]["v2"].get("yearTo")) != (p, r, a, z) or (pr and B[t]["v2"]["datePrecision"] != pr) or B[t]["v2"].get("unknownLocationProxy") or "read by page reader" not in B[t]["v2"]["placeRatingReview"] or "tardis." not in B[t]["v2"]["placeRatingReview"]]
check("thirteen entries: place, rating, exact date range, precision, and the page address", not bad, bad)
check("only The Hartlewick Horror gets a sourced year; every other date is low and marked assumed", (B["BT-002558"]["year"], B["BT-002558"]["v2"]["dateRating"]) == (1923.5, "medium") and all(B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] for t in WANT if t != "BT-002558"))
check("only The Prints of Denmark has an assumed place, and it is flagged", [t for t in WANT if "place-assumed" in B[t]["flags"]] == ["BT-001117"])
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id")
NEW = {"BT-007670": ("BT-004914", "A besieged white castle, beyond a tear in space and time", "medium", "doctor_10.json", 3052, 5052, "Rose Tyler"), "BT-007671": ("BT-005572", "SS Lucy Gray, evacuation ship", "low", "doctor_11.json", 1254, 3254, "Amy Pond")}
bad = [t for t, (h, p, r, f, a, z, c) in NEW.items() if not (B[t]["location"] == p and B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] == B[h]["storyId"] and B[t]["id"] == ID[t]["legacy beat id"] == CW[t]["beat id (legacy)"] and CW[t]["file"] == ID[t]["file"] == f and ID[t]["status"].startswith("active") and (B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"], B[t]["v2"]["yearFrom"], B[t]["v2"]["yearTo"], B[t]["v2"]["datePrecision"]) == (r, "low", a, z, "range") and not B[t]["v2"].get("unknownLocationProxy") and "date-assumed" in B[t]["flags"] and B[t]["friends"] == c and B[t]["v2"]["castRating"] == "low" and B[t]["v2"]["castSource"].startswith("INFERRED"))]
check("two added scenes: identity, file, ratings, range, precision and cast", not bad, bad)
LEAD = ["BT-001190", "BT-004586", "BT-005189", "BT-006382", "BT-004453", "BT-003642", "BT-005116", "BT-005628"]
check("eight looked up (three more were placed at 18:15 and three dropped at 18:30) and still unknown, with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and "TARDIS Guide" in B[t]["v2"]["placeRatingReview"] for t in LEAD))
L = open(os.path.join(ROOT, "docs", "research", "story_evidence_ledger_v1.csv"), encoding="utf-8").read()
check("places only listed, not shown with the Doctor, are kept as leads", all(any("lead, not applied" in x and w in x and t in x for x in L.splitlines()) for w, t in (("Telos, Peru and Anglica", "The Mazes of Time"), ("Metebelis IV", "The Edge of Time (video game)"))))
check("the misspelled Dorium entry is retired, ID reserved", "BT-006426" not in B and ID["BT-006426"]["status"].startswith("retired") and "BT-006361" in B)
sys.exit(1 if fails else 0)
