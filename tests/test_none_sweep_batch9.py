#!/usr/bin/env python3
"""None sweep batch 9, the Tenth Doctor file (The Dude, 23 Dec 2026). Method and rules: docs/research/none_sweep_batch9_tenth_v1.py.
Checks: every decision is on file and matches the data; only rating, review-note and the approved replacement fields were corrected; nothing is above low; a replaced placeholder keeps its old label;
no 'none' rating in the Tenth Doctor file is left without a review note (none now means looked); the rules behave as written."""
import csv, importlib.util, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("sweep", os.path.join(ROOT, "docs", "research", "none_sweep_batch9_tenth_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "data", "doctor_10.json"), encoding="utf-8"))["beats"]}
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch9_tenth_decisions_v1.csv"), encoding="utf-8")))
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 500, len(dec))
CORR = list(csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")))
mine = [i for i, r in enumerate(CORR) if len(r) > 3 and r[3].startswith(P.TAG)]
last = max(mine)
later = {(r[0], r[1]) for i, r in enumerate(CORR) if i > last and len(r) > 1 and r[1] in ("v2.dateRating", "v2.placeRating", "year", "yearLabel")}
def live(r): return r["beat id"] in B and ("v2." + P.KEY[r["field"]]) not in {k[1] for k in later if k[0] == r["beat id"]}
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and B[r["beat id"]]["v2"].get(P.KEY[r["field"]]) != r["rating"]]
check("each decision's rating is in the data, unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in dec if live(r) and P.LOOKED not in str(B[r["beat id"]]["v2"].get(P.KEY[r["field"]] + "Review"))]
check("each decision carries a review note with the date looked at", not bad, bad[:5])
check("nothing from this batch is rated above low (one source family, placeholders replaced)", all(r["rating"] in ("none", "low") for r in dec))
ALLOWED = {"year", "yearLabel", "v2.yearBeforeCorrection", "v2.dateStatus", "v2.dateSource", "v2.yearFrom", "v2.yearTo", "v2.datePrecision", "v2.dateRating", "v2.dateRatingReview", "v2.placeRating", "v2.placeRatingReview", "location", "y", "v2.locationBeforeCorrection", "v2.locationStatus", "v2.locationSource"}
check("this batch's corrections touch only rating, review-note and the approved replacement fields", all(CORR[i][1] in ALLOWED for i in mine), sorted({CORR[i][1] for i in mine} - ALLOWED))
rep = [r for r in dec if r["replacement"] and r["field"] == "date"]
repp = [r for r in dec if r["replacement"] and r["field"] == "place"]
bad = [r["beat id"] for r in rep if live(r) and not (B[r["beat id"]]["v2"].get("yearBeforeCorrection") == r["stored value (unchanged unless replaced)"] and B[r["beat id"]]["year"] == json.loads(r["replacement"])["year"] and B[r["beat id"]]["v2"].get("dateRating") == "low")]
check("each replaced placeholder date holds the wiki year, rated low, with its old label kept", not bad and len(rep) >= 5, (bad[:5], len(rep)))
bad = [r["beat id"] for r in repp if live(r) and not (B[r["beat id"]]["v2"].get("locationBeforeCorrection") == r["stored value (unchanged unless replaced)"] and B[r["beat id"]]["location"] == json.loads(r["replacement"])["location"] and abs(B[r["beat id"]]["y"] - json.loads(r["replacement"])["y"]) < 1e-9 and B[r["beat id"]]["v2"].get("placeRating") == "low")]
check("each replaced placeholder place holds the wiki place and its band, rated low, with the old wording kept", not bad and len(repp) >= 20, (bad[:5], len(repp)))
check("a field whose stored value was left alone still has its stored value (no replacement, no rewrite)", all(r["replacement"] or B[r["beat id"]].get("yearLabel") is not None for r in dec if r["field"] == "date" and live(r)))
# ratchet: none ratings without a review note in this file may never reappear (none now means looked)
BASE = {"date": 0, "place": 0}   # the counts after batch 9 of the none sweep: 0, every none in the Tenth Doctor file has been looked at
now = {f: sum(1 for b in B.values() if P.need(b, f)) for f in ("date", "place")}
check("ratchet: no none rating without a review note in the Tenth Doctor file", all(now[f] <= BASE[f] for f in now), now)
# the rules
class Bt(dict): pass
def bt(label, loc="Unknown location (inferred)"): return {"id": "x", "yearLabel": label, "location": loc, "y": -3.79, "year": 2000.0, "v2": {"media": "Comic", "btId": "BT-0"}}
ev = lambda y="", rg="", ce="", s="Earth": [{"source": "Tardis Wiki (local dump)", "page": "P (comic story)", "setting note": s, "years stated": y, "year ranges stated": rg, "century ranges stated": ce, "places stated": "", "years approximate": ""}]
r = P.decide_date(bt("~3000 (inferred, not a story date)"), ev("2007"), 1, ""); check("rule: one wiki year replaces an inferred placeholder, rated low", r[0] == "low" and r[4] and r[4]["year"] == 2007.0)
r = P.decide_date(bt("~3000 (inferred, not a story date)"), ev("2006;2034"), 1, ""); check("rule: several years are never entered", r[0] == "none" and r[4] is None and "several" in r[2])
r = P.decide_date(bt("~3000 (inferred, not a story date)"), ev("2007"), 2, ""); check("rule: a story with several beats is not given one year", r[0] == "none" and r[4] is None)
r = P.decide_date(bt("~3000 (inferred, not a story date)"), ev("", "", "2001-2100", "Earth, 21st century"), 1, ""); check("rule: a century is left as a candidate, not entered", r[0] == "none" and r[4] is None)
r = P.decide_date(bt("1999 CE (Satellite Five)"), ev("2007"), 1, ""); check("rule: a specific stored label is never replaced; a disagreement is flagged none", r[0] == "none" and r[3] == "wiki disagrees" and r[4] is None)
r = P.decide_date(bt("~3000 (inferred, not a story date)"), ev(), 1, ""); check("rule: a page with no year is none (looked)", r[0] == "none" and r[3] == "")
r = P.decide_place(bt("x"), ev(s="Powell Estate, 2007"), ""); check("rule: one clear Earth place replaces a placeholder, rated low, band 1 (London)", r[0] == "low" and 1 < json.loads(r[4])["y"] < 2)
r = P.decide_place(bt("x"), ev(s="Phijax IV"), ""); check("rule: an unnamed or alien setting needs a human or alien call and stays a candidate", r[0] == "none" and r[3].startswith("candidate: place"))
r = P.decide_place(bt("x", "London - Royal Hope"), ev(s="Cardiff"), ""); check("rule: a stored non-placeholder place is never replaced", r[0] == "none" and not r[4].startswith('{"'))
r = P.decide_place(bt("x"), ev(s="The Doctor's TARDIS"), ""); check("rule: a TARDIS-only setting matches the stored vortex band (low)", r[0] == "low")
# follow-up (The Dude, 23 Dec 2026 20:28 and 20:29): a century is a valid range; a place is classed by the gazetteer, never assumed alien
import importlib.util
_sp = importlib.util.spec_from_file_location("b9f", os.path.join(ROOT, "docs", "research", "none_sweep_batch9_followup_v1.py")); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
FD = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch9_followup_decisions_v1.csv"), encoding="utf-8")))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
FD_ALL = FD; FD = [r for r in FD if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
check("follow-up: every entered date is a low range with its endpoints and the old label kept", all(B[r["beat id"]]["v2"]["dateRating"] == "low" and B[r["beat id"]]["v2"]["datePrecision"] == "range" and B[r["beat id"]]["v2"]["yearFrom"] < B[r["beat id"]]["v2"]["yearTo"] and abs(B[r["beat id"]]["year"] - (B[r["beat id"]]["v2"]["yearFrom"] + B[r["beat id"]]["v2"]["yearTo"]) / 2) < 0.01 and B[r["beat id"]]["v2"].get("yearBeforeCorrection") for r in FD if r["field"] == "date"), len(FD))
check("follow-up: every entered place is low, keeps the old wording, and sits in the band its class gives", all(B[r["beat id"]]["v2"]["placeRating"] == "low" and B[r["beat id"]]["v2"].get("locationBeforeCorrection") and int(r["entered as"].split(":")[0].split()[-1]) <= B[r["beat id"]]["y"] < int(r["entered as"].split(":")[0].split()[-1]) + 1 for r in FD if r["field"] == "place"))
check("follow-up: a century, a late decade and a decade are ranges (plain 21st = 2001 to 2026)", F.parse_period("Earth, 21st century")[:2] == (2001, 2026) and F.parse_period("London, late 2000s")[:2] == (2005, 2009) and F.parse_period("Peladon, 40th century")[:2] == (3901, 4000) and F.parse_period("London, 21st century Mars, 27th century") is None)
check("follow-up: an unrecognised world is not defaulted to alien (it stays a question), a gazetteer planet takes its class band", F.place_decision("Phijax IV") is None and F.place_decision("Peladon, 40th century")[0][1] == 11 and F.place_decision("Hotel Historia, October 2008; London, January 4039") is None)
print("\nRESULT: " + ("PASS" if not fails else "FAIL (%d)" % len(fails))); raise SystemExit(1 if fails else 0)
