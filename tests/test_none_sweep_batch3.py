#!/usr/bin/env python3
"""None sweep batch 3 (The Dude, 23 Dec 2026). Method and rules: docs/research/none_sweep_batch3_fourth_v1.py.
Checks: every decision is on file and matches the data; only rating and review-note fields were corrected (stored dates and places untouched);
no Fourth Doctor "none" is left without a review note (none now means looked); flagged disagreements stay none; nothing is above medium;
the number of unreviewed "none" ratings in the whole dataset may never rise (ratchet)."""
import csv, glob, importlib.util, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ns3", os.path.join(ROOT, "docs", "research", "none_sweep_batch3_fourth_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch3_fourth_decisions_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 450, len(dec))
CORR = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig"))]
CORR = [r for r in CORR if r and r[0] in {d['beat id'] for d in dec}]   # only this batch's beats: other batches use the same owner-ruling reason wording
mine = [r for r in CORR if len(r) > 3 and (r[3].startswith(P.REASON) or r[3].startswith(P.OWNER))]
RATING = ("v2.dateRating", "v2.dateRatingReview", "v2.placeRating", "v2.placeRatingReview")
last = {}
for i, r in enumerate(CORR):
    if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and (r[3].startswith(P.REASON) or r[3].startswith(P.OWNER)): last[(r[0], r[1])] = i
later = {(r[0], r[1]) for i, r in enumerate(CORR) if len(r) > 3 and (r[0], r[1]) in last and i > last[(r[0], r[1])] and not (r[3].startswith(P.REASON) or r[3].startswith(P.OWNER))}
def later_changed(r): return any(c[0] == r["beat id"] and c[1] in ("year", "yearLabel", "location") and not (c[3].startswith(P.REASON) or c[3].startswith(P.OWNER)) for c in CORR)
def live(r): return r["beat id"] in B and ("v2." + KEY[r["field"]]) and (r["beat id"], "v2." + KEY[r["field"]]) not in later
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"]]
check("each decision is in the data as its rating, unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and not (P.LOOKED in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")) and r["source family"] in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review"))]
check("each decision carries a review note naming the source and the date looked at", not bad, bad[:5])
applied = [r for r in dec if r["step"].startswith("The Dude")]
bad = [(r["beat id"], r["field"]) for r in dec if r["beat id"] in B and not r["step"].startswith("The Dude") and r["stored value before"][:30] != (B[r["beat id"]]["yearLabel"] if r["field"] == "date" else B[r["beat id"]]["location"])[:30] and not later_changed(r)]
check("stored dates and places are unchanged, except the ones replaced under the owner ruling", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in applied if live(r) and (r["rating"] != "low" or str(B[r["beat id"]]["v2"].get("dateBeforeCorrection" if r["field"] == "date" else "locationBeforeCorrection"))[:30] != r["stored value before"][:30])]
check("each replaced placeholder is rated low and its old value is kept in the before-correction field", not bad, bad[:5])
check("a replaced value is only ever an inferred placeholder", all(("inferred" in r["stored value before"].lower() or "interpolated" in r["stored value before"].lower() or r["stored value before"].lower().startswith("unknown location")) for r in applied))
check("the sweep's correction rows touch only the rating and review fields, plus the placeholder fields the owner ruling replaced", {r[1] for r in mine if r[3].startswith(P.REASON)} <= set(RATING) and {r[1] for r in mine} <= set(RATING) | {"year", "yearLabel", "location", "y", "flags", "dateConfidence", "locationConfidence", "v2.dateBeforeCorrection", "v2.locationBeforeCorrection", "v2.dateStatus", "v2.dateSource", "v2.locationStatus", "v2.locationSource", "v2.yearFrom", "v2.yearTo", "v2.datePrecision"}, sorted({r[1] for r in mine}))
check("one rating row and one note row per decision", len([r for r in mine if r[1] in RATING]) == 2 * len(dec), (len([r for r in mine if r[1] in RATING]), len(dec)))
check("nothing is rated above medium from one source family", all(r["rating"] in ("none", "low", "medium") for r in dec))
check("flagged disagreements are rated none", all(r["rating"] == "none" for r in dec if r["flag"] == "wiki disagrees"))
left = [(b["id"], f) for b in B.values() if b["id"] in {r["beat id"] for r in dec} for f in ("date", "place") if b["v2"].get(KEY[f]) == "none" and not b["v2"].get(KEY[f] + "Review")]
check("no swept beat is left with a none and no review note", not left, left[:5])
check("rerunning the sweep finds nothing more to do", not P.cohort(), len(P.cohort()))
ev = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch3_fourth_evidence_v1.csv"), encoding="utf-8")))
check("the evidence file holds one row per story and medium, short facts only", len({(r["story"], r["medium"]) for r in ev}) == len(ev) and all(len(r["setting note"]) < 200 for r in ev), len(ev))
# ratchet: the number of "none" ratings with no review note, over the whole dataset, may never rise
BASE = {"date": 2205, "place": 1960}   # none sweep batch 3: unreviewed none ratings after the Fourth Doctor sweep
cur = {k: sum(1 for b in B.values() if (b.get("v2") or {}).get(KEY[k]) == "none" and not (b.get("v2") or {}).get(KEY[k] + "Review")) for k in KEY}
check("ratchet: unreviewed none ratings never rise", all(cur[k] <= BASE[k] for k in KEY), (cur, BASE))
print("RESULT: " + ("FAIL (%d)" % len(fails) if fails else "PASS")); raise SystemExit(1 if fails else 0)
