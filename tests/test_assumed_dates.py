#!/usr/bin/env python3
"""Assumed dates and places (The Dude, 24 Dec 2026, 09:33 and 09:57): docs/research/assumed_dates_v1.csv and its script. Every assumed date is low, flagged, inside its range, and never touches a parked beat or a date with a source."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + ("" if ok else "  %s" % (d,)))
    if not ok: fails.append(n)
_raw = [b["id"] for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
check("beat IDs are unique before any lookup is built", len(_raw) == len(set(_raw)))
B = {b["id"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = [r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "assumed_dates_v1.csv"), encoding="utf-8"))]
last = {}
RETIRED = {r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3 and r[1] in ("year", "v2.dateRating"): last[r[0], r[1]] = r[3]
TAG = "Assumed date (The Dude, 24 Dec"
gone = [r["beat id"] for r in R if r["beat id"] not in B and r["beat id"] not in RETIRED]
later = {r["beat id"] for r in R if r["beat id"] in B and not last.get((r["beat id"], "v2.dateRating"), "").startswith(TAG)}   # a later, better date replaces an assumed one
lost = [r["beat id"] for r in R if r["beat id"] in B and (r["beat id"], "v2.dateRating") not in last]
check("every assumed date has its correction on file", not lost, lost[:5])
live = [r for r in R if r["beat id"] in B and r["beat id"] not in later]
check("all 2,162 assumed dates are accounted for: in the data, superseded or explicitly retired", len(R) == 2162 and len({r["beat id"] for r in R}) == 2162 and not gone, gone[:5])
bad = [r["beat id"] for r in R if r["rating before"] not in ("none", "unknown")]
check("no sourced date was touched: every one was rated none or unknown before", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["plot"] == "keep" and (abs(B[r["beat id"]]["year"] - float(r["year before"])) > 1e-9 or last.get((r["beat id"], "year"), "").startswith(TAG))]
check("a kept year is numerically unchanged", not bad, bad[:5])
bad = [r["beat id"] for r in live if B[r["beat id"]]["v2"].get("dateRating") != "low" or "date-assumed" not in B[r["beat id"]]["flags"] or "reasoned date" not in B[r["beat id"]]["v2"]["dateRatingReview"]]
check("every assumed date is rated low, flagged date-assumed and says it is reasoned", not bad, bad[:5])
bad = [r["beat id"] for r in live if not int(r["year from"]) <= B[r["beat id"]]["year"] <= int(r["year to"])]
check("every assumed date plots inside its range", not bad, bad[:5])
W = {"alien": 1000, "vortex": 2000, "gal": 200, "human": 300, "solar": 150, "earth-present": 4}
bad = [r["beat id"] for r in R if r["rule"] in W and int(r["year to"]) - int(r["year from"]) != W[r["rule"]] and int(r["year from"]) != 1]
check("each rule uses its ruled width (present-day Earth plus or minus 2)", not bad, bad[:5])
bad = [r["beat id"] for r in live if r["plot"] == "keep" and B[r["beat id"]]["yearLabel"] != r["value before"] and r["beat id"] not in ("COM-3-TVA07", "ANN-78-01", "SS-6-BATB", "SS-10-12DOC")]   # four labels cited another story: the title wins (The Dude, 16:23)
check("a real stored year keeps its label", not bad, bad[:5])
check("no parked beat has an assumed date", not [r for r in live if B[r["beat id"]]["v2"].get("parked")])
P = [r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "assumed_places_v1.csv"), encoding="utf-8")) if r["beat id"] in B and "24 Dec 2026" in str(B[r["beat id"]]["v2"].get("locationSource")) and B[r["beat id"]]["location"] == r["place"] and r["beat id"] not in ("CM33-0003", "CM33-0012", "CM01-0422")]   # Time War, place not named: rated unknown on 25 Dec 2026
check("assumed places are on file (426; the stand-ins that read Unknown location were replaced or withdrawn on 25 Dec 2026)", len(P) == 148, len(P))
bad = [r["beat id"] for r in P if B[r["beat id"]]["v2"].get("placeRating") != "low" or ("place-assumed" in (B[r["beat id"]].get("flags") or [])) != (r["assumed flag"] == "yes")]
check("every assumed place is low, and flagged place-assumed unless a source or ruling gives it", not bad, bad[:5])
bad = [r["beat id"] for r in P if r["band"] and int(r["band"]) >= 0 and int(B[r["beat id"]]["y"] // 1) != int(r["band"])]
check("every assumed place plots in its band", not bad, bad[:5])
bad = [r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "untelevised_category_v1.csv"), encoding="utf-8")) if r["beat id"] in B and (B[r["beat id"]]["category"] != "untelevised" or "untelevised" not in B[r["beat id"]]["flags"])]
check("guides, letters and poems are in untelevised adventures", not bad, bad[:5])
bad = [r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "research", "reference_works_v1.csv"), encoding="utf-8")) if r["beat id"] in B and "reference" not in (B[r["beat id"]].get("flags") or [])]
check("reference works carry the flag reference", not bad, bad[:5])
check("no comic uses the bare stand-in 'Outer solar system' (one beat is an owner ruling)", [b["id"] for b in B.values() if b["location"] == "Outer solar system"] == ["V2-METACR-0004"])
S = [b for b in B.values() if str(b["v2"].get("notes")).startswith("One beat per setting (The Dude, 24 Dec 2026)")]
bad = [b["id"] for b in S if any(b.get(k) for k in ("friends", "companions", "monsters", "foes")) and not (b["v2"].get("castRating") == "low" and str(b["v2"].get("castSource")).startswith("INFERRED"))]
check("cast carried onto the split beats is labelled INFERRED and low, never inherited as checked", len(S) == 344 and not bad, (len(S), bad[:5]))
ids = {x["legacy beat id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
bad = [b["id"] for b in S if ids.get(b["id"], {}).get("beat id") != b["v2"]["btId"] or not ids[b["id"]]["status"].startswith("active")]
check("split beats have unique BT IDs that match the registry", not bad and len({b["v2"]["btId"] for b in B.values()}) == len(B), bad[:5])
DROP = {"V2-FIFTHD-0206": "BT-002768", "V2-EIGHTH-0054": "BT-002917", "V2-EIGHTH-0172": "BT-001128", "V2-EIGHTH-0212": "BT-003888"}
why = {r["beat id"]: r["reason"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
bts = {b["v2"]["btId"] for b in B.values()}
check("the four wrong-Doctor copies stay retired in the registry and name the surviving beat", all(i not in B and ids[i]["status"].startswith("retired") and k in why[i] and k in bts for i, k in DROP.items()))
F0 = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "drafted_places_v1.csv"), encoding="utf-8")))
F = [r for r in F0 if r["beat id"] not in RETIRED and not (r["beat id"] in B and B[r["beat id"]]["v2"].get("mentionedIn")) and r["beat id"] != "V2-SECOND-0009"]   # Venusian Sunset has been read since (tests/test_perfect_timing.py); retired, or since recorded as an unseen event
bad = [r["beat id"] for r in F if r["beat id"] not in B or B[r["beat id"]]["v2"].get("placeRating") != "low" or B[r["beat id"]]["location"] != r["place"] or (int(r["band"]) >= 0 and int(B[r["beat id"]]["y"] // 1) != int(r["band"])) or ("place-assumed" in B[r["beat id"]]["flags"]) != (r["rule"] != "ruled")]
check("the 127 places for cameos and real stories are in the data, low, flagged and in their band", len(F0) == 127 and len(F) == 116 and not bad, (len(F), bad[:5]))
AD = {r["beat id"]: r for r in R}
bad = [r["beat id"] for r in F if r["year from"] and r["beat id"] != "V2-FOURTH-0586" and (r["beat id"] not in AD and "date-assumed" not in B[r["beat id"]]["flags"] or not float(r["year from"]) <= B[r["beat id"]]["year"] <= float(r["year to"]))]
check("only assumed dates follow a new place, and they plot in their range", not bad, bad[:5])   # Beige Planet Mars is now dated from the novel (tests/test_same_title_mixups.py)
A = {k: sum(k in (b.get("flags") or []) for b in B.values()) for k in ("date-assumed", "place-assumed")}
print("COVERAGE: %d beats; dates unresolved %d, assumed %d; places unresolved %d, assumed %d (assumed is a reasoned low, not evidence)" % (len(B), sum(b["v2"].get("dateRating") in ("none", "unknown") for b in B.values()), A["date-assumed"], sum(b["v2"].get("placeRating") in ("none", "unknown") for b in B.values()), A["place-assumed"]))
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
