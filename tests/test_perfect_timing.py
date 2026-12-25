#!/usr/bin/env python3
"""Perfect Timing stories, and two entries retired (The Dude, 25 Dec 2026, 11:58). Method: docs/research/perfect_timing_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("A Genius of War and 50 Years are retired, IDs reserved", all(t not in B and ID[t]["status"].startswith("retired") for t in ("BT-004018", "BT-001619")))
check("A Genius For War keeps both its scenes, under the War Doctor", [(B[t]["title"], B[t]["doctor"]) for t in ("BT-004610", "BT-007491")] == [("A Genius For War", "War Doctor")] * 2)
# The stories were read in full on 25 Dec 2026, 20:48 (docs/research/perfect_timing_texts_v1.py); these replace the earlier checks from summaries.
S = lambda t: (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"])
WANT = {"BT-004008": "New Sotheby's, an auction house", "BT-003246": "The Bi-Al Foundation, asteroid K4067", "BT-000963": "Venus", "BT-003132": "Melkos 3", "BT-003245": "Santaland, Norwegian Lapland", "BT-003860": "Temple of In'sav'aar", "BT-004063": "Dellah", "BT-002837": "The Doctor's TARDIS"}
bad = [t for t, p in WANT.items() if S(t) != (p, "high", "low") or "date-assumed" not in B[t]["flags"] or "place-assumed" in B[t]["flags"]]
check("eight places come from the story text; their dates are still assumed", not bad, bad)
check("Child of Darkness, Fourth Doctor: March 2003", S("BT-002514") == ("A council estate, Britain", "medium", "high") and B["BT-002514"]["yearLabel"] == "March 2003 CE" and "place-assumed" in B["BT-002514"]["flags"])
m = [b for b in B.values() if b["title"] == "Child of Darkness" and b["doctor"] == "7th Doctor"]
check("Child of Darkness, Seventh Doctor with Mel: the Central European Zone, March 2083, the same story", len(m) == 1 and m[0]["yearLabel"] == "March 2083 CE" and m[0]["friends"] == "Melanie Bush" and m[0]["storyId"] == B["BT-002514"]["storyId"])
s = {b["location"]: b for b in B.values() if b["storyId"] == B["BT-003246"]["storyId"] and b is not B["BT-003246"]}
check("Schrodinger's Botanist: four more settings, each with Grant and the Doctor, only Obsidian assumed", set(s) == {"A Chelonian cruiser, in space", "The Matrix", "Kapteyn City", "Obsidian, a Silurian city, Earth"} and all(b["friends"] == "Grant Markham" and ("place-assumed" in b["flags"]) == b["location"].startswith("Obsidian") for b in s.values()), sorted(s))
check("Schrodinger's Botanist: all five settings share one assumed range", all((b["v2"]["yearFrom"], b["v2"]["yearTo"]) == (4900, 5100) for b in B.values() if b["storyId"] == B["BT-003246"]["storyId"]))
check("Venusian Sunset is in the age of the Venusians, with Venusian Lullaby", B["BT-000963"]["year"] == B["BT-000329"]["year"] == -3000000000)
check("Time Ruins is in neither book, so it stays unknown", B["BT-001349"]["v2"]["placeRating"] == "none")
sys.exit(1 if fails else 0)
