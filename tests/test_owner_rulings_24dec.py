#!/usr/bin/env python3
"""The Dude's rulings of 24 Dec 2026. Method: docs/research/owner_rulings_24dec_v1.py."""
import csv, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if "manifest" not in f:
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "owner_rulings_24dec_v1.csv"), encoding="utf-8")))
TAG = "Owner rulings (The Dude, 24 Dec 2026)"; seen, later = set(), set()
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3 and r[3].startswith(TAG): seen.add((r[0], r[1]))
    elif len(r) > 3 and (r[0], r[1]) in seen and not r[3].startswith("Human band by year"): later.add(r[0])
live = [r for r in R if r["beat id"] in B and r["beat id"] not in later]; b_ = lambda r: B[r["beat id"]]
check("each beat and field is ruled once", len({(r["beat id"], r["field"]) for r in R}) == len(R) and len(R) == 780, len(R))
bad = [r["beat id"] for r in live if b_(r)["v2"].get("dateRating" if r["field"] == "date" else "placeRating") != "low"]
check("every ruled field is rated low", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["field"] == "place" and (b_(r)["location"] != r["place"] or (int(r["band"]) >= 0 and int(b_(r)["y"] // 1) != int(r["band"])) or (r["flag"] and r["flag"] not in b_(r)["flags"]))]
check("places are in their band, and leaned or assumed worlds carry a flag to find them by", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["field"] == "date" and not int(r["year from"]) <= b_(r)["year"] < int(r["year to"]) + 1]
check("dates plot inside their range", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["rule"] == "vast" and b_(r)["year"] != float(r["year to"])]
check("enormous spans plot at the end of the range", not bad, bad[:5])
c = [int(r["year from"]) for r in R if r["rule"] == "colony"]
check("undated human colonies start at 2200 and step two years, 300 years wide", c == [2200 + 2 * i for i in range(len(c))] and all(int(r["year to"]) - int(r["year from"]) == 300 for r in R if r["rule"] == "colony"), len(c))
bad = [b["id"] for b in B.values() if "Unbound Universe" in (b.get("location") or "") and b["y"] >= 0]
check("Unbound Universe places are in the parallel band", not bad, bad[:5])
hb = [r[0] for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[3].startswith("Human band by year") and r[0] != "V2-TENTHD-0077"]   # Art Attack had borrowed another story's place (tests/test_same_title_mixups.py)
s = sorted((B[i]["year"], B[i]["y"]) for i in hb if i in B and i not in later); lo = [y for x, y in s if x < 2500]; hi = [y for x, y in s if x >= 4000]
check("human space with a specific year sits higher in the band the later it is", len(s) > 50 and all(11 <= y < 12 for _, y in s) and lo and hi and max(lo) < min(hi), (len(s), max(lo or [0]), min(hi or [0])))
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
