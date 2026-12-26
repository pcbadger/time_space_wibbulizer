#!/usr/bin/env python3
"""The ten River Song stories that were parked (The Dude, 25 Dec 2026, 10:39). Method: docs/research/river_song_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
TEN = ["BT-001841", "BT-007041", "BT-002773", "BT-005506", "BT-004023", "BT-002571", "BT-004560", "BT-004561", "BT-004562", "BT-007184"]
check("none of the ten is parked or undated", all(not B[t]["v2"].get("parked") and B[t]["v2"]["dateRating"] in ("low", "medium") for t in TEN))
GUESS = ["BT-002773", "BT-005506", "BT-004023", "BT-002571", "BT-004560", "BT-004561", "BT-004562"]
check("the seven with no source for a year are low, marked assumed and say so", all(B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] and "assumed" in B[t]["v2"]["dateRatingReview"] for t in GUESS))
check("Peepshow is at the same time as Carnival of Monsters on Inter Minor", B["BT-001841"]["year"] == B["BT-001589"]["year"] and B["BT-001589"]["title"] == "Carnival of Monsters")
check("Rulers, Shape of Fear, Bad Timing, The Night of the Doctor run in order", B["BT-004560"]["year"] < B["BT-004561"]["year"] < B["BT-004562"]["year"] < B["BT-004558"]["year"] == 3363)
check("Bad Timing is on Drey, medium, not a stand-in", B["BT-004562"]["location"].startswith("Drey") and B["BT-004562"]["v2"]["placeRating"] == "medium" and not B["BT-004562"]["v2"].get("unknownLocationProxy"))
check("the new scenes: Paris 2161, Kent 1971, the array 2091", [(B[t]["title"], int(B[t]["year"])) for t in ("BT-007663", "BT-007664", "BT-007665")] == [("Expiry Dating", 2161), ("The Power of River Song", 1971), ("The Power of River Song", 2091)] and B["BT-007663"]["year"] == B["BT-002770"]["year"])
check("the two Driftwoods keep their own casts", "Melanie Bush" in B["BT-003539"]["friends"] and B["BT-004023"]["friends"] == "Ace; River Song" and B["BT-003539"]["storyId"] != B["BT-004023"]["storyId"])
rd = lambda *p: list(csv.DictReader(open(os.path.join(ROOT, "docs", *p), encoding="utf-8-sig")))
ID = {x["beat id"]: x for x in rd("migration", "beat_ids_v1.csv")}; CW = {x["beat id (new)"]: x for x in rd("migration", "beat_story_crosswalk_v1.csv")}
NEW = {"BT-007663": ("SPL-row1042-2", "BT-002773", "doctor_10.json", 2161, "low", "low"), "BT-007664": ("SPL-V2-UNIT-0044-2", "BT-007041", "spinoffs.json", 1971.5, "medium", "medium"), "BT-007665": ("SPL-V2-UNIT-0044-3", "BT-007041", "spinoffs.json", 2091.5, "medium", "low")}
bad = [k for k, (i, host, f, y, d, p) in NEW.items() if not (B[k]["id"] == ID[k]["legacy beat id"] == CW[k]["beat id (legacy)"] == i and ID[k]["file"] == CW[k]["file"] == f and ID[k]["status"].startswith("active") and B[k]["storyId"] == CW[k]["story id"] == ID[k]["story id"] == B[host]["storyId"] and (B[k]["year"], B[k]["v2"]["dateRating"], B[k]["v2"]["placeRating"]) == (y, d, p) and B[k]["flags"] == ["audio"])]
check("the three new entries agree in data, registry and crosswalk, with the right ratings and flags", not bad, bad)
check("their cast is for the scene, low and marked INFERRED", all(B[k]["friends"] and B[k]["v2"]["castRating"] == "low" and B[k]["v2"]["castSource"].startswith("INFERRED") and "copied" not in B[k]["v2"]["notes"] for k in NEW))
PK = {x["beat id"]: x["decision"] for x in rd("eyespider_combined_list", "parked_spinoffs_v1.csv")}
check("all ten are unparked on the parked list too", all(PK[B[t]["id"]] == "unparked" for t in TEN))
p = B["BT-007041"]; check("The Power of River Song: medium for the 2010s, the exact year said to be assumed", (p["v2"]["yearFrom"], p["v2"]["yearTo"], p["v2"]["datePrecision"], p["v2"]["dateRating"]) == (2010, 2019, "approximate", "medium") and "assumed" in p["v2"]["dateRatingReview"] and 2010 <= p["year"] <= 2019)
check("Expiry Dating keeps all three years on file", all(y in B["BT-007663"]["v2"]["dateRatingReview"] for y in ("2160", "2161", "2061")))
d = B["BT-004023"]; check("Driftwood is not a stand-in or a placeholder, and its cast names its own page", not d["v2"].get("unknownLocationProxy") and "placeholder-location" not in d["flags"] and "Driftwood (audio story)" in d["v2"]["pass2Cast"] and "Melanie" not in d["friends"])
SW = {(x[0], x[1]) for x in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(x) > 3 and x[1] in ("v2.dateRating", "v2.placeRating") and x[3].startswith("River Song (The Dude, 25 Dec")}
OK = {B[t]["id"] for t in TEN + list(NEW)}
check("the older sweep tests are excused only for these entries, and each one's rating is checked here", {i for i, _ in SW} <= OK and len(SW) == 17, len(SW))
RATE = {"BT-001841": "low", "BT-007041": "medium", "BT-002773": "low", "BT-005506": "low", "BT-004023": "low", "BT-002571": "low", "BT-004560": "low", "BT-004561": "low", "BT-004562": "low"}
check("each excused date has the rating its evidence allows", all(B[t]["v2"]["dateRating"] == r for t, r in RATE.items()))
undated = [b for b in B.values() if b["v2"].get("dateRating") in ("none", "unknown")]
check("eight entries elsewhere still have no date", len(undated) == 8 and not {b["v2"]["btId"] for b in undated} & set(TEN), len(undated))
sys.exit(1 if fails else 0)
