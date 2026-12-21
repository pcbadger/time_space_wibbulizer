#!/usr/bin/env python3
"""The novelisations removed on 21 Dec 2026 (The Dude: same title and Doctor as a TV story, media novel) stay out of the active data.
Historical rows that still name them (scene analysis, monsters, cast additions, corrections) must stay inactive: the build filters them through dropped_new_beats_v1.csv.
The Fifth Doctor namesake PDA-63 (DW-01759) stays separate from the Fifteenth Doctor Empire of Death novelisation."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DROPPED = ["V2-FIRSTD-0188", "V2-FOURTH-0578", "V2-FIFTEE-0071", "V2-FIRSTD-0461", "V2-FOURTH-0765",
           # Target novelisations published under another title (The Dude, 21 Dec 2026 20:47)
           "V2-FIRSTD-0301", "V2-FIRSTD-0335", "V2-SECOND-0145", "V2-THIRDD-0125", "V2-THIRDD-0127", "V2-THIRDD-0395", "V2-THIRDD-0396", "V2-THIRDD-0418", "V2-FOURTH-0036", "V2-FOURTH-0103",
           # three more owner-directed removals, 21 Dec 2026 20:58: the Second Doctor copy of Auton Invasion, the Eighth Doctor Time War, the misspelt Rebel's Gambit
           "V2-SECOND-0143", "NOV-8-TTW", "GL01-0072"]
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
ids = set(); titles = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if f.endswith("manifest.json"): continue
    d = json.load(open(f, encoding="utf-8")); d = d["beats"] if isinstance(d, dict) else d
    for b in d: ids.add(b["id"]); titles[b["id"]] = b["title"]
listed = {r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
check("the novelisations are listed as dropped", all(i in listed for i in DROPPED))
check("none of them is in the active data", not any(i in ids for i in DROPPED))
xw = csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))
cw = {r["beat id (legacy)"] for r in xw}; assert len(cw) > 1000
check("none is in the active beat crosswalk", not any(i in cw for i in DROPPED))
check("the TV stories they novelise are still present", all(any(t.startswith(n) for t in titles.values()) for n in ("Shada", "Empire of Death", "The Daleks", "The Web Planet", "The Crusade", "The Moonbase", "Invasion of the Dinosaurs", "Frontier in Space", "Spearhead from Space", "Doctor Who and the Silurians", "Colony in Space", "Robot", "Terror of the Zygons")))
check("PDA-63 (Fifth Doctor namesake) is untouched", "PDA-63" in ids and "NOV-WD-TTW" in ids and "P31-0440" in ids and "GAME-6-RG" in ids)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
