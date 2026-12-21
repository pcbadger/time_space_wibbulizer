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
MIGD = os.path.join(ROOT, "docs", "migration")
bt = {r["legacy beat id"]: r for r in csv.DictReader(open(os.path.join(MIGD, "beat_ids_v1.csv"), encoding="utf-8-sig"))}
st = {r["story id"]: r for r in csv.DictReader(open(os.path.join(MIGD, "story_ids_v1.csv"), encoding="utf-8-sig"))}
check("every dropped beat is retired in the beat registry, its ID kept", all(i in bt and bt[i]["status"].startswith("retired") for i in DROPPED if i in bt))
live = {b["story id"] for k, b in bt.items() if b["status"] == "active"}
check("a story is active exactly when one of its beats is active (no empty active stories)", all((s["status"] == "active") == (sid in live) for sid, s in st.items()))
check("War/Ninth Time War story stays active (NOV-WD-TTW, P31-0440 survive)", st[bt["NOV-8-TTW"]["story id"]]["status"] == "active")
# Reviewer, PR 132 (round 444 follow-up): retired IDs are never reused, and every removed novelisation has an explicit old-to-survivor link.
sv = list(csv.DictReader(open(os.path.join(MIGD, "novelisation_survivors_v1.csv"), encoding="utf-8-sig")))
check("the survivor file covers every removed novelisation (18 rows)", {r["retired legacy beat id"] for r in sv} == {i for i in DROPPED if i in bt and bt[i]["status"].startswith("retired")} and len(sv) == 18)
check("every retired beat and story in it is retired in the registry", all(bt[r["retired legacy beat id"]]["status"].startswith("retired") and bt[r["retired legacy beat id"]]["beat id"] == r["retired beat id"] for r in sv))
check("every survivor is an active beat whose story is active", all(bt[r["surviving legacy beat id"]]["status"] == "active" and st[r["surviving story id"]]["status"] == "active" for r in sv))
check("a retired story ID is not used by any active beat", not [b for b in bt.values() if b["status"] == "active" and st[b["story id"]]["status"].startswith("retired")])
check("story IDs are unique, so a retired ID cannot also be allocated to a new story", len(st) == len({r["story id"] for r in csv.DictReader(open(os.path.join(MIGD, "story_ids_v1.csv"), encoding="utf-8-sig"))}))
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
