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
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
