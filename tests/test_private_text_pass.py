#!/usr/bin/env python3
"""Private-library pass (The Dude, 24 Dec 2026). Method: docs/research/private_text_pass_v1.py."""
import csv, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if "manifest" not in f:
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "private_text_pass_decisions_v1.csv"), encoding="utf-8")))
TAG = "Private text pass (24 Dec 2026)"; mine, later = {}, set()
FIELD = {"year": "date", "yearLabel": "date", "v2.dateRating": "date", "v2.dateSource": "date", "location": "place", "y": "place", "v2.placeRating": "place", "v2.locationSource": "place"}   # superseded per field, not per beat
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) < 4: continue
    if r[3].startswith(TAG): mine.setdefault(r[0], set()).add(r[1])
    elif r[0] in mine and r[1] in mine[r[0]] and r[1] in FIELD: later.add((r[0], FIELD[r[1]]))
live = [r for r in dec if r["outcome"] in ("apply", "support") and r["beat id"] in B and (r["beat id"], r["field"]) not in later]
RETIRED = {r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
gone = [r["beat id"] for r in dec if r["beat id"] not in B and r["beat id"] not in RETIRED]
check("every decided beat is in the data unless it is explicitly retired", not gone, gone[:5])
KEY = {"date": "dateRating", "place": "placeRating"}
V = lambda r: B[r["beat id"]]["v2"]
check("each beat and field is decided once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) == 4378, len(dec))
bad = [r["beat id"] for r in live if V(r).get(KEY[r["field"]]) != r["rating"] or not str(V(r).get(KEY[r["field"]] + "Review")).startswith("24 Dec 2026: looked at the private library")]
check("every applied or supported field carries its rating and a review note", not bad, bad[:5])
check("nothing is above medium, and medium only from the story's own text", all(r["rating"] == "low" or (r["rating"] == "medium" and r["source"] == "private text") for r in live))
PH = re.compile(r"inferred|interpolat|placeholder|typical placement|unspecified|unknown|placed at the|not a story date|graphical", re.I)
bad = [r["beat id"] for r in dec if r["outcome"] == "apply" and r["stored value (before)"] and not PH.search(r["stored value (before)"])]
check("only placeholders were replaced", not bad, bad[:5])
bad = [r["beat id"] for r in dec if r["outcome"] not in ("apply",) and r["beat id"] in B and (r["beat id"], r["field"]) not in later and ("yearLabel" if r["field"] == "date" else "location") in mine.get(r["beat id"], ())]
check("supported values and questions leave the stored value alone", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["outcome"] == "apply" and r["field"] == "date" and not int(r["year from"]) <= B[r["beat id"]]["year"] <= int(r["year to"])]
check("a replaced date plots inside its evidence range", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["outcome"] == "apply" and r["field"] == "place" and int(r["band"]) >= 0 and int(B[r["beat id"]]["y"] // 1) != int(r["band"])]
check("a replaced place plots in its band", not bad, bad[:5])
bad = [r["beat id"] for r in dec if r["outcome"] == "apply" and r["field"] == "date" and r["basis"].startswith("release year") and int(r["year to"]) - int(r["year from"]) != 2]
check("present-day stories take the release year plus or minus one", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["basis"] == "UNIT dating" and r["outcome"] == "apply" and ("unit-date" not in (B[r["beat id"]].get("flags") or []) or "UNIT dating" not in V(r)["dateSource"])]
check("UNIT-dated beats are flagged and name UNIT dating as the source", not bad, bad[:5])
bad = [r["beat id"] for r in live if (r["basis"].startswith("release year") or r["basis"] == "UNIT dating") and r["field"] == "date" and int(B[r["beat id"]]["y"] // 1) not in range(0, 7) and not re.search(r"^Unknown location|^No setting \(|^Outer solar system$|^Alien world / space \(unnamed\)$", B[r["beat id"]]["location"])]
check("release-year and UNIT dates are for present-day Earth only: never on a named other world", not bad, bad[:5])
check("a named world with no shown class is never placed", all(r["outcome"].startswith(("question", "parked")) or r["outcome"] == "support" for r in dec if r["field"] == "place" and r["place"] and r["band"] == ""))
D = sum(b["v2"].get("dateRating") in ("none", "unknown") for b in B.values()); P = sum(b["v2"].get("placeRating") in ("none", "unknown") for b in B.values())
BASE = (37, 422)   # after the assumed dates and places of 24 Dec 2026 (2256 and 827 before them)
check("ratchet: dates and places rated none or unknown may not rise", D <= BASE[0] and P <= BASE[1], (D, P))
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
