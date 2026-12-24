"""The Dude, 24 Dec 2026, 22:39 "Yes please": retire the twelve entries that the check of written-in places found should not be there. Run once from the repo root, after written_places_v1.py."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Written places, retired (The Dude, 24 Dec 2026, 22:39)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"004043": (None, "A Bernice Summerfield audio, no Doctor in it"), "004040": (None, "A Bernice Summerfield novel, no Doctor in it"), "003765": (None, "A Bernice Summerfield short story (Life During Wartime), no Doctor in it"), "003764": (None, "A Bernice Summerfield short story (Life During Wartime), no Doctor in it"),
        "001817": ("001816", "Terrallia is not in the play"), "001821": ("001820", "Terrallia is not in the play"), "000280": ("000279", "No Eighth Doctor scene on Gallifrey in the story"), "004135": ("004134", "The novel has no such scene; one entry holds the book"),
        "002982": ("002981", "An audio reading of the short story"), "001871": ("001870", "No such comic; the title is the 1976 Annual story"), "003438": ("007427", "The gamebook is set on Mandara, held by BT-007427"), "003150": ("003149", "He is held at the 2056 facility, held by BT-003149")}
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, (_, w) in DROP.items())
live = {b["storyId"] for t, b in B.items() if t not in DROP}
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["24 Dec 2026", "merge", B[t]["storyId"], B[k]["storyId"], w, "The Dude"] for t, (k, w) in DROP.items() if k and B[t]["storyId"] not in live)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, (_, w) in DROP.items())
p = "docs/research/written_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); ids = {"BT-" + t for t in DROP}
for r in R:
    if r[0] in ids: r[2] = "retired"; r[6] = r[6].replace("retire? ", "")
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
print(len(DROP), "retired")
