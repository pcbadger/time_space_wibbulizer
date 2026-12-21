#!/usr/bin/env python3
"""Writes docs/migration/novelisation_survivors_v1.csv: for every removed novelisation (PR 132), the retired beat/story IDs and the surviving TV (or other) beat and story that carry the work.
Survivors are pinned by legacy beat ID below (checked against the registry and the built data: active, same title, same file) (reviewer, PR 132: retired IDs need a historical link).
Run from the repo root after a build."""
import csv, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# retired legacy beat id -> (survivor title, survivor file or None, PINNED surviving legacy beat id, relation). The ID is explicit; the title and file are only cross-checked against it.
MAP = {
 "V2-FIRSTD-0188": ("The Daleks", "doctor_01.json", "2", "novelisation of the TV story"), "V2-FOURTH-0578": ("Shada", "doctor_04.json", "110.5a", "novelisation of the TV story"),
 "V2-FIFTEE-0071": ("Empire of Death", "doctor_15.json", "310b1", "novelisation of the TV story"), "V2-FIRSTD-0461": ("An Unearthly Child", "doctor_01.json", "1a", "novelisation of the TV story"),
 "V2-FOURTH-0765": ("Warriors' Gate", "doctor_04.json", "115", "novelisation of the TV story"), "V2-FIRSTD-0301": ("The Web Planet", "doctor_01.json", "13", "novelisation, retitled"),
 "V2-FIRSTD-0335": ("The Crusade", "doctor_01.json", "14a", "novelisation, retitled"), "V2-SECOND-0145": ("The Moonbase", "doctor_02.json", "32", "novelisation, retitled"),
 "V2-THIRDD-0125": ("Invasion of the Dinosaurs", "doctor_03.json", "73", "novelisation, retitled"), "V2-THIRDD-0127": ("Frontier in Space", "doctor_03.json", "69", "novelisation, retitled"),
 "V2-THIRDD-0395": ("Spearhead from Space", "doctor_03.json", "53", "novelisation, retitled"), "V2-SECOND-0143": ("Spearhead from Space", "doctor_03.json", "53", "wrongly filed copy of the novelisation of this Third Doctor story"),
 "V2-THIRDD-0396": ("Doctor Who and the Silurians", "doctor_03.json", "54", "novelisation, retitled"), "V2-THIRDD-0418": ("Colony in Space", "doctor_03.json", "60", "novelisation, retitled"),
 "V2-FOURTH-0036": ("Robot", "doctor_04.json", "77a", "novelisation, retitled"), "V2-FOURTH-0103": ("Terror of the Zygons", "doctor_04.json", "82", "novelisation, retitled"),
 "NOV-8-TTW": ("Doctor Who and the Time War", "doctor_09.json", "NOV-WD-TTW", "Eighth Doctor copy removed; War Doctor and Ninth Doctor beats stay"),
 "GL01-0072": ("Doctor Who and the Rebel's Gamble", None, "GAME-6-RG", "misspelling of the surviving title"),
}
bt = {r["legacy beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
live = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    for b in json.load(open(f, encoding="utf-8"))["beats"]: live.setdefault((b["title"], os.path.basename(f)), []).append(b["id"]); live.setdefault((b["title"], None), []).append(b["id"])
out = []
for old, (title, f, sv, rel) in MAP.items():
    assert sv in bt and bt[sv]["status"] == "active", "pinned survivor %s for %s is not an active beat" % (sv, old)
    assert sv in live.get((title, f), []), "pinned survivor %s is not titled %r in %s" % (sv, title, f)
    out.append([old, bt[old]["beat id"], bt[old]["story id"], sv, bt[sv]["beat id"], bt[sv]["story id"], title, rel])
with open(os.path.join(ROOT, "docs", "migration", "novelisation_survivors_v1.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["retired legacy beat id", "retired beat id", "retired story id", "surviving legacy beat id", "surviving beat id", "surviving story id", "surviving title", "relation"]); w.writerows(out)
print(len(out), "rows")
