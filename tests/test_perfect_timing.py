#!/usr/bin/env python3
"""Perfect Timing stories, and two entries retired (The Dude, 25 Dec 2026, 11:58). Method: docs/research/perfect_timing_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("A Genius of War and 50 Years are retired, IDs reserved", all(t not in B and ID[t]["status"].startswith("retired") for t in ("BT-004018", "BT-001619")))
check("A Genius For War keeps both its scenes, under the War Doctor", [(B[t]["title"], B[t]["doctor"]) for t in ("BT-004610", "BT-007491")] == [("A Genius For War", "War Doctor")] * 2)
WANT = {"BT-002514": "A council estate, Britain", "BT-002837": "The Doctor's TARDIS", "BT-003132": "Melkos 3", "BT-003245": "Santaland amusement centre, Earth", "BT-003860": "Temple of In'sav'aar", "BT-004063": "Dellah"}
bad = [t for t, p in WANT.items() if B[t]["location"] != p or B[t]["v2"]["placeRating"] != "low" or B[t]["v2"].get("unknownLocationProxy") or "Fanlore" not in B[t]["v2"]["placeRatingReview"]]
check("six stories are placed, low, with the source named", not bad, bad)
check("their dates are low, and marked assumed unless the source gives an era", all(B[t]["v2"]["dateRating"] == "low" and ("date-assumed" in B[t]["flags"]) == (t != "BT-002514") for t in WANT))
check("three stay unknown, with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and "Fanlore" in B[t]["v2"]["placeRatingReview"] for t in ("BT-003246", "BT-004008", "BT-001349")))
sys.exit(1 if fails else 0)
