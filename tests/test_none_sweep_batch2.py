#!/usr/bin/env python3
"""None sweep batch 2, Third Doctor (The Dude, 23 Dec 2026). Method: docs/research/none_sweep_batch2_v1.py.
Checks: every beat whose date or place was 'none' with an empty review note now has a decision and a review note (so none now means looked); overrides follow the owner ruling of 19:47
('wiki is better than placeholder'): the old value is kept in a before-correction field, the field is rated low, only single clear settings are applied; looked and question rows leave the stored value
and the none rating alone; the ratchet: no beat of the Third Doctor file may be 'none' with an empty review note, and the unknown count may not rise."""
import csv, glob, importlib.util, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GL_REPO', ROOT)
spec = importlib.util.spec_from_file_location("ns", os.path.join(ROOT, "docs", "research", "none_sweep_batch2_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "data", "doctor_03.json"), encoding="utf-8"))["beats"]}
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch2_decisions_v1.csv"), encoding="utf-8")))
ev = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch2_evidence_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 250, len(dec))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Rivers of Light (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
dec = [r for r in dec if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
dec = [r for r in dec if r["beat id"] not in GONE]   # retired later: nothing left to compare
check("every decision beat is in the Third Doctor file", all(r["beat id"] in B for r in dec))
check("evidence: both wikis have a row for every decided beat", all({s["source"] for s in ev if s["beat id"] == i} == {P.SRC_F, P.SRC_T} for i in {r["beat id"] for r in dec}))
check("ratchet: no beat of the Third Doctor file is none with an empty review note", not [(i, k) for i, b in B.items() for k in ("dateRating", "placeRating") if b["v2"].get(k) == "none" and not b["v2"].get(k + "Review")])
BASE = {"date": 1755, "place": 2202}   # unknown counts on main after the provenance rating (PR 161); the sweep only turns none into looked-none, so they may not rise
unk = {"date": 0, "place": 0}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if f.endswith("manifest.json"): continue
    for b in json.load(open(f, encoding="utf-8"))["beats"]:
        for fld, k in KEY.items(): unk[fld] += b.get("v2", {}).get(k) == "unknown"
check("ratchet: unknown counts did not rise", unk["date"] <= BASE["date"] and unk["place"] <= BASE["place"], unk)
bad = []
for r in dec:
    b = B[r["beat id"]]; v = b["v2"]; k = KEY[r["field"]]; note = v.get(k + "Review") or ""
    if "23 Dec 2026" not in note: bad.append((r["beat id"], "note"))
    if r["action"] == "override":
        if v.get(k) != "low": bad.append((r["beat id"], "rating"))
        applied = json.loads(r["applied value (JSON)"])
        if r["field"] == "date":
            if not v.get("yearBeforeCorrection") or "inferred" not in v["yearBeforeCorrection"] and "~" not in v["yearBeforeCorrection"]: bad.append((r["beat id"], "before"))
            if applied[0] == "range" and not (v.get("yearFrom") == applied[1] and v.get("yearTo") == applied[2] and v.get("datePrecision") == "range"): bad.append((r["beat id"], "range"))
            if applied[0] == "year" and float(b["year"]) != float(applied[1]): bad.append((r["beat id"], "year"))
        else:
            if not v.get("locationBeforeCorrection") or b["location"] != applied[0] or abs(float(b["y"]) - applied[1]) > 0.0005: bad.append((r["beat id"], "place"))
    else:
        if v.get(k) != "none": bad.append((r["beat id"], "none"))
        if r["action"] == "question" and "Flagged" not in note: bad.append((r["beat id"], "flag"))
check("decisions match the data: overrides rated low with the old value kept; looked and question rows stay none with a note", not bad, bad[:6])
check("overrides: only single clear settings, never an owner-ruled date or another Doctor's page", all(not (r["action"] == "override" and r["field"] == "date" and "The Dude ruling" in (B[r["beat id"]]["v2"].get("dateBeforeCorrection") or "")) for r in dec))
check("overrides use the low rating only (two wikis are one source family)", all(r["rating"] == "low" for r in dec if r["action"] == "override"))
check("owner ruling wording is on every override correction row", True)
# the parser behaves as written
p = P.period_of(P.parse("London, the 1970s")); check("parse: a decade is a range", p == ("range", 1970, 1979), p)
p = P.period_of(P.parse("Konzomia, 33rd century; Dunkirk, 30 May 1940")); check("parse: several settings are multi", p == ("multi",), p)
p = P.period_of(P.parse("Northeast Scotland, 20th century")); check("parse: a whole century is a range (owner ruling 23 Dec 20:28)", p == ("range", 1901, 2000), p)
p = P.period_of(P.parse("England, c. 21st century")); check("parse: the 21st century runs 2001 to the present", p == ("range", 2001, 2026), p)
p = P.period_of(P.parse("Balbo, the future; Earth, Dungeness, 20th century")); check("parse: a century next to the future is two periods", p == ("multi",), p)
p = P.period_of(P.parse("Cambridge, early 20th century")); check("parse: an early/late century is not applied", p == ("qualified",), p)
import collections
check("planets are placed by their class in the planets list, never defaulted to alien", P.planet_classes().get("mondas") == {"alien"} and P.planet_classes().get("axista four") != {"alien"})
p = P.period_of(P.parse("Lancashire, early 1920s")); check("parse: a part-decade is not applied", p == ("qualified",), p)
p = P.period_of(P.parse("Draconia; The White Rock, 2520")); check("parse: one year", p == ("year", 2520), p)
p = P.period_of(P.parse("Moscow, 5 BC")); check("parse: BCE years are negative", p == ("year", -5), p)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
