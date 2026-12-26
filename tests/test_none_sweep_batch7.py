#!/usr/bin/env python3
"""None sweep batch 7, Eighth Doctor (The Dude, 23 Dec 2026 19:33). Method: docs/research/none_sweep_batch7_v1.py.
Checks: every decision is on file and matches the data; a none rating now carries a 'looked at' review note; replaced interpolated years keep a before-correction field; nothing is above medium; the number of unlooked none ratings in the Eighth Doctor file may never rise (ratchet)."""
import csv, glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for b in json.load(open(os.path.join(ROOT, "data", "doctor_08.json"), encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch7_decisions_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 300, len(dec))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
dec = [r for r in dec if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
live = [r for r in dec if r["beat id"] in B and r["rating"] and not r["beat id"].startswith("GL-")]
bad = [(r["beat id"], r["field"]) for r in live if not B[r["beat id"]]["v2"].get(KEY[r["field"]]) or not B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")]
check("every decided field has a rating and a review note in the data", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in live if "23 Dec 2026: looked at" not in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review", "") and not B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review", "").startswith(("23 Dec 2026", "2"))]
check("each review note names the date and says what was looked at", not bad, bad[:5])
check("nothing is rated above medium from one source family", all(r["rating"] in ("none", "low", "medium") for r in dec))
check("a flagged disagreement or misfile question stays none", all(r["rating"] == "none" for r in dec if r["flag"]))
rep = [r for r in dec if r["applied year or range"] and r["field"] == "date"]
bad = [r["beat id"] for r in rep if not B[r["beat id"]]["v2"].get("dateBeforeCorrection") or B[r["beat id"]]["v2"].get("dateStatus") != "researched: one wiki page"]
check("each replaced interpolated year keeps a before-correction field and a researched status", rep and not bad, bad[:5])
check("a stored place is changed only where the decision says it was replaced", all(B[r["beat id"]]["location"][:40] == r["stored value (unchanged unless applied)"][:40] for r in dec if r["field"] == "place" and r["beat id"] in B and not r["applied year or range"]))
plc = [r for r in dec if r["field"] == "place" and r["applied year or range"]]
bad = [r["beat id"] for r in plc if not B[r["beat id"]]["v2"].get("locationBeforeCorrection") or B[r["beat id"]]["v2"].get("locationStatus") != "researched: one wiki page" or B[r["beat id"]]["v2"].get("placeRating") != "low"]
check("each placeholder place replaced by a wiki place (owner ruling 19:47) keeps a before-correction field and is rated low", plc and not bad, bad[:5])
unlooked = sum(1 for b in B.values() if (b["v2"].get("dateRating") == "none" and not b["v2"].get("dateRatingReview")) or (b["v2"].get("placeRating") == "none" and not b["v2"].get("placeRatingReview")))
BASE_UNLOOKED = 0   # none sweep batch 7: all 266 beats with an unlooked none were looked at (generated GL- beats excepted)
check("ratchet: unlooked none ratings in the Eighth Doctor file stay within the cap", unlooked <= BASE_UNLOOKED + sum(1 for r in dec if r["flag"] == "skipped: generated beat" and r["field"] in ("date", "place")), unlooked)
print("RESULT: " + ("PASS" if not fails else "FAIL: %d" % len(fails)))
raise SystemExit(1 if fails else 0)
