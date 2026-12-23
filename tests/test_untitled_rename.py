#!/usr/bin/env python3
"""The 13 unidentified titles renamed to Untitled 0021..0033 (The Dude, 23 Dec 2026): old titles preserved, BT and story IDs unchanged, nothing else moved (Chas, PR 159)."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
cw = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "untitled_rename_crosswalk_v1.csv"), encoding="utf-8")))
check("13 renames recorded, numbered 0021 to 0033 in order", len(cw) == 13 and [r["new title"] for r in cw] == ["Untitled %04d" % n for n in range(21, 34)])
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    d = json.load(open(f, encoding="utf-8")); d = d if isinstance(d, list) else d["beats"]
    for b in d: B[b["v2"]["btId"]] = b
check("each beat carries the new title and its old title in v2.titleBeforeCorrection", all(B[r["BT id"]]["title"] == r["new title"] and B[r["BT id"]]["v2"].get("titleBeforeCorrection") == r["old title"] for r in cw))
check("ratings, dates and BT IDs are still present on all 13", all(B[r["BT id"]]["v2"].get("dateRating") is not None and B[r["BT id"]]["v2"].get("placeRating") is not None for r in cw))
xw = {x["beat id (new)"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))}
check("story ID unchanged for all 13 (before = after = built crosswalk)", all(r["story id before"] == r["story id after"] == xw[r["BT id"]]["story id"] for r in cw))
by = {}
for x in xw.values(): by.setdefault(x["story id"], []).append(x["beat id (new)"])
check("sibling counts unchanged: no beat moved out of or into these stories", all(len(by[r["story id after"]]) - 1 == int(r["other beats in that story"]) for r in cw))
check("every crosswalk title equals the beat title (no stale titles)", all(xw[r["BT id"]]["beat title"] == r["new title"] for r in cw))
ids = {x["beat id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("BT IDs still active in the registry", all(ids[r["BT id"]]["status"].startswith("active") for r in cw))
check("origin classes: three working titles, ten unresolved", sorted(set(r["origin class"] for r in cw)) == ["known working title", "unresolved identity"] and sum(1 for r in cw if r["origin class"] == "known working title") == 3)
check("Factor 11 records author and publication", "Shearman" in [r for r in cw if r["BT id"] == "BT-004961"][0]["origin note"] and "Storybook 2007" in [r for r in cw if r["BT id"] == "BT-004961"][0]["origin note"])
sys.exit(1 if fails else 0)
