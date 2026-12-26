#!/usr/bin/env python3
"""None sweep batch 6, Seventh Doctor (The Dude, 23 Dec 2026). Method: docs/research/none_sweep_batch6_v1.py.
Checks: every decision is on file and matches the data; a placeholder value is replaced only where the wiki gives it unambiguously (owner ruling 19:47, rated low); disagreements stay none;
nothing is above low; a "none" rating on the Seventh Doctor file never again has an empty review note (ratchet: none means looked)."""
import csv, json, os, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("ns6", os.path.join(ROOT, "docs", "research", "none_sweep_batch6_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["id"]: b for b in json.load(open(os.path.join(ROOT, "data", "doctor_07.json"), encoding="utf-8"))["beats"]}
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch6_decisions_v1.csv"), encoding="utf-8")))
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 300, len(dec))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
dec = [r for r in dec if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
dec = [r for r in dec if r["beat id"] not in GONE]   # retired later: nothing left to compare
KEY = {"date": "dateRating", "place": "placeRating"}
live = [r for r in dec if r["beat id"] in B]
check("every decision names a beat in the file", len(live) == len(dec), len(dec) - len(live))
rated = [r for r in live if r["rating"]]
bad = [(r["beat id"], r["field"]) for r in rated if B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"] or not str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review", "")).startswith("23 Dec 2026: looked at")]
check("each rating and its 'looked at' review note are in the data", not bad, bad[:5])
check("nothing is rated above low, and a flagged disagreement is none", all(r["rating"] in ("none", "low") for r in rated) and all(r["rating"] == "none" for r in rated if r["flag"]))
ap = [r for r in live if r["action"].startswith("apply:")]
bad = [r["beat id"] for r in ap if "v2.yearBeforeCorrection" not in B[r["beat id"]]["v2"] and not B[r["beat id"]]["v2"].get("yearBeforeCorrection")]
check("each replaced year keeps the interpolated value in yearBeforeCorrection", len(ap) >= 5 and not bad, (len(ap), bad[:3]))
bad = [r["beat id"] for r in ap if "placeholder" in B[r["beat id"]]["yearLabel"] or "inferred" in B[r["beat id"]]["yearLabel"]]
check("a replaced year no longer carries the placeholder label", not bad, bad[:3])
pl = [r for r in live if r["action"].startswith("place:")]
bad = [r["beat id"] for r in pl if B[r["beat id"]]["location"].startswith("Unknown location") or not B[r["beat id"]]["v2"].get("locationBeforeCorrection")]
check("each replaced place keeps the Vortex placeholder in locationBeforeCorrection", len(pl) >= 10 and not bad, (len(pl), bad[:3]))
nonapp = [r for r in live if r["field"] == "date" and not r["action"] and r["rating"] == "none"]
bad = [r["beat id"] for r in nonapp if B[r["beat id"]].get("yearLabel", "") != r["stored value (unchanged unless applied)"] and not B[r["beat id"]]["yearLabel"].startswith(r["stored value (unchanged unless applied)"][:60])]
check("a date left at none keeps its stored label", not bad, bad[:3])
# ratchet: none means looked
BASE = {"date": 0, "place": 0}   # none sweep batch 6: every date and place none on the Seventh Doctor file now has a review note
nb = {"date": sum(1 for b in B.values() if b["v2"].get("dateRating") == "none" and not b["v2"].get("dateRatingReview")), "place": sum(1 for b in B.values() if b["v2"].get("placeRating") == "none" and not b["v2"].get("placeRatingReview"))}
check("ratchet: no none rating on the Seventh Doctor file is without a review note", nb["date"] <= BASE["date"] and nb["place"] <= BASE["place"], nb)
ev = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "none_sweep_batch6_evidence_v1.csv"), encoding="utf-8")))
check("both wikis are on file for the stories read", {r["source"][:6] for r in ev} >= {"Tardis", "TARDIS"} and len(ev) > 300, len(ev))
print("RESULT: " + ("PASS" if not fails else "FAIL %d" % len(fails)))
raise SystemExit(1 if fails else 0)
