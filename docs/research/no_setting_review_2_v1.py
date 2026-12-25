"""Second review of PR 180 (Chas, 25 Dec 2026, 09:02). Radio Times is outside the TARDIS, with no place given; the Redacted transmission has no place given; the court in Doctor Who and the Adaptation of Death is not placed anywhere. All three go to unknown. No-setting entries stop being marked as stand-ins. Run once from the repo root, after no_setting_review_v1.py."""
import csv, glob, json, subprocess
D = "docs/eyespider_combined_list/"; TAG = "Stand-in places (The Dude, 25 Dec 2026, 07:46): second review"; MAIN = "b311eed"
def load(t): return {b["v2"]["btId"]: b for b in json.loads(t)["beats"]}
B, O = {}, {}
for f in glob.glob("data/*.json"):
    if "manifest" in f: continue
    B.update(load(open(f, encoding="utf-8").read())); O.update(load(subprocess.run(["git", "show", MAIN + ":" + f], capture_output=True, text=True, check=True).stdout))
U = {"BT-003622": (None, "the wiki puts it outside the TARDIS and says nothing about where that is"), "BT-006678": (None, "a transmission; where the Doctor sends it from is not given"), "BT-004261": ("A Kubthukian court, place not named", "the trial is the story's frame, but no source says where the court sits"), "BT-005783": (None, "the evidence is for the stage experience, not for this entry")}
rows, led = [], []
for t, (p, why) in U.items():
    o = O[t]; b = B[t]
    v = {"location": p or o["location"], "y": o["y"], "locationConfidence": o["locationConfidence"], "v2.placeRating": "none", "v2.locationStatus": "inferred", "v2.unknownLocationProxy": o["v2"].get("unknownLocationProxy", False), "v2.locationSource": TAG + ": " + why, "v2.placeRatingReview": "25 Dec 2026: %s; unknown." % why, "flags": [x for x in b["flags"] if x not in ("no-setting", "place-assumed")]}
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; led.append([b["title"], b["id"], "place", b["location"], v["location"], TAG, "applied: unknown; " + why])
rows += [[b["id"], "v2.unknownLocationProxy", "false", TAG] for t, b in B.items() if "no-setting" in (b.get("flags") or []) and t not in U and b["v2"].get("unknownLocationProxy")]
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8")))
for r in R:
    if r[0] in U: r[2:] = ["still unknown", "", "none", U[r[0]][1]]
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(collections.Counter(r[2] for r in R[1:]), len(rows))
