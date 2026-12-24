#!/usr/bin/env python3
"""Assumed dates and places (The Dude, 24 Dec 2026, 09:33 and 09:57): docs/research/assumed_dates_v1.csv and its script. Every assumed date is low, flagged, inside its range, and never touches a parked beat or a date with a source."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + ("" if ok else "  %s" % (d,)))
    if not ok: fails.append(n)
B = {b["id"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = [r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "assumed_dates_v1.csv"), encoding="utf-8"))]
last = {}
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3 and r[1] in ("year", "v2.dateRating"): last[r[0]] = r[3]
live = [r for r in R if r["beat id"] in B and last.get(r["beat id"], "").startswith("Assumed date (The Dude, 24 Dec")]   # a later, better date replaces an assumed one
bad = [r["beat id"] for r in live if B[r["beat id"]]["v2"].get("dateRating") != "low" or "date-assumed" not in B[r["beat id"]]["flags"] or "reasoned date" not in B[r["beat id"]]["v2"]["dateRatingReview"]]
check("every assumed date is rated low, flagged date-assumed and says it is reasoned", not bad, bad[:5])
bad = [r["beat id"] for r in live if not int(r["year from"]) <= B[r["beat id"]]["year"] <= int(r["year to"])]
check("every assumed date plots inside its range", not bad, bad[:5])
W = {"alien": 1000, "vortex": 2000, "gal": 200, "human": 300, "solar": 150, "earth-present": 4}
bad = [r["beat id"] for r in R if r["rule"] in W and int(r["year to"]) - int(r["year from"]) != W[r["rule"]] and int(r["year from"]) != 1]
check("each rule uses its ruled width (present-day Earth plus or minus 2)", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["plot"] == "keep" and B[r["beat id"]]["yearLabel"] != r["value before"]]
check("a real stored year keeps its label", not bad, bad[:5])
check("no parked beat has an assumed date", not [r for r in live if B[r["beat id"]]["v2"].get("parked")])
P = [r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "assumed_places_v1.csv"), encoding="utf-8")) if r["beat id"] in B and "24 Dec 2026" in str(B[r["beat id"]]["v2"].get("locationSource")) and B[r["beat id"]]["location"] == r["place"]]
check("assumed places are on file", len(P) == 426, len(P))
bad = [r["beat id"] for r in P if B[r["beat id"]]["v2"].get("placeRating") != "low" or ("place-assumed" in (B[r["beat id"]].get("flags") or [])) != (r["assumed flag"] == "yes")]
check("every assumed place is low, and flagged place-assumed unless a source or ruling gives it", not bad, bad[:5])
bad = [r["beat id"] for r in P if r["band"] and int(r["band"]) >= 0 and int(B[r["beat id"]]["y"] // 1) != int(r["band"])]
check("every assumed place plots in its band", not bad, bad[:5])
bad = [r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "untelevised_category_v1.csv"), encoding="utf-8")) if r["beat id"] in B and (B[r["beat id"]]["category"] != "untelevised" or "untelevised" not in B[r["beat id"]]["flags"])]
check("guides, letters and poems are in untelevised adventures", not bad, bad[:5])
bad = [r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "reference_works_v1.csv"), encoding="utf-8")) if r["beat id"] in B and "reference" not in (B[r["beat id"]].get("flags") or [])]
check("reference works carry the flag reference", not bad, bad[:5])
check("no comic uses the bare stand-in 'Outer solar system' (one beat is an owner ruling)", [b["id"] for b in B.values() if b["location"] == "Outer solar system"] == ["V2-METACR-0004"])
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
