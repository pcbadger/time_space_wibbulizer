#!/usr/bin/env python3
"""Two audios called Ghosts (The Dude, 25 Dec 2026, 10:39). Method: docs/research/ghosts_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
t, r = B["BT-005356"], B["BT-005357"]
check("they are two stories, IDs unchanged for the entries", (t["id"], t["storyId"], r["id"], r["storyId"]) == ("row1044", "DW-04119", "row1442", "DW-05459") and [b["v2"]["btId"] for b in B.values() if b["storyId"] == "DW-05459"] == ["BT-005357"])
check("Tenth Doctor and River Song: Demonese 2, assumed date, nothing from Redacted", t["doctor"] == "10th Doctor" and "Demonese 2" in t["location"] and (t["v2"]["yearFrom"], t["v2"]["yearTo"], t["v2"]["dateRating"]) == (2734, 3034, "low") and "date-assumed" in t["flags"] and "Powell" not in t["yearLabel"] and not t.get("monsters"))
check("Redacted, episode 8: Powell Estate, 2022", r["doctor"] == "13th Doctor" and (r["location"], r["year"]) == ("Powell Estate", 2022.5) and r["y"] == B["BT-000814"]["y"])
check("neither is marked as a multi-Doctor story", not t["v2"].get("multiDoctorStory") and not r["v2"].get("multiDoctorStory"))
I = [x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "identity_changes_v1.csv"), encoding="utf-8-sig")) if x["operation"] == "split" and "DW-05459" in x["new story IDs"]]
check("the split is logged", len(I) == 1)
sys.exit(1 if fails else 0)
