#!/usr/bin/env python3
"""The 214 entries with no place (The Dude, 25 Dec 2026, 07:15). Method: docs/research/unknown_places_214_v1.py and unknown_places_review_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
P_ = lambda *a: os.path.join(ROOT, *a); TAG = "Unknown places (The Dude, 25 Dec 2026, 07:15)"
B = {b["v2"]["btId"]: b for f in glob.glob(P_("data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = list(csv.DictReader(open(P_("docs", "research", "unknown_places_214_v1.csv"), encoding="utf-8"))); P = [r for r in R if r["outcome"] == "placed"]
ID = {r["beat id"]: r for r in csv.DictReader(open(P_("docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
DROP = {r["beat id"]: r["reason"] for r in csv.DictReader(open(P_("docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
last = {}
for r in csv.reader(open(P_("docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3: last[(r[0], r[1])] = r[3]
DATES = {"001424": (1970, 1970, "low", 0), "001669": (1969, 1973, "low", 1), "001677": (1970, 1974, "low", 1), "002051": (1965, 1965, "medium", 0), "002450": (1970, 1979, "medium", 0), "002699": (1985, 1989, "medium", 0), "002770": (2161, 2161, "low", 0), "003050": (2002, 2006, "low", 1), "003117": (1901, 1903, "low", 1), "003118": (1924, 1924, "medium", 0), "003316": (2006, 2010, "low", 1), "005289": (2007, 2011, "low", 1), "005295": (500, 1500, "low", 0), "005297": (2007, 2011, "low", 1), "005900": (1943, 1943, "medium", 0), "007126": (793, 793, "medium", 0), "007133": (-570, -570, "medium", 0), "007169": (1991, 1991, "medium", 0)}
RETIRED = {"BT-001452", "BT-001315", "BT-001321", "BT-005402", "BT-003226", "BT-002229", "BT-005926", "BT-006426", "BT-004835", "BT-004575", "BT-005409", "BT-004018", "BT-006812", "BT-006571", "BT-005622", "BT-004570", "BT-004571", "BT-004608"}   # the last 6 are doubles dropped on 25 Dec 2026, 18:30; one entry for the Slist Show; The Key to the Key to Time is held by Doctor of War (The Dude, 25 Dec 2026, 07:39); Tessaract is Tesseract (07:58)
leg = lambda t: ID[t]["legacy beat id"]
check("214 entries listed once: 118 placed, 96 unknown", len(R) == 214 == len({r["beat id"] for r in R}) and len(P) == 118)
check("every placed entry names its source and is low or medium", all(r["why"] and r["rating"] in ("low", "medium") for r in P))
def state(r):
    t = r["beat id"]
    if t not in B: return "ok" if t in RETIRED and ID[t]["status"].startswith("retired") and leg(t) in DROP else "missing without a retirement"
    who = last.get((leg(t), "location"), "")
    if not who: return "no correction on file"
    if not who.startswith(TAG): return "ok"   # a later named correction replaced it
    b = B[t]; return "ok" if b["location"] == r["place"] and b["v2"]["placeRating"] == r["rating"] and b["v2"].get("unknownLocationProxy") is False and bool(r["assumed"]) == ("place-assumed" in b["flags"]) else "data differs"
bad = [(r["beat id"], state(r)) for r in P if state(r) != "ok"]
check("every placed row is an active entry carrying that place, a recorded retirement, or a later correction", not bad, bad[:5])
check("exactly the approved entries are retired (Trail of Fire on 26 Dec 2026, 08:59; two TV Comic copies on 26 Dec 2026, 07:47; the mistyped doubles at 21:19; the 18:30 doubles; A Genius of War on 25 Dec 2026, 11:58; the misspelled Dorium Maldovar at 12:33; Tricky Dicky at 16:13)", {r["beat id"] for r in R if r["beat id"] not in B} == RETIRED)
bad = []
for r in R:
    if r["outcome"] == "still unknown" and r["beat id"] in B and last.get((leg(r["beat id"]), "v2.placeRating"), TAG).startswith(TAG):
        if B[r["beat id"]]["v2"].get("placeRating") not in ("none", "unknown"): bad.append(r["beat id"])
check("every row still unknown is rated none or unknown, unless a later correction placed it", not bad, bad[:5])
bad = []
for t, (lo, hi, rate, assumed) in DATES.items():
    b = B.get("BT-" + t); w = last.get((leg("BT-" + t), "year"), "")
    if b is None or not w: bad.append((t, "missing")); continue
    if not w.startswith(TAG): continue
    v = b["v2"]; one = lo == hi
    if b["year"] != (lo if one else (lo + hi) / 2) or (v.get("yearFrom"), v.get("yearTo")) != ((None, None) if one else (lo, hi)) or v["datePrecision"] != ("year" if one else "range") or v["dateRating"] != rate or bool(assumed) != ("date-assumed" in b["flags"]): bad.append((t, b["year"], v.get("yearFrom"), v.get("yearTo"), v["dateRating"]))
check("all 18 dates carry their year or range, rating and assumed flag", len(DATES) == 18 and not bad, bad[:5])
k = B["BT-007287"]; check("The Key to Key to Time (Doctor of War) is on Skaro, medium, and is not a stand-in", k["location"] == "Skaro" and k["doctor"] == "Doctor of War" and k["v2"]["placeRating"] == "medium" and k["v2"]["unknownLocationProxy"] is False and k["v2"]["placement"] != "default" and "place-assumed" not in k["flags"] and k["v2"]["locationStatus"] == "researched", (k["location"], k["v2"].get("placement")))
u = B["BT-002770"]["v2"]["dateSource"]; check("Expiry Dating keeps both of the wiki's years in its source", "2160" in u and "2061" in u)
named = [b["v2"]["btId"] for b in B.values() if b["v2"]["btId"] in ("BT-004601", "BT-004602") and b["v2"].get("placeRating") != "none"]
check("a Time War setting with no named place counts as unknown", not named, named)
unk = sum(b["v2"].get("placeRating") in ("none", "unknown") for b in B.values()); standin = sum((b.get("location") or "").startswith("Unknown location") and b["v2"].get("placeRating") not in ("none", "unknown") for b in B.values())
check("ratchet: entries with no real place (rated unknown, plus stand-ins) may not rise above 59", unk + standin <= 59, "%d rated unknown + %d stand-ins" % (unk, standin))
sys.exit(1 if fails else 0)
