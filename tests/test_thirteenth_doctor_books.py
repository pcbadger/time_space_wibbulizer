#!/usr/bin/env python3
"""Ghost Town, Paper Moon and At Childhood's End (The Dude, 25 Dec 2026, 20:58). Method: docs/research/thirteenth_doctor_books_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
W = {"BT-006573": ("Greensville, Texas, USA", "31 October 2019 CE", 6), "BT-006572": ("The TARDIS, parked on Earth", "30 October 2019 CE", 6), "BT-007602": ("The forest moon of Boda", "5301 to 5400 (midpoint)", 12), "BT-003705": ("London and Perivale, England", "January 2020 CE", 1), "BT-003704": ("A ruined Astingir city, on a planet not named", "1990 CE", 12)}
bad = [t for t, (p, l, band) in W.items() if (B[t]["location"], B[t]["yearLabel"], B[t]["y"] // 1, B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"]) != (p, l, band, "high", "high")]
check("five entries carry the books' own places and dates", not bad, bad)
check("the two Ghost Towns no longer share a place", B["BT-006573"]["location"] != B["BT-006843"]["location"])
s = {b["location"]: b for b in B.values() if b["title"] == "At Childhood's End" and b["v2"]["btId"] not in W}
check("At Childhood's End: the station round the Moon and the desert world are separate, only the second assumed", set(s) == {"An alien space station, orbiting the Moon", "Halogi-Kari's desert world, not named"} and [("place-assumed" in s[k]["flags"]) for k in sorted(s)] == [False, True], sorted(s))
check("the added scenes have no January bounds and name the book, not a wiki, as their date source", all(b["v2"].get("yearFrom") is None and b["v2"].get("yearTo") is None and b["v2"]["datePrecision"] != "month" and b["v2"]["dateStatus"] in ("sourced", "interpolated") and not b["v2"]["dateOffsetDerived"] for b in s.values()), [b["v2"]["dateStatus"] for b in s.values()])
sys.exit(1 if fails else 0)
