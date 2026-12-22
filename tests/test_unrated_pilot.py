#!/usr/bin/env python3
"""Unrated review, pilot batch 1 (The Dude, 22 Dec 2026). Method and rules: docs/research/unrated_pilot_batch1_v1.py; plan: docs/unrated_confidence_plan_v1.md.
Checks: every decision is on file and matches the data; only rating and review-note fields were corrected (stored dates, places, IDs untouched); skipped fields stay unknown with a reason;
flagged disagreements are none; nothing is above medium; the rules behave as written; the number of unknown ratings may never rise (ratchet)."""
import csv, glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("pilot", os.path.join(ROOT, "docs", "research", "unrated_pilot_batch1_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "unrated_pilot_batch1_decisions_v1.csv"), encoding="utf-8")))
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 250, len(dec))
KEY = {"date": "dateRating", "place": "placeRating"}
# Supersession (Chas, round 476): a later, non-pilot correction row on a rating field is a legitimate improvement, so the historical decision is no longer asserted against the live data for that field.
SUPERSEDED = {(r[0], r[1]) for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and not r[3].startswith("Unrated review pilot batch 1")}
def later(r): return (r["beat id"], "v2." + KEY[r["field"]]) in SUPERSEDED
rated = [r for r in dec if r["rating"]]; skipped = [r for r in dec if not r["rating"]]
bad = [(r["beat id"], r["field"]) for r in rated if not later(r) and (B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"] or B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Basis"))]
check("each rated decision is in the data as an explicit rating (no migration note), unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in rated if not later(r) and not (P.LOOKED in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")) and r["source family"] in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review"))]
check("each rated decision carries a review note naming the source and the date looked at", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in skipped if not later(r) and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != "unknown" or not r["flag"] or not r["finding"]]
check("each skipped field is still unknown and says why", not bad, bad[:5])
check("nothing is rated above medium from one source family; a high needs The Dude's own information", all(r["rating"] in ("medium", "low", "none") or (r["rating"] == "high" and "The Dude" in r["finding"]) for r in rated))
fl = [r for r in dec if r["flag"] == "wiki disagrees"]
check("flagged disagreements are rated none and are date findings", fl and all(r["rating"] == "none" and r["field"] == "date" for r in fl), len(fl))
# only rating fields and their notes were corrected for these beats
reasons = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[3].startswith("Unrated review pilot batch 1")]
check("a hand reading of The Dude's is credited to The Dude, not to wiki metadata", all(r["source family"].startswith("The Dude") for r in rated if r["finding"].startswith("hand reading: The Dude")) and all(("The Dude" in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")) or later(r)) for r in rated if r["finding"].startswith("hand reading: The Dude")))
check("the pilot's correction rows touch only the four rating and review fields", {r[1] for r in reasons} == {"v2.dateRating", "v2.dateRatingReview", "v2.placeRating", "v2.placeRatingReview"}, sorted({r[1] for r in reasons}))
check("one rating row and one note row per rated decision", len(reasons) == 2 * len(rated), (len(reasons), len(rated)))
# rerun: nothing new to apply
again = P.run()
check("rerunning the method on the data finds nothing more to rate", all(not r[5] for r in again), [r[0] for r in again if r[5]][:5])
check("every skipped decision still open in the data is still open in the rerun (later batches may rate others)", {(r["beat id"], r["field"]) for r in skipped if not later(r)} <= {(r[0], r[3]) for r in again})
check("second pass: every hand reading is a rated decision, and says so", all(any(r['beat id'] == k[0] and r['field'] == k[1] and r['rating'] == v[0] and r['finding'].startswith('hand reading') for r in dec) for k, v in P.HAND.items()))
check("second pass: hand readings never exceed medium and only the listed words are used", all(v[0] in ('medium', 'low', 'none') or (v[0] == 'high' and 'The Dude' in v[1]) for v in P.HAND.values()))
# the rules
def ev(years="", ranges="", cen="", places="", note="Somewhere", page="Page (TV story)", src="Tardis Wiki (local dump)"):
    return [{"story": "S", "medium": "TV", "source": src, "page": page, "setting note": note, "years stated": years, "year ranges stated": ranges, "century ranges stated": cen, "places stated": places}]
def bt(year, loc): return {"id": "X", "year": year, "location": loc, "title": "S", "yearLabel": "", "v2": {}}
check("date: the stated year is medium", P.decide_date(bt(1813.45, "x"), ev("1813"))[0] == "medium")
check("date: inside a stated range or decade is low", P.decide_date(bt(2007.7, "x"), ev(ranges="2000-2009"))[0] == "low" and P.decide_date(bt(2035.0, "x"), ev("2024", "2024-2080"))[0] == "low")
check("date: within 1% of a stated c. value is low", P.decide_date(bt(501950.0, "x"), ev("500000"))[0] == "low")
r = P.decide_date(bt(2025.35, "x"), ev("2019")); check("date: a different stated year is none and flagged", r[0] == "none" and r[3] == "wiki disagrees")
r = P.decide_date(bt(2025.35, "x"), ev("1966;2323")); check("date: a page with several other years is left unknown (multi-setting), never none", r[0] is None and r[3] == "skipped: multi-setting page")
r = P.decide_date(bt(3850, "x"), ev()); check("date: a page with no year is none and not flagged", r[0] == "none" and r[3] == "")
check("place: a specific word is medium, a region word only is low", P.decide_place(bt(1, "England — Bath (1813)"), ev(note="Pemberton manor; Bath", places="Bath"))[0] == "medium" and P.decide_place(bt(1, "Greater London — UNIT Headquarters"), ev(note="UNIT HQ, City of London", places="London"))[0] == "low")
check("place: a page with no place is none; a place we cannot match is skipped, never none", P.decide_place(bt(1, "Earth — x"), ev(note="", places=""))[0] == "none" and P.decide_place(bt(1, "Earth — Ruby Road"), ev(note="Torcaldi", places="Torcaldi"))[0] is None)
# ratchet: the unknown ratings may never rise (pilot result: 1,842 date, 2,334 place)
ud = sum(1 for b in B.values() if b["v2"].get("dateRating") == "unknown"); up = sum(1 for b in B.values() if b["v2"].get("placeRating") == "unknown")
check("ratchet: unknown date ratings are at most 1,842 and unknown place ratings at most 2,334", ud <= 1842 and up <= 2334, (ud, up))
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
