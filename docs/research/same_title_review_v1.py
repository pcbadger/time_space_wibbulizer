"""Chas's round 78 review of the same-title batch, applied 25 Dec 2026. Run once from the repo root, after crossroads_and_doctor_doctor_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 21:49)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
F = {"BT-005061": (2007, "2007 CE (assumed: the year of the Earth scenes)", None, None, "approximate", "low", "assumed: the wiki dates only the Earth scenes, 2007; nothing found dates the scenes on Isqar"),
     "BT-002403": (2595.5, "June 2595 CE (assumed: the date the novel opens)", None, None, "approximate", "low", "assumed: the novel opens on 21 June 2595; the scene with this Doctor has not been found"),
     "BT-006044": (5650.5, "5601 to 5700 (midpoint)", 5601, 5700, "range", "medium", "Tardis Wiki, the story's own page: 57th century")}
rows, led = [], []
for t, (y, lab, lo, hi, prec, rate, why) in F.items():
    b = B[t]; a = why.startswith("assumed")
    v = {"year": y, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": rate, "dateConfidence": rate, "v2.dateStatus": "interpolated" if a else "sourced", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s." % why, "flags": [x for x in b["flags"] if x not in ("date-assumed", "year-placeholder")] + (["date-assumed"] if a else [])}
    rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + why])
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
