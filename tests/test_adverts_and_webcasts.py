#!/usr/bin/env python3
"""Adverts and webcasts (The Dude, 25 Dec 2026, 17:11). Method: docs/research/adverts_and_webcasts_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
s = lambda t: (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["v2"]["dateRating"])
a = B["BT-002499"]; check("On Through the 80's!: Australia, 1980, the second Romana only", s("BT-002499") == ("Australia", "medium", "medium") and a["yearLabel"] == "1980 CE" and a["friends"] == "Romana II")
a = B["BT-002293"]; check("The Final Battle: Leela outside the Capitol on the last day of the Time War, the date marked assumed", s("BT-002293") == ("Gallifrey, outside the Capitol", "medium", "low") and a["year"] == 4063 and a["friends"] == "Leela" and "date-assumed" in a["flags"])
check("The Eleventh Doctor Returns: in the TARDIS, its date still assumed", s("BT-006043") == ("The Doctor's TARDIS", "medium", "low") and "date-assumed" in B["BT-006043"]["flags"])
a = B["BT-007188"]; check("The Passenger: England in the 2020s, Tegan and no Doctor", s("BT-007188") == ("England", "medium", "low") and a["friends"] == "Tegan Jovanka" and a["v2"]["doctorsPresent"] == [] and 2020 <= a["year"] <= 2029)
w = [b for b in B.values() if b["title"] == "Who Is The Master?"]
check("Who Is The Master?: one entry, under the Twelfth Doctor, who is out; Missy, and not companion-only", len(w) == 1 and w[0]["doctor"] == "12th Doctor" and w[0]["location"] == "The Twelfth Doctor's TARDIS" and w[0]["v2"]["doctorsPresent"] == [] and w[0].get("foes") == "Missy" and w[0]["v2"]["classes"].get("companionOnly") is False, w and w[0]["v2"]["classes"])
check("it keeps its story ID", w[0]["storyId"] == "DW-04220")
G = {"BT-003694": "BT-003693", "BT-004868": None, "BT-004869": None, "BT-006375": "BT-006211", "BT-006776": None, "BT-005475": w[0]["v2"]["btId"]}
check("six entries retired, IDs reserved, and any entry that holds the story is there", all(t not in B and ID[t]["status"].startswith("retired") and (k is None or k in B) for t, k in G.items()))
sys.exit(1 if fails else 0)
