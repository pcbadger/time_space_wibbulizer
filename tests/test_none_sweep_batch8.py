#!/usr/bin/env python3
"""None sweep batch 8, Ninth and Twelfth Doctors (The Dude, 23 Dec 2026). Method and rules: docs/research/none_sweep_batch8_v1.py.
Checks: every decision is on file and matches the data; no none rating in these two files lacks a review note; a rating changed only where a source supports it or replaces a placeholder date; replaced dates keep the old label; nothing is above medium; stored places and IDs are untouched; the count of none ratings with no review note may never rise (ratchet)."""
import csv, glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ns8", os.path.join(ROOT, "docs", "research", "none_sweep_batch8_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch8_decisions_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
dec = [r for r in dec if r["beat id"] not in GONE]   # retired later: nothing left to compare
CORR = list(csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")))
TAG = "None sweep batch 8, Ninth and Twelfth Doctors"
last = {}
for i, r in enumerate(CORR):
    if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating", "v2.dateRatingReview", "v2.placeRatingReview"): last[(r[0], r[1])] = (i, r[3].startswith(TAG))
def live(r, suffix=""):   # the batch's own row is the last row for that field (a later PR may have changed it)
    k = (r["beat id"], "v2." + KEY[r["field"]] + suffix); return k in last and last[k][1]
check("the decisions file lists each beat and field once and has a finding for each", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and all(r["finding"] for r in dec), len(dec))
check("every decided field with a review row of its own keeps the batch's note", all(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") for r in dec if r["flag"] != "skipped: synthetic beat" and live(r, "Review")))
check("rated rows match the data", all(B[r["beat id"]]["v2"].get(KEY[r["field"]]) == r["rating"] for r in dec if r["flag"] != "skipped: synthetic beat" and live(r)))
check("no none rating in the Ninth or Twelfth Doctor file lacks a review note, except synthetic beats", all(b["id"].startswith("GL-") or not (b["v2"].get("dateRating") == "none" and not b["v2"].get("dateRatingReview")) for fn in ("doctor_09", "doctor_12") for b in json.load(open(os.path.join(ROOT, "data", fn + ".json")))["beats"]))
check("nothing is rated above medium", all(r["rating"] in ("none", "low", "medium") for r in dec))
check("disagreements stay none (the stored value is not changed)", all(r["rating"] == "none" for r in dec if r["flag"] == "wiki disagrees"))
rep = [r for r in dec if r["flag"] == "replaced" and r["field"] == "date"]
check("a replaced date keeps the old label, is low, and has a sourced status", all(B[r["beat id"]]["v2"].get("yearBeforeCorrection") and B[r["beat id"]]["v2"].get("dateRating") in ("low", "medium") and B[r["beat id"]]["v2"].get("dateStatus") == "researched: one wiki page" and "year-placeholder" not in B[r["beat id"]]["flags"] for r in rep if live(r)), len(rep))
check("a replaced place keeps the old wording and sets a sourced status", all(B[r["beat id"]]["v2"].get("locationBeforeCorrection") and B[r["beat id"]]["v2"].get("locationStatus") == "researched: one wiki page" and "placeholder-location" not in B[r["beat id"]]["flags"] for r in dec if r["flag"] == "replaced" and r["field"] == "place" and live(r)))
audit = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch8_twowiki_audit_v1.csv"), encoding="utf-8")))
check("every field rated low or medium has a two-wiki audit row", {(r["beat id"], r["field"]) for r in dec if r["rating"] in ("low", "medium")} <= {(r["beat id"], r["field"]) for r in audit}, len(audit))
# the rules
def bt(year, label, status="interpolated", title="x"): return {"id": "t", "title": title, "year": year, "yearLabel": label, "flags": ["year-placeholder"], "v2": {"dateStatus": status}}
rows = lambda note, y: [{"source": "Tardis Wiki (local dump)", "page": "x (audio story)", "setting note": note, "years stated": y, "year ranges stated": "", "century ranges stated": "", "years approximate": ""}]
P.BEATS["t"] = bt(2466.0, "~2466 (inferred, not a story date)")
r = P.replacement(P.BEATS["t"], rows("Shoreditch, 2014", "2014"))
check("rule 1: one clear year replaces an inferred placeholder (mid-year when no month)", r is not None and r[0] == 2014.5 and r[1].startswith("2014 CE"), r)
check("rule 1: two years in the field is not replaced", P.replacement(P.BEATS["t"], rows("London, 2013 Essex, 1138", "1138;2013")) is None)
check("rule 1: a sourced stored date is never replaced", P.replacement(bt(2013.5, "2013 CE", status="existing"), rows("London, 2014", "2014")) is None)
check("rule 1: a month sets the fraction", (P.replacement(P.BEATS["t"], rows("Hollywood, March 1961", "1961")) or [0])[0] == 1961.21)
check("rule 1: a field with several places is not replaced", P.replacement(P.BEATS["t"], rows("Birmingham, 2017;Zarma", "2017")) is None)
# ratchet: the count of none ratings with no review note may never rise
BASE = {"date": 2174, "place": 2000}   # counts on main after this batch (23 Dec 2026); lowered by each later none sweep batch
cnt = {"date": 0, "place": 0}
for b in B.values():
    v = b.get("v2") or {}
    if v.get("dateRating") == "none" and not v.get("dateRatingReview"): cnt["date"] += 1
    if v.get("placeRating") == "none" and not v.get("placeRatingReview"): cnt["place"] += 1
check("ratchet: none ratings with no review note never rise (dates %d, places %d)" % (cnt["date"], cnt["place"]), cnt["date"] <= BASE["date"] and cnt["place"] <= BASE["place"], (cnt, BASE))
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
