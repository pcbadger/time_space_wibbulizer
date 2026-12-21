#!/usr/bin/env python3
"""Writes docs/migration/novelisation_survivors_v1.csv: for every removed novelisation (PR 132), the retired beat/story IDs and the surviving TV (or other) beat and story that carry the work.
Survivors are chosen by exact title and Doctor file in the built data, with media TV preferred, and stated explicitly below (reviewer, PR 132: retired IDs need a historical link).
Run from the repo root after a build."""
import csv, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# retired legacy beat id -> (survivor title, survivor file or None for any, relation)
MAP = {
 "V2-FIRSTD-0188": ("The Daleks", "doctor_01.json", "novelisation of the TV story"), "V2-FOURTH-0578": ("Shada", "doctor_04.json", "novelisation of the TV story"),
 "V2-FIFTEE-0071": ("Empire of Death", "doctor_15.json", "novelisation of the TV story"), "V2-FIRSTD-0461": ("An Unearthly Child", "doctor_01.json", "novelisation of the TV story"),
 "V2-FOURTH-0765": ("Warriors' Gate", "doctor_04.json", "novelisation of the TV story"), "V2-FIRSTD-0301": ("The Web Planet", "doctor_01.json", "novelisation, retitled"),
 "V2-FIRSTD-0335": ("The Crusade", "doctor_01.json", "novelisation, retitled"), "V2-SECOND-0145": ("The Moonbase", "doctor_02.json", "novelisation, retitled"),
 "V2-THIRDD-0125": ("Invasion of the Dinosaurs", "doctor_03.json", "novelisation, retitled"), "V2-THIRDD-0127": ("Frontier in Space", "doctor_03.json", "novelisation, retitled"),
 "V2-THIRDD-0395": ("Spearhead from Space", "doctor_03.json", "novelisation, retitled"), "V2-SECOND-0143": ("Spearhead from Space", "doctor_03.json", "wrongly filed copy of the novelisation of this Third Doctor story"),
 "V2-THIRDD-0396": ("Doctor Who and the Silurians", "doctor_03.json", "novelisation, retitled"), "V2-THIRDD-0418": ("Colony in Space", "doctor_03.json", "novelisation, retitled"),
 "V2-FOURTH-0036": ("Robot", "doctor_04.json", "novelisation, retitled"), "V2-FOURTH-0103": ("Terror of the Zygons", "doctor_04.json", "novelisation, retitled"),
 "NOV-8-TTW": ("Doctor Who and the Time War", "doctor_09.json", "Eighth Doctor copy removed; War Doctor and Ninth Doctor beats stay"),
 "GL01-0072": ("Doctor Who and the Rebel's Gamble", None, "misspelling of the surviving title"),
}
bt = {r["legacy beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
live = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    for b in json.load(open(f, encoding="utf-8"))["beats"]: live.setdefault((b["title"], os.path.basename(f)), []).append(b["id"]); live.setdefault((b["title"], None), []).append(b["id"])
out = []
for old, (title, f, rel) in MAP.items():
    c = live.get((title, f), [])
    c = [i for i in c if i in bt and bt[i]["status"] == "active"]
    assert c, "no surviving beat for %s (%s)" % (old, title)
    sv = sorted(c)[0]
    out.append([old, bt[old]["beat id"], bt[old]["story id"], sv, bt[sv]["beat id"], bt[sv]["story id"], title, rel])
with open(os.path.join(ROOT, "docs", "migration", "novelisation_survivors_v1.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["retired legacy beat id", "retired beat id", "retired story id", "surviving legacy beat id", "surviving beat id", "surviving story id", "surviving title", "relation"]); w.writerows(out)
print(len(out), "rows")
