"""The Dude, 24 Dec 2026, 21:35: Rivers of Light (The Diary of River Song) is a Third Doctor UNIT-era story with Liz Shaw, so it is 1970. He raised it himself, so it is no longer parked. Run once from the repo root."""
import csv, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Rivers of Light (The Dude, 24 Dec 2026, 21:35)"
b = next(x for x in json.load(open("data/doctor_03.json", encoding="utf-8"))["beats"] if x["v2"]["btId"] == "BT-001840")
v = {"v2.parked": None, "v2.parkedReason": None, "year": 1970.0, "yearLabel": "1970 CE (UNIT era with Liz Shaw)", "dateConfidence": "medium", "v2.datePrecision": "year", "v2.dateRating": "medium", "v2.dateStatus": "ruling", "v2.dateSource": TAG,
     "v2.dateRatingReview": "24 Dec 2026: owner: Third Doctor, UNIT era with Liz Shaw, so 1970. The Tardis Wiki gives the 1970s.", "v2.yearBeforeCorrection": b["yearLabel"]}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow([b["title"], b["id"], "date", b["yearLabel"], v["yearLabel"], TAG, "applied: owner ruling (rating medium); unparked"])
