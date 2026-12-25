#!/usr/bin/env python3
"""Children in Need 2003 on the Game Station, 200,095 (The Dude, 25 Dec 2026, 16:21). Method: docs/research/children_in_need_2003_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
C = [B[t] for t in ("BT-002239", "BT-002240", "BT-002241")]; bw = B["BT-004848"]
check("Fourth, Sixth and Seventh Doctors on the Game Station, in Bad Wolf's band", [b["doctor"] for b in C] == ["4th Doctor", "6th Doctor", "7th Doctor"] and all("Game Station" in b["location"] and b["y"] == bw["y"] for b in C))
check("five years before Bad Wolf", all(b["year"] == 200095 == int(bw["year"]) - 5 for b in C))
check("place and date are low and marked assumed", all(b["v2"]["placeRating"] == b["v2"]["dateRating"] == "low" and {"place-assumed", "date-assumed"} <= set(b["flags"]) for b in C))
h = B["BT-001811"]
check("Happy Families: a studio in central London, December 1993 (The Dude, 16:29)", (h["location"], h["year"], h["yearLabel"], h["v2"]["placeRating"], h["v2"]["dateRating"]) == ("A television studio, central London", 1993.92, "December 1993 CE", "medium", "medium") and not {"date-assumed", "place-assumed"} & set(h["flags"]))
z = B["BT-001519"]
check("The Appliance of Science: Planet Zanussi, 1981 (The Dude, 16:35)", (z["location"], z["yearLabel"], z["v2"]["placeRating"], z["v2"]["dateRating"]) == ("Planet Zanussi", "1981 CE", "medium", "medium"))
z = B["BT-003622"]
check("Radio Times: a beach on Earth, 1989 (The Dude, 16:40)", (z["location"], z["yearLabel"], z["v2"]["placeRating"], z["v2"]["dateRating"]) == ("A beach, Earth", "1989 CE", "medium", "medium"))
sys.exit(1 if fails else 0)
