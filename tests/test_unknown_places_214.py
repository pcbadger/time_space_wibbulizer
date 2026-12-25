#!/usr/bin/env python3
"""The 214 entries with no place (The Dude, 25 Dec 2026, 07:15). Method: docs/research/unknown_places_214_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "unknown_places_214_v1.csv"), encoding="utf-8")))
P = [r for r in R if r["outcome"] == "placed"]
check("214 entries listed once, 123 placed", len(R) == 214 == len({r["beat id"] for r in R}) and len(P) == 123)
check("every placed entry names its source and is low or medium", all(r["why"] and r["rating"] in ("low", "medium") for r in P))
last = {}
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3 and r[1] == "location": last[r[0]] = r[3]
mine = [r for r in P if r["beat id"] in B and last.get(B[r["beat id"]]["id"], "").startswith("Unknown places (The Dude, 25 Dec")]
check("the data carries the place, unless a later correction replaced it", bool(mine) and all(B[r["beat id"]]["location"] == r["place"] and B[r["beat id"]]["v2"]["placeRating"] == r["rating"] for r in mine), len(mine))
check("a country that is our own reading is flagged as assumed", all("place-assumed" in B[r["beat id"]]["flags"] for r in mine if r["assumed"]))
unk = sum(b["v2"].get("placeRating") in ("none", "unknown") for b in B.values())
check("ratchet: unknown places may not rise above 91", unk <= 91, unk)
sys.exit(1 if fails else 0)
