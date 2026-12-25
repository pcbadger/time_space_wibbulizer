#!/usr/bin/env python3
"""The ten River Song stories that were parked (The Dude, 25 Dec 2026, 10:39). Method: docs/research/river_song_v1.py."""
import glob, json, os, sys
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
sys.exit(1 if fails else 0)
