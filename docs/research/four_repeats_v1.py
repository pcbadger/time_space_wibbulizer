"""The Dude, 25 Dec 2026, 07:58 "Sure": retire four extra copies of three Doctor stories. Also, by the reviewer's point on PR 179, three entries that say "Time War, place not named" are rated unknown. Run once from the repo root, after stand_in_places_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Four repeats (The Dude, 25 Dec 2026, 07:58)"; TW = "Stand-in places (The Dude, 25 Dec 2026, 07:46): review"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"002287": ("002289", "The same audio as Time's Assassin, held by BT-002289"), "002288": ("002289", "The same audio as Time's Assassin, held by BT-002289"), "005409": ("005408", "The same comic as Tesseract, held by BT-005408"), "005197": ("005157", "The same short story as The Last Will, held by BT-005157")}
V = {"002289": {"era": B["002287"]["era"]}, "005408": {"era": B["005409"]["era"]}, "005157": {k: B["005197"][k] for k in ("friends", "companions") if B["005197"].get(k) and not B["005157"].get(k)}}
rows = [[B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in V.items() for k, x in v.items()]
for t in ("000590", "000592", "004653"):
    rows += [[B[t]["id"], k, json.dumps(x), TW] for k, x in (("v2.placeRating", "none"), ("v2.placeRatingReview", "25 Dec 2026: the Last Great Time War is the setting, but no source names a place in it."))]
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, (_, w) in DROP.items())
live = {b["storyId"] for t, b in B.items() if t not in DROP}
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["25 Dec 2026", "merge", B[t]["storyId"], B[h]["storyId"], w, "The Dude"] for t, (h, w) in DROP.items() if B[t]["storyId"] not in live)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, (_, w) in DROP.items())
print(len(DROP), "retired;", [r[:3] for r in rows[:4]])
