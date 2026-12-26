"""Chas's round 80 review: scene evidence for the Eleventh Doctor on Golgauth (BT-005719). Applied 26 Dec 2026. Run once from the repo root, after two_pass_places_v1.py."""
import csv, json
TAG = "Guide places (The Dude, 25 Dec 2026, 21:57)"
b = next(b for b in json.load(open("data/doctor_11.json", encoding="utf-8"))["beats"] if b["v2"]["btId"] == "BT-005719")
why = "Tardis Wiki page 'Volatix Cabal' (section Final Fate): in Fast Asleep (issue 2.13) the Squire forces the Eleventh Doctor to take her to Golgauth after the Time War, and the confrontation in Gently Pulls the Strings (issue 2.14) happens there; he is absent from The Organ Grinder and Kill God, which have the War Doctor"
v = {"v2.locationSource": why, "v2.placeRatingReview": b["v2"]["placeRatingReview"] + " 26 Dec 2026: %s." % why}
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow([b["title"], b["id"], "place evidence", "Golgauth", "Golgauth", TAG, "applied: " + why])
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8")))
for r in Q:
    if r[0] == "BT-005719": r[5] = why
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
