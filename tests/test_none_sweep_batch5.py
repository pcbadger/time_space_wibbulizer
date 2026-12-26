#!/usr/bin/env python3
"""None sweep batch 5, the Sixth Doctor (The Dude, 23 Dec 2026). Method and rules: docs/research/none_sweep_batch5_v1.py.
Checks: every decision is on file and matches the data; every none rating of the Sixth Doctor file now carries a review note saying it was looked at; nothing is rated above medium from one source family; a placeholder replaced under rule 1
keeps its old value in a before-correction field; the number of none ratings without a review note may never rise (ratchet)."""
import csv, glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GL_REPO', ROOT)
spec = importlib.util.spec_from_file_location("ns5", os.path.join(ROOT, "docs", "research", "none_sweep_batch5_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        x = json.load(open(f, encoding="utf-8")); 
        for b in (x if isinstance(x, list) else x.get("beats", [])): B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch5_decisions_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 300, len(dec))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
dec = [r for r in dec if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
CORR = list(csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")))
mine = [r for r in CORR if len(r) > 3 and r[3].startswith(("None sweep batch 5, Sixth Doctor", "None sweep batch 5 rule 1"))]
later = {(r[0], r[1]) for i, r in enumerate(CORR) if len(r) > 3 and not r[3].startswith(("None sweep batch 5, Sixth Doctor", "None sweep batch 5 rule 1")) and any(m[0] == r[0] and m[1] == r[1] for m in mine) and i > max(j for j, m in enumerate(CORR) if m is not None and len(m) > 3 and m[3].startswith("None sweep batch 5") and m[0] == r[0] and m[1] == r[1])}
def live(r): return r["beat id"] in B and (r["beat id"], "v2." + KEY[r["field"]]) not in later
rated = [r for r in dec if r["rating"]]
bad = [(r["beat id"], r["field"]) for r in rated if live(r) and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"]]
check("each rated decision is in the data as an explicit rating, unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and not r["flag"].startswith("skipped") and P.LOOKED not in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review"))]
check("each decision carries a review note naming the date looked at", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and not r["rating"] and not r["flag"].startswith("skipped") and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != "none"]
check("a field with no rating in the decisions is still none (looked, nothing usable)", not bad, bad[:5])
check("nothing is rated above medium from one source family", all(r["rating"] in ("", "none", "low", "medium") for r in dec))
rule1 = [r for r in dec if r["step"] == "sweep (rule 1)"]
bad = [r["beat id"] for r in rule1 if live(r) and r["beat id"] in B and not (B[r["beat id"]]["v2"].get("locationBeforeCorrection") if r["field"] == "place" else B[r["beat id"]]["v2"].get("dateBeforeCorrection"))]
check("a placeholder replaced under rule 1 keeps its old value in a before-correction field", not bad, bad[:5])
bad = [r["beat id"] for r in rule1 if r["field"] == "place" and live(r) and B[r["beat id"]].get("location") and B[r["beat id"]]["location"].lower().startswith("unknown location (inferred")]
check("a place replaced under rule 1 is no longer the placeholder", not bad, bad[:5])
check("only rating, review, replacement and before-correction fields were touched", {r[1] for r in mine} <= {"v2.dateRating", "v2.dateRatingReview", "v2.placeRating", "v2.placeRatingReview", "year", "yearLabel", "location", "y", "v2.yearBeforeCorrection", "v2.dateStatus", "v2.dateSource", "v2.dateBeforeCorrection", "v2.yearFrom", "v2.yearTo", "v2.datePrecision", "v2.locationBeforeCorrection", "v2.locationStatus", "v2.locationSource"}, sorted({r[1] for r in mine}))
blank = [(b["id"], f) for b in B.values() if b["id"] in {r["beat id"] for r in dec} for f in ("date", "place") if b["v2"].get(KEY[f]) == "none" and not b["v2"].get(KEY[f] + "Review")]
check("every none rating of the swept beats now has a review note", not blank, blank[:5])
# the rules
check("years: a stated year, a range, a decade and a century are parsed", P.parse_years("England, September 1986")[0] == {1986} and P.parse_years("England, 2150 BC")[0] == {-2150} and P.parse_years("Earth, the 1980s")[1] == [(1980, 1989)] and P.parse_years("England, 21st century")[2] == [(2001, 2100)])
check("place names: dates and vague time words are dropped, templates are split", P.clean_place("London, January 1986 and 1720") == ["London"] and P.clean_place("{{il|Gallifrey|England, 2014|Peru, 2014}}") == ["Gallifrey", "England", "Peru"])
# ratchet: none ratings without a review note may never rise
BASE = {"date": 2304, "place": 2039}   # counts on this branch after the batch 5 sweep: 174 dates and 162 places of the Sixth Doctor file now carry a review note (main had 2478 and 2201)
cur = {f: sum(1 for b in B.values() if (b.get("v2") or {}).get(KEY[f]) == "none" and not (b.get("v2") or {}).get(KEY[f] + "Review")) for f in ("date", "place")}
check("ratchet: none ratings without a review note never rise", all(cur[f] <= BASE[f] for f in BASE), cur)
print("\nRESULT:", "PASS" if not fails else "FAIL"); sys.exit(1 if fails else 0)
