"""Nineteen Third and Fourth Doctor strip entries retired: seven copies of entries we hold, twelve that match no strip (The Dude, 26 Dec 2026, 08:59). IDs stay reserved. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "TV Comic entries (The Dude, 26 Dec 2026, 08:59)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
COPY = {"BT-001398": "BT-001668", "BT-001447": "BT-001448", "BT-001452": "BT-001451", "BT-001986": "BT-001985", "BT-001683": "BT-001450", "BT-001676": "BT-001709", "BT-001805": "BT-001973"}
LIKELY = {"BT-001683", "BT-001676", "BT-001805"}
NONE = ["BT-001508", "BT-001523", "BT-001672", "BT-001689", "BT-001690", "BT-001708", "BT-001711", "BT-001713", "BT-001806", "BT-001815", "BT-001966", "BT-002113"]
drops, led = [], []
for t in list(COPY) + NONE:
    b = B[t]; k = COPY.get(t); assert k is None or k in B
    w = ("%s; held by %s" % ("no strip has this title; most likely a garbled copy" if t in LIKELY else "a copy", k)) if k else "no such strip found: neither the DWM 64 to 66 checklists nor the Tardis Wiki lists it"
    drops.append([b["id"], b["title"], "%s (%s)" % (w, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
# The Kingdom Builders followed the dropped copy of Trial of Fire; it now follows the one we keep
p = D + "beat_moves_v1.csv"; s = open(p, encoding="utf-8").read(); old = "%s,%s," % (B["BT-001335"]["id"], B["BT-001452"]["id"]); assert s.count(old) == 1
open(p, "w", encoding="utf-8", newline="").write(s.replace(old, "%s,%s," % (B["BT-001335"]["id"], B["BT-001451"]["id"])))
print(len(drops), [(B[t]["title"], B[k]["title"]) for t, k in COPY.items()])
# The entries kept take the issue numbers, and Trial of Fire the better place evidence of its dropped copy
W = "Tardis Wiki, the story's own page, and the DWM 64 checklist: Wiltshire"
V = {"BT-001450": {"era": "Comic • TV Comic #977–984"}, "BT-007340": {"era": "Comic • TV Comic #985–991"}, "BT-007341": {"era": "Comic • TV Comic #985–991"},
     "BT-001451": {"era": "Comic • TV Comic #985–991", "locationConfidence": "medium", "v2.placeRating": "medium", "v2.locationSource": W, "v2.locationStatus": "sourced", "v2.placeRatingReview": (B["BT-001451"]["v2"].get("placeRatingReview") or "") + " 26 Dec 2026: %s." % W}}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], k, json.dumps(x, ensure_ascii=False), "Guide places (The Dude, 26 Dec 2026, 08:59)"] for t, v in V.items() for k, x in v.items())
