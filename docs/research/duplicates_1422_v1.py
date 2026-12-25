"""Five entries retired (The Dude, 25 Dec 2026, 14:22): four second copies of Untitled stories, and Worlds Collide under the Fifteenth Doctor, who is not in it. Evidence: docs/research/guide_places_4_v1.py. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Duplicates (The Dude, 25 Dec 2026, 14:22)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"BT-006707": ("BT-006703", "the same strip as Wild Ride, in Doctor Who Magazine 598"), "BT-006402": ("BT-006189", "the same strip as Untitled 0016, in Titan's Twelfth Doctor issue 2"), "BT-003182": ("BT-003181", "the same strip as Untitled 0008, in The Doctor Who Fun Book"), "BT-004961": ("BT-004950", "the same short story as Untitled 0014, in Doctor Who Storybook 2007"), "BT-006549": ("BT-006548", "the Fifteenth Doctor is not in Worlds Collide; the Thirteenth Doctor's entry holds it")}
drops, ids, led = [], [], []
for t, (k, w) in DROP.items():
    b, h = B[t], B[k]; w += "; held by " + k
    drops.append([b["id"], b["title"], "%s (%s)" % (w, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
    if b["storyId"] != h["storyId"]:
        assert sum(x["storyId"] == b["storyId"] for x in B.values()) == 1, t
        ids.append(["25 Dec 2026", "merge", b["storyId"], h["storyId"], "%s is %s" % (b["title"], w), "The Dude"])
for p, rows, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/migration/identity_changes_v1.csv", ids, "\r\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(rows)
print(len(drops), len(ids))
