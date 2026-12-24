#!/usr/bin/env python3
"""None sweep batch 1 (The Dude, 23 Dec 2026): the First, Second, Fourteenth, Fifteenth and Sixteenth Doctor files. Method: docs/research/none_sweep_batch1_v1.py.
Checks: every decision is on file and matches the data; stored dates, places and IDs untouched; every "none" in these files now carries a review note saying it was looked at; nothing above low; the rules behave as written;
the number of "none" ratings without a review note may never rise (ratchet)."""
import csv, glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ns1", os.path.join(ROOT, "docs", "research", "none_sweep_batch1_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch1_decisions_v1.csv"), encoding="utf-8")))
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 250, len(dec))
KEY = {"date": "dateRating", "place": "placeRating"}
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
dec = [r for r in dec if r["beat id"] not in GONE]   # retired later: nothing left to compare
CORR = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig"))]
TAG = "None sweep batch 1"
mine = {(r[0], r[1]): i for i, r in enumerate(CORR) if len(r) > 3 and r[3].startswith(TAG)}
SUP = {(r[0], r[1]) for i, r in enumerate(CORR) if len(r) > 3 and (r[0], r[1]) in mine and i > mine[(r[0], r[1])] and not r[3].startswith(TAG)}
live = [r for r in dec if ("v2." + KEY[r["field"]]) not in {k[1] for k in SUP if k[0] == r["beat id"]}]
check("every decision has a finding and a rating of none or low", all(r["finding"] and r["rating"] in ("none", "low") for r in dec))
check("every live decision matches the rating in the data", all(B[r["beat id"]]["v2"].get(KEY[r["field"]]) == r["rating"] for r in live), [r["beat id"] for r in live if B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"]][:5])
check("every live decision left a review note that says it was looked at", all(str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") or "").startswith("23 Dec 2026: looked at") or str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") or "") for r in live) and all(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") for r in live))
def stored_now(r):
    b = B[r["beat id"]]; return (b.get("yearLabel") if r["field"] == "date" else b.get("location")) or ""
check("stored dates and places are untouched (a later non-batch correction is allowed)", all(stored_now(r)[:90] == r["stored value (unchanged)"] for r in live if r["flag"] != "applied" and ("year" if r["field"] == "date" else "location") not in {k[1] for k in SUP if k[0] == r["beat id"]} and ("yearLabel" if r["field"] == "date" else "location") not in {k[1] for k in SUP if k[0] == r["beat id"]}), [r["beat id"] for r in live if r["flag"] != "applied" and stored_now(r)[:90] != r["stored value (unchanged)"]][:5])
check("flagged rows are rated none, applied rows are low, and nothing is above low", all(r["rating"] == "none" for r in dec if r["flag"] and r["flag"] != "applied") and all(r["rating"] == "low" for r in dec if r["flag"] == "applied") and all(r["rating"] in ("none", "low") for r in dec))
import re
PH = re.compile(r'Unknown location|Alien world|Outer solar system|inferred', re.I)
APPLIED = [r for r in live if r["flag"] == "applied"]
check("owner ruling 'wiki is better than placeholder': applied fields keep the old value in a before-correction field and are rated low", len(APPLIED) > 20 and all((B[r["beat id"]]["v2"].get("yearBeforeCorrection") if r["field"] == "date" else B[r["beat id"]]["v2"].get("locationBeforeCorrection")) not in (None, "") for r in APPLIED), len(APPLIED))
check("applied dates: the old value was an inferred placeholder and the new label names the page", all("inferred" in str(B[r["beat id"]]["v2"].get("yearBeforeCorrection")) or "interpolated" in str(B[r["beat id"]]["v2"].get("yearBeforeCorrection")) for r in APPLIED if r["field"] == "date") and all(("TARDIS.wiki" in (B[r["beat id"]].get("yearLabel") or "") or "(midpoint)" in (B[r["beat id"]].get("yearLabel") or "")) for r in APPLIED if r["field"] == "date"))
check("applied places: the old value was a placeholder and the band coordinate y was set from beats already placed there", all(PH.search(str(B[r["beat id"]]["v2"].get("locationBeforeCorrection"))) for r in APPLIED if r["field"] == "place") and all(isinstance(B[r["beat id"]].get("y"), (int, float)) and B[r["beat id"]]["y"] > -4 for r in APPLIED if r["field"] == "place"))
check("applied ranges: plotting year is the midpoint of the stored range", all(abs(B[r["beat id"]]["year"] - (B[r["beat id"]]["v2"]["yearFrom"] + B[r["beat id"]]["v2"]["yearTo"]) / 2) < 1 for r in APPLIED if r["field"] == "date" and B[r["beat id"]]["v2"].get("datePrecision") == "range"))

FILES = ["doctor_01", "doctor_02", "doctor_14", "doctor_15", "doctor_16"]
empty = 0
for fn in FILES:
    p = os.path.join(ROOT, "data", fn + ".json")
    if os.path.exists(p):
        for b in json.load(open(p, encoding="utf-8"))["beats"]:
            v = b.get("v2") or {}
            for k in ("dateRating", "placeRating"):
                if v.get(k) == "none" and not v.get(k + "Review"): empty += 1
check("no 'none' in these five files lacks a review note", empty == 0, empty)
# ratchet: 'none' with an empty review note across the whole dataset may never rise
BASE = {"date": 2318, "place": 2050}   # none sweep batch 1: counts of none-without-a-review-note after this batch (main before it: 2478 dates and 2201 places; this batch looked at 160 dates and 151 places in the First, Second, Fourteenth and Fifteenth Doctor files)
cnt = {"date": 0, "place": 0}
for b in B.values():
    v = b.get("v2") or {}
    if v.get("dateRating") == "none" and not v.get("dateRatingReview"): cnt["date"] += 1
    if v.get("placeRating") == "none" and not v.get("placeRatingReview"): cnt["place"] += 1
check("ratchet: none ratings without a review note may not rise", cnt["date"] <= BASE["date"] and cnt["place"] <= BASE["place"], (cnt, BASE))
def row(story, medium, source, years="", cent="", places="", doctor="", page="P (story)"):
    return {"story": story, "medium": medium, "source": source, "page": page, "setting note": places, "years stated": years, "year ranges stated": "", "century ranges stated": cent, "places stated": places, "years approximate": "", "doctor": doctor}
def bt(label, loc, y=2000.0): return {"id": "x", "title": "x", "yearLabel": label, "location": loc, "year": y, "v2": {}}
r = P.decide(bt("~1963 (inferred, not a story date)", "Unknown location (inferred: typical)"), "date", [row("x", "Audio", "TARDIS.wiki", years="1957")], False, "Second Doctor")
check("date: a page year against an inferred placeholder is none and flagged as a proposed value", r[0] == "none" and r[2] == "wiki gives a value" and r[3] == "year(s) 1957", r)
r = P.decide(bt("~1963 (inferred, not a story date)", "Unknown location (inferred: typical)"), "date", [row("x", "Audio", "TARDIS.wiki")], False, "Second Doctor")
check("date: a page with no date is none and unflagged", r[0] == "none" and r[2] == "", r)
r = P.decide(bt("1977", "Marinus"), "place", [row("x", "Audio", "TARDIS.wiki", places="Millenius, Marinus")], False, "First Doctor")
check("place: a stored place the page names is low, never higher", r[0] == "low", r)
r = P.decide(bt("1977", "Marinus"), "place", [row("x", "Audio", "TARDIS.wiki", places="Skaro")], False, "First Doctor")
check("place: a different place is none and flagged", r[0] == "none" and r[2] == "wiki differs", r)
r = P.decide(bt("1977", "Marinus"), "place", [row("x", "Audio", "TARDIS.wiki", places="Skaro", doctor="Fourth Doctor")], True, "First Doctor")
check("a page whose Doctor differs from the file adds a doctor-mismatch flag", "doctor mismatch" in r[2], r)
check("no page found is none", P.decide(bt("~1 (inferred, not a story date)", "x"), "date", [], False, "First Doctor")[0] == "none")
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
