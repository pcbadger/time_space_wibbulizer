#!/usr/bin/env python3
"""The two Quinn and Howett strips in the Doctor Who Yearbook 1994 (The Dude, 25 Dec 2026, 14:52). Method: docs/research/yearbook_1994_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: dict(b, _f=os.path.basename(f)) for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID, ST = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id"), rd("story_ids_v1.csv", "story id")
GRIM = {"BT-000363": "Untitled 0001", "BT-001365": "Untitled 0004", "BT-001458": "Untitled 0005", "BT-002172": "Untitled 0006", "BT-002921": "Untitled 0007", "BT-003197": "Untitled 0010", "BT-003591": "Untitled 0013"}
check("Grim Realisation of a Time Lord: seven entries, one story, no setting, old titles kept", all(B[t]["title"] == "Grim Realisation of a Time Lord" and B[t]["v2"]["titleBeforeCorrection"] == o and "no-setting" in B[t]["flags"] and B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] == "DW-00153" for t, o in GRIM.items()))
check("the six emptied story IDs are retired, not reused", all(ST[s]["status"].startswith("retired") for s in ("DW-00710", "DW-00790", "DW-01375", "DW-01991", "DW-02227", "DW-02568")))
# id: Doctor, file, place, place rating, place assumed, year, precision
WANT = {"BT-007680": ("1st Doctor", "doctor_01.json", "The court of Elizabeth I, England", "medium", 0, 1594.5, "range"), "BT-007681": ("2nd Doctor", "doctor_02.json", "A battlefield, France", "low", 1, 1337.5, "approximate"), "BT-007682": ("2nd Doctor", "doctor_02.json", "A battlefield, France", "low", 1, 1453.5, "approximate"), "BT-007683": ("3rd Doctor", "doctor_03.json", "Stonehenge, England", "medium", 0, -2500, "range"), "BT-007684": ("4th Doctor", "doctor_04.json", "John Logie Baird's workshop, England", "medium", 0, 1924.5, "range"), "BT-007685": ("5th Doctor", "doctor_05.json", "The first steam train, Wales", "low", 1, 1804.5, "approximate"), "BT-007686": ("6th Doctor", "doctor_06.json", "Egypt, beside Cleopatra's obelisk", "medium", 0, -40.5, "range"), "BT-007687": ("7th Doctor", "doctor_07.json", "An execution, London", "low", 1, 1606.5, "approximate")}
got = lambda b: (b["doctor"], b["_f"], b["location"], b["v2"]["placeRating"], int("place-assumed" in b["flags"]), b["year"], b["v2"]["datePrecision"])
bad = [(t, got(B[t])) for t in WANT if got(B[t]) != WANT[t]]
check("Infamous Moments: eight scenes, each with its Doctor, file, place and year", not bad, bad)
check("all eight are one story, with every date low and marked assumed", len({B[t]["storyId"] for t in WANT}) == 1 and all(B[t]["title"] == "Doctor Who's Infamous Moments in History" and B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] and B[t]["v2"]["dateRating"] == "low" and "date-assumed" in B[t]["flags"] for t in WANT))
check("Adric is with the Fifth Doctor and Ace with the Seventh", (B["BT-007685"]["friends"], B["BT-007687"]["friends"]) == ("Adric", "Ace"))
g = lambda t: (B[t]["location"], B[t]["year"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"])
check("The Lesson of the Unholy Water (15:26)", g("BT-005890") == ("England — St John's Monastery island, the Well of the Mother's Tears", 1617.0, "medium", "medium"))   # place confirmed by The Dude, 17:41
check("Tricky Dicky and Apply Within are dropped, IDs reserved (16:13)", all(t not in B and ID[t]["status"].startswith("retired") for t in ("BT-005926", "BT-005921")))
D11 = [b["v2"]["btId"] for b in json.load(open(os.path.join(ROOT, "data", "doctor_11.json"), encoding="utf-8"))["beats"]]
check("Three Months, Three Companions.: Area 51, 1969, just before Day of the Moon", g("BT-005924") == ("Area 51, Nevada", 1969.4, "medium", "medium") and D11.index("BT-005924") + 1 == D11.index("BT-005736"))
check("Waving Through Time: Pinewood 1968, Hamlet 1601, the comet 1066, one story", [(B[t]["location"], int(B[t]["year"]), B[t]["storyId"]) for t in ("BT-005741", "BT-007688", "BT-007689")] == [("Pinewood Studios, Buckinghamshire, England", 1968, "DW-04450"), ("A theatre, London", 1601, "DW-04450"), ("England, as Halley's Comet passes", 1066, "DW-04450")])
sys.exit(1 if fails else 0)
