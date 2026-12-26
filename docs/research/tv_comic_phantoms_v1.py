"""Sixteen TV Comic entries retired: seven copies of entries we hold, nine that match no strip (The Dude, 26 Dec 2026, 08:00). IDs stay reserved. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "TV Comic entries (The Dude, 26 Dec 2026, 08:00)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; I = {b["id"]: b["v2"]["btId"] for b in A}
COPY = {"BT-000968": "BT-000967", "BT-001132": I["COM-CM01-0014-01"], "BT-001279": "BT-001278", "BT-001285": "BT-001284", "BT-001317": "BT-001338", "BT-000680": "BT-000685", "BT-000690": "BT-000691"}
NONE = ["BT-001050", "BT-001133", "BT-001320", "BT-001323", "BT-001381", "BT-001392", "BT-001393", "BT-001394", "BT-001395"]
drops, led = [], []
for t in list(COPY) + NONE:
    b = B[t]; k = COPY.get(t); assert k is None or k in B
    w = "a copy under another title; held by %s" % k if k else "no such strip: the DWM 63 checklist and the Tardis Wiki account for every issue, and neither lists it"
    drops.append([b["id"], b["title"], "%s (%s)" % (w, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
print(len(drops), [(B[t]["title"], B[k]["title"]) for t, k in COPY.items()])
