"""The Dude, 24 Dec 2026, 21:31 "Yes please": Dark Eyes 2, 3 and 4 were stored twice, like Dark Eyes 1. The prefixed titles stay, in story order (Tardis Wiki prev/next), where the other copy sat. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Dark Eyes 2 to 4 (The Dude, 24 Dec 2026, 21:31)"
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
SAME = {"row316": "BF-DE2-1", "SPL-row316-20": "BF-DE2-2", "SPL-row316-21": "BF-DE2-3", "SPL-row316-22": "BF-DE2-4", "row320": "BF-DE3-1", "SPL-row320-20": "BF-DE3-2", "SPL-row320-21": "BF-DE3-3", "SPL-row320-22": "BF-DE3-4", "row324": "BF-DE4-1", "row325": "BF-DE4-2", "row326": "BF-DE4-3", "row327": "BF-DE4-4a"}
ORDER = [("BF-DE2-4", "row1589"), ("BF-DE2-3", "BF-DE2-4"), ("BF-DE2-2", "BF-DE2-3"), ("BF-DE2-1", "BF-DE2-2"), ("BF-DE4-4b", "row329"), ("BF-DE4-4a", "BF-DE4-4b"), ("BF-DE4-3", "BF-DE4-4a"), ("BF-DE4-2", "BF-DE4-3"), ("BF-DE4-1", "BF-DE4-2"), ("BF-DE3-4", "BF-DE4-1"), ("BF-DE3-3", "BF-DE3-4"), ("BF-DE3-2", "BF-DE3-3"), ("BF-DE3-1", "BF-DE3-2")]
assert all(B[k]["title"].split(": ", 1)[1] == B[o]["title"] for o, k in SAME.items())
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([o, B[o]["title"], "The same audio as %s (%s)" % (B[k]["title"], TAG)] for o, k in SAME.items())
with open(D + "beat_moves_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([a, b, "before", "The Dude, 24 Dec 2026, 21:31: Dark Eyes in story order, where the duplicate copy sat"] for a, b in ORDER)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow(["BF-DE2-4", "monsters", json.dumps("Daleks"), TAG + ": carried over from the retired copy"])
others = {b["storyId"] for i, b in B.items() if i not in SAME}
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["24 Dec 2026", "merge", B[o]["storyId"], B[k]["storyId"], "%s stored twice; %s kept" % (B[k]["title"], B[k]["v2"]["btId"]), "The Dude"] for o, k in SAME.items() if B[o]["storyId"] not in others)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([B[o]["title"], o, "story", "separate entry", "retired", TAG, "applied: the same audio as " + B[k]["v2"]["btId"]] for o, k in SAME.items())
print(len(SAME), "retired")
