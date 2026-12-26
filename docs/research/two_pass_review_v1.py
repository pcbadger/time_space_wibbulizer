"""Chas's round 80 review: Golgauth for the Eleventh Doctor (BT-005719) is an assumption, not a sourced scene. Applied 26 Dec 2026. Run once from the repo root, after two_pass_places_v1.py."""
import csv, glob, json
TAG = "Guide places (The Dude, 25 Dec 2026, 21:57)"
b = next(b for b in json.load(open("data/doctor_11.json", encoding="utf-8"))["beats"] if b["v2"]["btId"] == "BT-005719")
why = "assumed: Golgauth is where Fast Asleep is set and he is listed as a visitor there, but no issue or panel showing him there has been checked"
v = {"locationConfidence": "low", "v2.placeRating": "low", "v2.locationSource": why, "v2.placeRatingReview": b["v2"]["placeRatingReview"] + " 26 Dec 2026: %s." % why, "flags": [x for x in b["flags"] if x != "place-assumed"] + ["place-assumed"]}
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow([b["title"], b["id"], "place rating", "medium", "low", TAG, "applied: " + why])
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8")))
for r in Q:
    if r[0] == "BT-005719": r[4:6] = ["low", why]
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
