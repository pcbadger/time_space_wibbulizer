"""Three doubles with mistyped titles retired, and two titles corrected (The Dude, 25 Dec 2026, 21:16 and 21:19). IDs stay reserved. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Mistyped titles (The Dude, 25 Dec 2026, 21:19)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
X = [("BT-005402", "BT-005374", "Freedom or Death (Big Finish, 10DC 2.3), title mistyped"), ("BT-003226", "BT-003209", "To Cut a Blade of Grass (Short Trips volume 4), title mistyped"), ("BT-002229", "BT-002485", "War of the Words (DWM 51), title mistyped")]
T = [("BT-005714", "Take a Bow (Tie)"), ("BT-005374", "Freedom or Death")]
drops, led, rows = [], [], []
for t, k, why in X:
    assert k in B; b = B[t]; w = "%s; held by %s" % (why, k)
    drops.append([b["id"], b["title"], "%s (%s)" % (w, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
for t, new in T:
    b = B[t]; rows.append([b["id"], "title", json.dumps(new), TAG]); led.append([b["title"], b["id"], "title", b["title"], new, TAG, "applied: the wiki page's title (Tardis Wiki, local dump)"])
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), (D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
