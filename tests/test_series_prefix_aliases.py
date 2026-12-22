#!/usr/bin/env python3
"""CONSOLIDATED 22 Dec 2026 (The Dude, 09:02: "Consolidate all of those and keep the titles without the :"): the fifteen pairs below were merged into the owner-list beats and PINNED is now only the record of what was merged.
A beat titled "Series: Title" whose stripped title matches an owner-list beat (id OL-...) of the same Doctor is a likely alias of that beat
(same work, same Doctor, same series part). The fifteen pairs known on 21 Dec 2026 (Hornet's Nest, Demon Quest and Serpent Crest arcs; the titles are arc parts, often wrongly quoted by the anthology title (The Dude)) are
pinned below. They are an open identity question (Chas, PR 125), so none of them may be given a researched date of its own until the
identity is settled. A NEW pair fails this test until someone reviews it and adds it to PINNED."""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINNED = {('row1220', 'OL-AG-HN1'), ('row1221', 'OL-AG-HN2'), ('row1222', 'OL-AG-HN3'), ('row1223', 'OL-AG-HN4'), ('row1224', 'OL-AG-HN5'),
          ('row1225', 'OL-AG-DQ1'), ('row1226', 'OL-AG-DQ2'), ('row1227', 'OL-AG-DQ3'), ('row1228', 'OL-AG-DQ4'), ('row1229', 'OL-AG-DQ5'),
          ('row1230', 'OL-AG-SC4'), ('row1231', 'OL-AG-SC2'), ('row1232', 'OL-AG-SC1'), ('row1233', 'OL-AG-SC3'), ('row1234', 'OL-AG-SC5')}
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
beats = []
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")): beats += json.load(open(f, encoding="utf-8"))["beats"]
key = lambda b, t: (b["doctor"], re.sub(r"[^a-z0-9]", "", t.lower()))
ol = {key(b, b["title"]): b for b in beats if b["id"].startswith("OL-")}
pairs = {}
for b in beats:
    if ": " in b["title"] and not b["id"].startswith("OL-"):
        o = ol.get(key(b, b["title"].split(": ", 1)[1]))
        if o: pairs[(b["id"], o["id"])] = (b, o)
check("no series-prefixed alias pair remains in the data", not pairs, sorted(pairs))
import csv
MIG = os.path.join(ROOT, "docs", "migration")
bt = {r["legacy beat id"]: r for r in csv.DictReader(open(os.path.join(MIG, "beat_ids_v1.csv"), encoding="utf-8-sig"))}
st = {r["story id"]: r for r in csv.DictReader(open(os.path.join(MIG, "story_ids_v1.csv"), encoding="utf-8-sig"))}
ids = {b["id"] for b in beats}
check("the fifteen row beats are gone and retired in the registry", all(a not in ids and bt[a]["status"].startswith("retired") for a, o in PINNED))
check("the fifteen owner-list survivors are in the data, active, with the plain title (no colon)", all(o in ids and bt[o]["status"] == "active" and ": " not in next(b["title"] for b in beats if b["id"] == o) for a, o in PINNED))
sv = list(csv.DictReader(open(os.path.join(MIG, "alias_survivors_v1.csv"), encoding="utf-8-sig")))
check("alias_survivors_v1.csv maps all fifteen, and its BT and DW columns agree with the registries", {(r["retired legacy beat id"], r["surviving legacy beat id"]) for r in sv} == PINNED and all(bt[r["retired legacy beat id"]]["beat id"] == r["retired beat id"] and bt[r["retired legacy beat id"]]["story id"] == r["retired story id"] and bt[r["surviving legacy beat id"]]["beat id"] == r["surviving beat id"] and bt[r["surviving legacy beat id"]]["story id"] == r["surviving story id"] for r in sv))
check("every retired story is retired and every surviving story is active", all(st[r["retired story id"]]["status"].startswith("retired") and st[r["surviving story id"]]["status"] == "active" for r in sv))
check("the survivors keep their own dates (The Hexford Invasion stays August 2012, Hive of Horror 24 Dec 2010)", next(b for b in beats if b["id"] == "OL-AG-SC3")["year"] == 2012.62 and next(b for b in beats if b["id"] == "OL-AG-HN5")["year"] == 2010.98)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
