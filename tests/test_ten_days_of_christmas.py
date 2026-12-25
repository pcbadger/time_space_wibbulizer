#!/usr/bin/env python3
"""Ten Days of Christmas (The Dude, 25 Dec 2026, 19:00). Method: docs/research/ten_days_of_christmas_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
W = {"BT-005437": ("An Earth colony outpost, not named", "low", 11), "BT-004919": ("A hydrocarbon rig on an alien world, not named", "low", 12), "BT-005141": ("UNIT Moonbase, the Moon", "medium", 8), "BT-004946": ("A hidden city in the Brazilian jungle", "medium", 6), "BT-005036": ("A planet of flying dinosaurs, not named", "low", 11), "BT-005112": ("Space Station Ex-Mas 1", "medium", 11), "BT-005116": ("The Grief Collector's mansion", "low", 12), "BT-006382": ("The Shadow Proclamation", "low", 11)}
bad = [t for t, (p, r, band) in W.items() if (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["y"] // 1) != (p, r, band) or (r == "low") != ("place-assumed" in B[t]["flags"])]
check("eight places set, in their bands, with every low one marked assumed", not bad, bad)
check("The Christmas Blessing is December 2183 and The Eternal Present 1937", all(B[t]["yearLabel"] == l and B[t]["v2"]["dateRating"] == "medium" and "date-assumed" not in B[t]["flags"] for t, l in (("BT-005141", "December 2183 CE"), ("BT-004946", "1937 CE"))))
sys.exit(1 if fails else 0)
