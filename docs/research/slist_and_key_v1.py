"""The Dude, 25 Dec 2026, 07:39 "Yes please": one entry for the Slist Show story, and The Key to the Key to Time belongs to Doctor of War. Doctor of War already held it (BT-007287), so the War Doctor copy is retired and its place goes to BT-007287. Run once from the repo root, after unknown_places_214_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Slist Show and Doctor of War (The Dude, 25 Dec 2026, 07:39)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"004835": ("003256", "The same story as Christmas Special, held by BT-003256"), "004575": ("007287", "The same story as The Key to Key to Time, held by BT-007287 under Doctor of War")}
k = B["007287"]; why = "TARDIS Guide lists Skaro"
V = {"007287": {"location": "Skaro", "y": B["004575"]["y"], "v2.locationBeforeCorrection": k["location"], "v2.locationStatus": "researched", "v2.locationSource": TAG + ": " + why, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": "25 Dec 2026: %s." % why, "flags": [x for x in k["flags"] if x not in ("place-assumed", "location-unknown", "placeholder-location")]},
     "003256": {"era": "Short story • BBC Worldwide website"}}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], a, json.dumps(x, ensure_ascii=False), TAG] for t, v in V.items() for a, x in v.items())
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, (_, w) in DROP.items())
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["25 Dec 2026", "merge", B[t]["storyId"], B[h]["storyId"], w, "The Dude"] for t, (h, w) in DROP.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, (_, w) in DROP.items()] + [[k["title"], k["id"], "place", k["location"], "Skaro", TAG, "applied: rating medium; " + why]])
