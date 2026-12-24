"""The Dude, 24 Dec 2026, 19:48 "Yes please": retire the duplicate Robot v Robot and the Stella Stora entry under Beautiful Chaos, and confirm the Liverpool docks. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Robot, Chaos and docks (The Dude, 24 Dec 2026, 19:48)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
rob, keep, stora, novel, dock = (B[k] for k in ("BT-006145", "BT-006142", "BT-005217", "BT-005216", "BT-004700"))
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([
    [rob["id"], rob["title"], "The same DWA 349 strip as Robot vs Robot (%s)" % TAG], [stora["id"], stora["title"], "Stella Stora is not a Beautiful Chaos setting (%s)" % TAG]])
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow(["24 Dec 2026", "merge", rob["storyId"], keep["storyId"], "BT-006145 Robot v Robot is the same DWA 349 strip as Robot vs Robot", "The Dude"])
vals = {dock["id"]: {"v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: correct.", "flags": [x for x in dock["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]},
        novel["id"]: {"event": novel["event"].replace(" Part 1", "")}}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, k, json.dumps(x, ensure_ascii=False), TAG] for i, v in vals.items() for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[rob["title"], rob["id"], "story", "separate story", "retired", TAG, "applied: duplicate of " + keep["storyId"]],
    [stora["title"], stora["id"], "place", stora["location"], "retired", TAG, "applied: wiki setting is London and Essex, May 2009"], [dock["title"], dock["id"], "place", dock["location"], dock["location"], TAG, "applied: owner confirmed (rating medium)"]])
