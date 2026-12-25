"""Eight doubles retired (The Dude, 25 Dec 2026, 18:30): entries whose story another entry already holds. IDs stay reserved. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Eight doubles (The Dude, 25 Dec 2026, 18:30)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
X = [("BT-006762", "BT-006741", "the same Free Comic Book Day 2024 strip with Dick Turpin"), ("BT-006812", "BT-006809", "the same comic, title mistyped"), ("BT-006571", "BT-006574", "the collected edition of Holiday Special"),
 ("BT-005622", "BT-005646", "two chapters of Snowfall"), ("BT-004280", "BT-004277 and BT-004279", "Round Trip, parts one and two, taken to be After Midnight and Before Midnight in the same book"),
 ("BT-004570", "BT-004629", "part one of Cybergene"), ("BT-004571", "BT-004629", "part two of Cybergene"), ("BT-004608", "BT-004630", "part one of Fear of the Light")]
drops, led = [], []
for t, k, why in X:
    assert all(i in B for i in k.split(" and ")); b = B[t]; w = "%s; held by %s" % (why, k)
    drops.append([b["id"], b["title"], "%s (%s)" % (w, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
print(len(drops))
