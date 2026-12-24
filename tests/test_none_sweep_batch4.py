#!/usr/bin/env python3
"""None sweep batch 4 (The Dude, 23 Dec 2026): the Fifth and Thirteenth Doctor beats whose "none" rating had no review note. Method: docs/research/none_sweep_batch4_v1.py.
Checks: every decision is on file and matches the data; only rating and review-note fields were corrected (stored dates, places, IDs untouched); no beat in the two files still has a "none" with no review note;
nothing is above medium; every story has a row in the two-wiki audit; the global count of "none" ratings with no review note may never rise (ratchet)."""
import csv, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
R = os.path.join(ROOT, "docs", "research") + os.sep
dec = list(csv.DictReader(open(R + "none_sweep_batch4_decisions_v1.csv", encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 300, len(dec))
RET = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
live = [r for r in dec if r["beat id"] in B]
check("every decision for a beat no longer in the data is for a beat the registry shows as retired", all(r["beat id"] in RET for r in dec if r["beat id"] not in B))
CORR = list(csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")))
CORR = [r for r in CORR if r and r[0] in {d['beat id'] for d in dec}]   # only this batch's beats: other batches use the same owner-ruling reason wording
later = {(r[0], r[1]) for i, r in enumerate(CORR) if len(r) > 3 and not r[3].startswith("None sweep batch 4") and r[1] in ("v2.dateRating", "v2.placeRating", "v2.dateRatingReview", "v2.placeRatingReview") and any(len(q) > 3 and q[3].startswith("None sweep batch 4") and q[0] == r[0] and q[1] == r[1] for q in CORR[:i])}
def current(r): return (r["beat id"], "v2." + KEY[r["field"]]) not in later and r["beat id"] in B
bad = [(r["beat id"], r["field"]) for r in dec if current(r) and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"]]
check("each decision is in the data as an explicit rating, unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in dec if current(r) and not str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") or "").startswith("23 Dec 2026: looked at")]
check("each decision carries a review note saying what was looked at", not bad, bad[:5])
mine = [r for r in CORR if len(r) > 3 and (r[3].startswith("None sweep batch 4") or r[3].startswith("Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder"))]
RATE = ("v2.dateRating", "v2.placeRating", "v2.dateRatingReview", "v2.placeRatingReview")
rep = {r["beat id"] for r in dec if r["outcome"] in ("replaced", "replaced_place")}
check("stored dates, places and IDs are untouched except for the beats where the wiki replaced a placeholder (owner ruling 23 Dec 2026 19:47), which keep their old value in a before-correction field", mine and all(r[1] in RATE for r in mine if r[0] not in rep) and all(any(q[0] == b and q[1] == "v2.locationBeforeCorrection" for q in mine) for b in rep), (len(mine), len(rep)))
check("a replaced place is rated low (one wiki family)", all(r["rating"] == "low" for r in dec if r["outcome"] == "replaced"))
check("nothing is rated above medium", all(r["rating"] in ("none", "low", "medium") for r in dec))
check("a flagged or proposed field is rated none", all(r["rating"] == "none" for r in dec if r["outcome"] in ("flagged", "proposed")))
aud = {r["story"] for r in csv.DictReader(open(R + "none_sweep_batch4_two_wiki_audit_v1.csv", encoding="utf-8"))}
ev = {r["story"] for r in csv.DictReader(open(R + "none_sweep_batch4_evidence_v1.csv", encoding="utf-8"))}
import re
def norm(s): return re.sub(r"\s+", " ", s.lower().replace("\u2010", "-")).strip()
stories = {norm(re.sub(r"\s*\[.*", "", r["story"])) for r in dec}
have = {norm(s) for s in aud} | {norm(s) for s in ev}
check("every story in the decisions has a two-wiki audit or an evidence row", stories <= have, sorted(stories - have)[:5])
left = [b["id"] for f in ("doctor_05", "doctor_13") for b in json.load(open(os.path.join(ROOT, "data", f + ".json"), encoding="utf-8"))["beats"] if not b["id"].startswith("GL-") and ((b["v2"].get("dateRating") == "none" and not b["v2"].get("dateRatingReview")) or (b["v2"].get("placeRating") == "none" and not b["v2"].get("placeRatingReview")))]
check("no beat in the Fifth and Thirteenth Doctor files has a none rating with no review note", not left, left[:5])
fu = [r for r in dec if r["outcome"] in ("followup_place", "followup_range")]
FU = [r for r in CORR if len(r) > 3 and r[3].startswith("Owner rulings (The Dude, 23 Dec 2026): 19:47")]
check("follow-up (owner rulings 19:47, 20:28, 20:29): every follow-up decision is rated low, is in the data as low, and carries a review note", fu and all(r["rating"] == "low" and (r["beat id"] not in B or B[r["beat id"]]["v2"].get("mentionedIn") or (B[r["beat id"]]["v2"].get(KEY[r["field"]]) == "low" and "Step: sweep (follow-up)" in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")))) for r in fu), len(fu))
check("follow-up: a replaced place keeps its old value in v2.locationBeforeCorrection and a replaced date in v2.dateBeforeCorrection", all(any(q[0] == r["beat id"] and q[1] == ("v2.locationBeforeCorrection" if r["field"] == "place" else "v2.dateBeforeCorrection") for q in FU) for r in fu))
check("follow-up: a range date has yearFrom, yearTo and precision range, plotted at the midpoint; no unclassed world was put in band 12 without a class reason", all(r["beat id"] not in B or (B[r["beat id"]]["v2"].get("datePrecision") == "range" and abs(float(B[r["beat id"]]["year"]) - (B[r["beat id"]]["v2"]["yearFrom"] + B[r["beat id"]]["v2"]["yearTo"]) / 2) < 0.01) for r in fu if r["field"] == "date") and all("alien:" in r["finding"] for r in fu if r["field"] == "place" and B.get(r["beat id"]) and int(float(B[r["beat id"]]["y"])) == 12))
BASE = {"date": 2244, "place": 2016}   # none sweep batch 4: counts of "none" ratings with an empty review note on the integration base, after this batch
def count(k): return sum(1 for b in B.values() if b["v2"].get(k + "Rating") == "none" and not b["v2"].get(k + "RatingReview"))
check("ratchet: none ratings with no review note may not rise (dates %d, places %d)" % (count("date"), count("place")), count("date") <= BASE["date"] and count("place") <= BASE["place"], (count("date"), count("place")))
print("\nRESULT: " + ("PASS" if not fails else "FAIL (%d)" % len(fails)))
raise SystemExit(1 if fails else 0)
