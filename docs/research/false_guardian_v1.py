"""The Dude, 25 Dec 2026, 08:02 "Aye": one entry for The False Guardian. BT-002285 stays (41st century); BT-002286 is retired. Run once from the repo root, after four_repeats_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "The False Guardian (The Dude, 25 Dec 2026, 08:02)"; w = "The same audio as The False Guardian, held by BT-002285"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}; k, d = B["BT-002285"], B["BT-002286"]
new = [[k["id"], c, json.dumps(d[c], ensure_ascii=False), TAG] for c in ("friends", "companions", "monsters", "foes") if d.get(c) and not k.get(c)]; print("carried over:", new)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(new)
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([d["id"], d["title"], "%s (%s)" % (w, TAG)])
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow([d["title"], d["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
