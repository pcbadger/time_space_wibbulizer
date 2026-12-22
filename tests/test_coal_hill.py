#!/usr/bin/env python3
"""Horror of Coal Hill (The Dude, 22 Dec 2026 08:55: one beat per Doctor). One short story, lead First Doctor; the Third, Eleventh and Twelfth Doctors are featured.
Each of the four Doctors keeps exactly one beat; the duplicates are retired in the registry (IDs never reused); the survivors keep their 'story-level, scene not checked' date wording."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
coal = [b for b in B.values() if b["title"] == "Doctor Who and the Horror of Coal Hill"]
per = {}
for b in coal: per[b["doctor"]] = per.get(b["doctor"], 0) + 1
check("one beat per Doctor: 1st, 3rd, 11th, 12th", per == {"1st Doctor": 1, "3rd Doctor": 1, "11th Doctor": 1, "12th Doctor": 1}, per)
check("the survivors are the first Doctor's NEW-1-020 and the three wiki-evidenced scenes", {b["id"] for b in coal} == {"NEW-1-020", "V2-THIRDD-0466", "P31-0448/r386Elev", "P31-0392/r179Twel"}, sorted(b["id"] for b in coal))
check("the three later scenes still say the 1963 date is story-level and the scene is not checked", all("scene not checked" in B[i]["yearLabel"] for i in ("V2-THIRDD-0466", "P31-0448/r386Elev", "P31-0392/r179Twel")))
bt = {r["legacy beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
for i in ("V2-THIRDD-0465", "P31-0448", "P31-0392"):
    check("%s is gone from the data and retired in the registry" % i, i not in B and bt[i]["status"].startswith("retired"))
for i in ("NEW-1-020", "V2-THIRDD-0466", "P31-0448/r386Elev", "P31-0392/r179Twel"):
    check("%s is active in the registry" % i, bt[i]["status"] == "active")
MIG = os.path.join(ROOT, "docs", "migration")
st = {r["story id"]: r for r in csv.DictReader(open(os.path.join(MIG, "story_ids_v1.csv"), encoding="utf-8-sig"))}
sv = list(csv.DictReader(open(os.path.join(MIG, "duplicate_beat_survivors_v1.csv"), encoding="utf-8-sig")))
PIN = {"V2-THIRDD-0465": ("BT-000063", "V2-THIRDD-0466", "BT-000064"), "P31-0448": ("BT-000065", "P31-0448/r386Elev", "BT-000066"), "P31-0392": ("BT-000067", "P31-0392/r179Twel", "BT-000068")}
check("the survivor file pins the retired and surviving BT IDs", {r["retired legacy beat id"]: (r["retired beat id"], r["surviving legacy beat id"], r["surviving beat id"]) for r in sv} == PIN)
check("all seven beats stay in the one story DW-00021, which stays active", all(r["retired story id"] == "DW-00021" == r["surviving story id"] for r in sv) and st["DW-00021"]["status"] == "active")
check("no exact reference to a removed ID in the data, the crosswalk or the story registers", not [i for i in PIN if i in B or any(i in (c for c in row) for row in csv.reader(open(os.path.join(MIG, "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig")))])
led = list(csv.reader(open(os.path.join(ROOT, "docs", "research", "story_evidence_ledger_v1.csv"), encoding="utf-8")))
check("the ledger flags the three later scenes' 1963.5 as an unresolved scene date, not verified chronology", all(any(r[1] == o and r[2] == "date" and "scene date unresolved" in r[6] for r in led if len(r) > 6) for o in ("V2-THIRDD-0466", "P31-0448/r386Elev", "P31-0392/r179Twel")))
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
