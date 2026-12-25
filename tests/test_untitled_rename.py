#!/usr/bin/env python3
"""The 13 unidentified titles renamed to Untitled 0021..0033 (The Dude, 23 Dec 2026): old titles preserved, BT and story IDs unchanged, nothing else moved (Chas, PR 159)."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
GONE = {"BT-000613", "BT-004280", "BT-003182", "BT-004961", "BT-006402"}   # BT-004280 is a double (18:30); the last three are second copies of Untitled 0008, 0014 and 0016 (The Dude, 25 Dec 2026, 14:22); Untitled 0021 (Full Stop, Second Doctor): retired by The Dude, 25 Dec 2026, 10:24, with the other ten that are not the Twelfth Doctor's
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
cw = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "untitled_rename_crosswalk_v1.csv"), encoding="utf-8")))
check("13 renames recorded, numbered 0021 to 0033 in order", len(cw) == 13 and [r["new title"] for r in cw] == ["Untitled %04d" % n for n in range(21, 34)])
every = cw; BACK = {"BT-005924"}   # Untitled 0031 has its printed title again, read by The Dude in The Brilliant Book 2012 (25 Dec 2026, 16:13)
cw = [r for r in cw if r["BT id"] not in GONE | BACK]
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    d = json.load(open(f, encoding="utf-8")); d = d if isinstance(d, list) else d["beats"]
    for b in d: B[b["v2"]["btId"]] = b
check("each beat carries the new title and its old title in v2.titleBeforeCorrection", all(B[r["BT id"]]["title"] == r["new title"] and B[r["BT id"]]["v2"].get("titleBeforeCorrection") == r["old title"] for r in cw))
check("Untitled 0031 is Three Months, Three Companions. again, same IDs", all(B[r["BT id"]]["title"] == r["old title"] and B[r["BT id"]]["storyId"] == r["story id before"] for r in every if r["BT id"] in BACK))
check("ratings, dates and BT IDs are still present on all seven that are live and still numbered", all(B[r["BT id"]]["v2"].get("dateRating") is not None and B[r["BT id"]]["v2"].get("placeRating") is not None for r in cw))
xw = {x["beat id (new)"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))}
check("story ID unchanged for all seven still numbered (before = after = built crosswalk)", all(r["story id before"] == r["story id after"] == xw[r["BT id"]]["story id"] for r in cw))
by = {}
for x in xw.values(): by.setdefault(x["story id"], []).append(x["beat id (new)"])
check("sibling counts unchanged: no beat moved out of or into these stories", all(len(by[r["story id after"]]) - 1 == int(r["other beats in that story"]) for r in cw))
check("every crosswalk title equals the beat title (no stale titles)", all(xw[r["BT id"]]["beat title"] == r["new title"] for r in cw))
ids = {x["beat id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("BT IDs still active in the registry; the five retired are recorded as retired", all(ids[r["BT id"]]["status"].startswith("active") for r in cw) and all(ids[t]["status"].startswith("retired") for t in GONE))
check("origin classes: three working titles, ten unresolved", sorted(set(r["origin class"] for r in every)) == ["known working title", "unresolved identity"] and sum(1 for r in every if r["origin class"] == "known working title") == 3)
check("Factor 11 records author and publication", "Shearman" in [r for r in every if r["BT id"] == "BT-004961"][0]["origin note"] and "Storybook 2007" in [r for r in every if r["BT id"] == "BT-004961"][0]["origin note"])
reg = list(csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "story_register_v1.csv"), encoding="utf-8-sig")))
rk = "story id (provisional)"
rows_by = {}
for x in reg: rows_by.setdefault(x[rk], []).append(x)
SHARED = {"DW-00266", "DW-03688"}  # Chas, PR 159: shared identity kept; the register shows the renamed beat as its own row
check("canonical story count: unique DW IDs in the register equal the unique story IDs in the built crosswalk (and the active stories in story_ids_v1.csv), however many rows share one", len(rows_by) == len({x["story id"] for x in xw.values()}) == sum(1 for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "story_ids_v1.csv"), encoding="utf-8-sig")) if x["status"].startswith("active")), str((len(reg), len(rows_by))))
dups = {k for k, v in rows_by.items() if len(v) > 1}
check("only the two shared stories add duplicate register rows beyond main's one existing case (DW-01721)", dups == SHARED | {"DW-01721"}, str(sorted(dups)))
check("for both, rows sharing the ID sum to exactly the beats the crosswalk gives that story (nothing overwritten, nothing double-counted)", all(sum(int(r["beats"]) for r in rows_by[k]) == len(by[k]) for k in SHARED), str([(k, [r["beats"] for r in rows_by[k]], len(by[k])) for k in sorted(SHARED)]))
check("for both, one register row holds exactly the renamed beat and the other the remaining beats", all(sorted(int(r["beats"]) for r in rows_by[k]) == [1, len(by[k]) - 1] for k in SHARED if k != "DW-03688") and sorted(int(r["beats"]) for r in rows_by["DW-03688"]) == [1, 1])
check("register beats total equals the number of beats in the crosswalk", sum(int(x["beats"]) for x in reg) == len(xw), str((sum(int(x["beats"]) for x in reg), len(xw))))
check("no story ID was split: each shared story still has one ID in story_ids_v1.csv and no new DW ID exists for the renamed beats", all(sum(1 for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "story_ids_v1.csv"), encoding="utf-8-sig")) if x["story id"] == k) == 1 for k in SHARED))
sys.exit(1 if fails else 0)
