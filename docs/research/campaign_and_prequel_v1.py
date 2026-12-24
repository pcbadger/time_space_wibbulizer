"""The Dude, 24 Dec 2026, 19:59 "Do those": date Campaign to 218 BC (Hannibal crossing the Alps) and fold the two Asylum of the Daleks prequel entries into one. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Campaign and prequel (The Dude, 24 Dec 2026, 19:59)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c, keep, gone = (B[k] for k in ("BT-000594", "BT-005954", "BT-005923"))
why = "Hannibal crosses the Alps"
vals = {c["id"]: {"year": -218.0, "yearLabel": "218 BCE (%s)" % why, "dateConfidence": "medium", "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "year", "v2.dateRating": "medium", "v2.dateStatus": "ruling", "v2.dateSource": TAG,
                  "v2.dateRatingReview": "24 Dec 2026: owner: it is about Hannibal in the Alps; he crossed them in 218 BC.", "v2.yearBeforeCorrection": c["yearLabel"], "flags": [x for x in c["flags"] if x not in ("date-assumed", "year-placeholder", "year-inferred", "year-interpolated")]},
        keep["id"]: {"event": gone["event"]}}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, k, json.dumps(x, ensure_ascii=False), TAG] for i, v in vals.items() for k, x in v.items())
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([gone["id"], gone["title"], "The same mini-episode as Prequel to Asylum of the Daleks (%s)" % TAG])
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow(["24 Dec 2026", "merge", gone["storyId"], keep["storyId"], "BT-005923 Asylum of the Daleks Prequel is the same mini-episode as Prequel to Asylum of the Daleks", "The Dude"])
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[c["title"], c["id"], "date", c["yearLabel"], vals[c["id"]]["yearLabel"], TAG, "applied: owner ruling (rating medium)"], [gone["title"], gone["id"], "story", "separate story", "retired", TAG, "applied: duplicate of " + keep["storyId"]]])
