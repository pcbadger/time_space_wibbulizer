#!/usr/bin/env python3
"""Entries that had borrowed the place or date of a same-titled story (The Dude, 25 Dec 2026, 21:27). Method: docs/research/same_title_mixups_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
# (the corrected entry, the different story it had been matched to)
PLACE = [("BT-004174", "BT-006329"), ("BT-002965", "BT-003908"), ("BT-005485", "BT-005638"), ("BT-005061", "BT-006069"), ("BT-002531", "BT-003784"), ("BT-007106", "BT-001953"), ("BT-001338", "BT-004094"), ("BT-006796", "BT-006312"), ("BT-005397", "BT-006421"), ("BT-003621", "BT-006214"), ("BT-005889", "BT-006487"), ("BT-001630", "BT-003792"), ("BT-001631", "BT-003792"), ("BT-002097", "BT-001530"), ("BT-004143", "BT-004881"), ("BT-005566", "BT-003261"), ("BT-003327", "BT-006463"), ("BT-006044", "BT-000601"), ("BT-003800", "BT-005096"), ("BT-000596", "BT-002014"), ("BT-004948", "BT-004777"), ("BT-002516", "BT-002713"), ("BT-007134", "BT-004159"), ("BT-003823", "BT-005041")]
DATE = [("BT-003791", "BT-006069"), ("BT-004264", "BT-001203"), ("BT-004519", "BT-004039"), ("BT-004471", "BT-005596"), ("BT-004473", "BT-005596"), ("BT-004474", "BT-005596"), ("BT-001977", "BT-001931"), ("BT-001808", "BT-001807")]
bad = [a for a, k in PLACE if B[a]["location"] == B[k]["location"] or B[a]["storyId"] == B[k]["storyId"]]
check("24 entries no longer share a place with a different story of the same title", not bad and len(PLACE) == 24, bad)
bad = [a for a, k in DATE if B[a]["yearLabel"] == B[k]["yearLabel"]]
check("8 entries no longer share a date with a different story of the same title", not bad, bad)
ids = [a for a, _ in PLACE + DATE]
bad = [a for a in ids if "matched from" in B[a]["yearLabel"] or "matched from" in str(B[a]["v2"].get("locationSource"))]
check("none of them still rests on a match to another entry", not bad, bad)
check("Human Nature, the novel: Farringham in Norfolk, April 1914", (B["BT-003823"]["location"], B["BT-003823"]["yearLabel"]) == ("Farringham, Norfolk, England", "April 1914 CE"))
check("The Well-Mannered War: novel and audio share about 10 billion", B["BT-002435"]["year"] == B["BT-002436"]["year"] == 10000000000)
check("The Traitor: comic and audio reading share the Sigimund Galaxy", B["BT-001988"]["location"] == B["BT-001989"]["location"] == "A planet in the Sigimund Galaxy")
check("Last Christmas, Seventh Doctor: the trenches and the London pub are separate", {b["location"] for b in B.values() if b["storyId"] == B["BT-003621"]["storyId"]} == {"The trenches, France", "A pub, London"})
check("the Crossroads of Time gamebook is retired and the comic remains (The Dude, 21:41)", "BT-003587" not in B and "BT-003586" in B)
d = B["BT-006364"]; check("Doctor, Doctor, Doctor, Twelfth Doctor: the LEGO webcast, not the audio", (d["location"], d["yearLabel"]) == ("Brick Boulevard, a LEGO world", "2014 to 2018 (midpoint)") and B["BT-004003"]["location"] == "England")
check("dates taken from another scene of the story are marked assumed", all(B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] for t in ("BT-005061", "BT-002403")))
check("The End, Eleventh Doctor, sits in the 57th century", (B["BT-006044"]["v2"]["yearFrom"], B["BT-006044"]["v2"]["yearTo"]) == (5601, 5700))
sys.exit(1 if fails else 0)
