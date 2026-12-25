#!/usr/bin/env python3
"""Places from TARDIS Guide and TARDIS.wiki, first batch (The Dude, 25 Dec 2026, 12:23). Method: docs/research/guide_places_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WANT = {"BT-006291": ("A doll factory, England", "medium"), "BT-004914": ("Garazone Bazaar", "medium"), "BT-006426": ("Seventh Transept, The Maldovarium", "medium"), "BT-006361": ("Seventh Transept, The Maldovarium", "medium"), "BT-005572": ("Lake District, England", "medium"), "BT-005573": ("A family starship near the Horsehead Nebula", "medium"), "BT-002558": ("Hartlewick, England", "medium"), "BT-004594": ("Gallifrey", "low"), "BT-006548": ("ChronosCorp HQ, Earth", "medium"), "BT-006549": ("ChronosCorp HQ, Earth", "low"), "BT-006550": ("London", "medium")}
bad = [t for t, (p, r) in WANT.items() if (B[t]["location"], B[t]["v2"]["placeRating"]) != (p, r) or B[t]["v2"].get("unknownLocationProxy") or not any(w in B[t]["v2"]["placeRatingReview"] for w in ("TARDIS Guide", "TARDIS.wiki"))]
check("eleven entries have the place, rating and named source", not bad, bad)
check("only The Hartlewick Horror gets a sourced year; every other date is low and marked assumed", (B["BT-002558"]["year"], B["BT-002558"]["v2"]["dateRating"]) == (1923.5, "medium") and all(B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] for t in WANT if t != "BT-002558"))
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id")
NEW = {"BT-007670": ("BT-004914", "A besieged white castle, beyond a tear in space and time"), "BT-007671": ("BT-005572", "SS Lucy Gray, evacuation ship"), "BT-007672": ("BT-005573", "Telos"), "BT-007673": ("BT-005573", "Peru"), "BT-007674": ("BT-006550", "Sir Manfred Grayle's home, London"), "BT-007675": ("BT-006550", "SS Lucia Minor"), "BT-007676": ("BT-006550", "Temple of the First, Metebelis IV")}
bad = [t for t, (h, p) in NEW.items() if not (B[t]["location"] == p and B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] == B[h]["storyId"] and B[t]["id"] == ID[t]["legacy beat id"] == CW[t]["beat id (legacy)"] and ID[t]["status"].startswith("active") and B[t]["v2"]["placeRating"] == "medium" and B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] and (not B[t].get("friends") or B[t]["v2"]["castSource"].startswith("INFERRED")))]
check("seven added scenes agree in data, registry and crosswalk, with assumed dates and labelled cast", not bad, bad)
check("three looked up and still unknown", all(B[t]["v2"]["placeRating"] == "none" and "TARDIS Guide" in B[t]["v2"]["placeRatingReview"] for t in ("BT-004608", "BT-004586", "BT-005189")))
sys.exit(1 if fails else 0)
