"""The Dude, 24 Dec 2026, "Yes please": retire The Sirens of Time Redux (a 2024 re-edit of The Sirens of Time) and put Doctor Who and the Ark (Big Finish Lost Stories drama) on a space station in Earth orbit. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Redux and Ark (The Dude, 24 Dec 2026, 19:22)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
r, a, tv = B["BT-002844"], B["BT-001845"], B["BT-001875"]
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([r["id"], r["title"], "A 2024 re-edit of The Sirens of Time, not a separate story (%s)" % TAG])
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow(["24 Dec 2026", "merge", r["storyId"], "DW-01930", "BT-002844 The Sirens of Time Redux is a re-edit of The Sirens of Time", "The Dude"])
v = {"location": tv["location"], "y": tv["y"], "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: a space station in Earth orbit. Big Finish adaptation of the first draft of The Ark in Space; Tardis Wiki and TARDIS.wiki.",
     "v2.locationBeforeCorrection": a["location"], "flags": [x for x in a["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([a["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[r["title"], r["id"], "story", "separate story", "retired", TAG, "applied: duplicate of DW-01930"], [a["title"], a["id"], "place", a["location"], v["location"], TAG, "applied: owner ruling (rating medium); both wikis"]])
