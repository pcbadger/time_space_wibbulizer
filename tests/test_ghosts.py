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
check("notes, place and date sources name each story's own page, and neither is a stand-in", "10DA" in t["v2"]["pass2Cast"] and "Redacted" in r["v2"]["locationSource"] and "Redacted" in r["v2"]["dateSource"] and "10DA" not in r["v2"]["locationSource"] and all("rev 3" in x["v2"]["notes"] and not x["v2"].get("unknownLocationProxy") and x["v2"]["placeRating"] == "medium" for x in (t, r)) and r["v2"]["dateRating"] == "medium")
M = os.path.join(ROOT, "docs", "migration"); rd = lambda f: list(csv.DictReader(open(os.path.join(M, f), encoding="utf-8-sig")))
ID = {x["beat id"]: x for x in rd("beat_ids_v1.csv")}; CW = {x["beat id (new)"]: x for x in rd("beat_story_crosswalk_v1.csv")}; ST = {x["story id"]: x for x in rd("story_ids_v1.csv")}
FILE = {b["v2"]["btId"]: os.path.basename(f) for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WANT = {"BT-005356": ("DW-04119", "doctor_10.json"), "BT-005357": ("DW-05459", "doctor_13.json"), "BT-000814": ("DW-00351", "doctor_13.json")}
bad = [k for k, (s, f) in WANT.items() if not (ID[k]["story id"] == CW[k]["story id"] == B[k]["storyId"] == s and FILE[k] == CW[k]["file"] == f and ID[k]["status"].startswith("active") and ST[s]["status"].startswith("active"))]
check("registry, crosswalk, story list and data file agree for Salvation and both Ghosts", not bad, bad)
seen = [b["id"] for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
check("Salvation is in the data exactly once, and no entry is duplicated or lost", seen.count("V2-FIRSTD-0405") == 1 and len(seen) == len(set(seen)) == len(CW))
sys.exit(1 if fails else 0)
