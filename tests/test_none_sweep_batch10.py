#!/usr/bin/env python3
"""None sweep batch 10, Eleventh Doctor (The Dude, 23 Dec 2026). Method: docs/research/none_sweep_batch10_v1.py.
Checks: every decision matches the data (rating and a review note that says it was looked at); stored dates and places are untouched except the 13 interpolated dates replaced under decision rule 1 (before-value kept; ranges plot at their midpoint);
flagged disagreements stay none; nothing is above medium; no "none" with an empty review note is left in the file (ratchet)."""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "data", "doctor_11.json"), encoding="utf-8"))["beats"]}
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch10_decisions_v1.csv"), encoding="utf-8")))
OUT = "outcome (a supported, b disagrees, c looked nothing usable, d interpolation replaced)"
NEW = "new value (outcome d year, e range, p place and y)"
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) == 561, len(dec))
live = [r for r in dec if not r["beat id"].startswith("GL-")]
CORR = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig"))]
later = {(r[0], r[1]) for i, r in enumerate(CORR) if len(r) > 3 and not r[3].startswith("None sweep batch 10") and r[1] in ("v2.dateRating", "v2.placeRating", "v2.dateRatingReview", "v2.placeRatingReview", "year", "yearLabel", "location")}
def live_ok(r): return (r["beat id"], "v2." + KEY[r["field"]]) not in later and (r["beat id"], "v2." + KEY[r["field"]] + "Review") not in later
bad = [r["beat id"] for r in live if live_ok(r) and (B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"] or not str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review", "")).startswith("23 Dec 2026: looked at"))]
check("every decision matches the data: the rating and a review note that says the field was looked at", not bad, bad[:5])
bad = [r["beat id"] for r in live if live_ok(r) and r[OUT] in ("a", "c", "b") and r["field"] == "date" and B[r["beat id"]].get("yearLabel", "")[:90] != r["stored value (unchanged unless outcome d)"]]
check("dates marked unchanged are untouched", not bad, bad[:5])
bad = [r["beat id"] for r in live if live_ok(r) and r["field"] == "place" and r[OUT] != "p" and B[r["beat id"]].get("location", "")[:90] != r["stored value (unchanged unless outcome d)"]]
check("places are untouched except the 20 placeholders replaced by one clear Earth or TARDIS place", not bad, bad[:5])
rep = [r for r in live if r[OUT] in ("d", "e") and live_ok(r)]
pl = [r for r in live if r[OUT] == "p" and live_ok(r)]
check("replaced places keep the placeholder in v2.locationBeforeCorrection, take the wiki place and the band, and are rated low", all("nknown location" in str(B[r["beat id"]]["v2"].get("locationBeforeCorrection", "")) and B[r["beat id"]]["location"] == r[NEW].split(" | ")[0] and B[r["beat id"]]["v2"]["placeRating"] == "low" and (r[NEW].split(" | ")[1] == "None" or abs(B[r["beat id"]]["y"] - float(r[NEW].split(" | ")[1])) < 1e-9) for r in pl), len(pl))
check("replaced dates keep the interpolated label in v2.yearBeforeCorrection", all("inferred" in str(B[r["beat id"]]["v2"].get("yearBeforeCorrection", "")) or "interpolat" in str(B[r["beat id"]]["v2"].get("yearBeforeCorrection", "")) for r in rep), len(rep))
check("a replaced single year plots at that year; a range plots at its midpoint", all((abs(B[r["beat id"]]["year"] - float(r[NEW])) < 1e-9) if r[OUT] == "d" else (B[r["beat id"]]["v2"].get("datePrecision") == "range" and abs(B[r["beat id"]]["year"] - (B[r["beat id"]]["v2"]["yearFrom"] + B[r["beat id"]]["v2"]["yearTo"]) / 2) < 1e-9) for r in rep))
check("nothing above medium; replacements (d, e, p) are low", all(r["rating"] in ("none", "low", "medium") for r in dec) and all(r["rating"] == "low" for r in dec if r[OUT] in ("d", "e", "p")))
check("flagged disagreements are none and flagged", all(r["rating"] == "none" and r["flag"] == "wiki disagrees" for r in dec if r[OUT] == "b"))
left = [(b["id"], k) for b in B.values() for k in ("dateRating", "placeRating") if b["v2"].get(k) == "none" and not b["v2"].get(k + "Review") and not b["id"].startswith("GL-")]
check("ratchet: no none with an empty review note is left in the Eleventh Doctor file", not left, left[:5])
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
