"""Chas's round 72 review of the Perfect Timing batch, applied 25 Dec 2026. Run once from the repo root, after perfect_timing_texts_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 21:07)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
rows, led = [], []
b = B["BT-002514"]; rows.append([b["id"], "flags", json.dumps(b["flags"] + ["place-assumed"]), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "flagged: Britain is inferred"])
why = "assumed: the same range as the story's main setting; the story gives no date and no sign that this scene is in another era"
for t in ("BT-007692", "BT-007693", "BT-007694", "BT-007695"):
    b = B[t]; v = {"year": 5000.0, "yearLabel": "4900 to 5100 (midpoint)", "v2.yearFrom": 4900, "v2.yearTo": 5100, "v2.datePrecision": "range", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s." % why}
    rows.extend([b["id"], k, json.dumps(x), TAG] for k, x in v.items()); led.append([b["title"], b["id"], "date", b["yearLabel"], "4900 to 5100 (midpoint)", TAG, "applied: " + why])
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
