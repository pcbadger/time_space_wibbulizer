#!/usr/bin/env python3
"""The 311 "Unknown location" stand-ins (The Dude, 25 Dec 2026, 07:46). Method: docs/research/stand_in_places_v1.py."""
import collections, csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
A = [b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "stand_in_places_v1.csv"), encoding="utf-8"))); C = collections.Counter(r["outcome"] for r in R)
check("311 entries, each once: 142 placed, 89 with no setting, 80 unknown", len({r["beat id"] for r in R}) == 311 and C == {'no setting': 89, 'still unknown': 80, 'placed': 142}, dict(C))
bad = [b["v2"]["btId"] for b in A if (b.get("location") or "").startswith("Unknown location") and b["v2"].get("placeRating") not in ("none", "unknown")]
check("an entry that reads 'Unknown location' is always rated unknown", not bad, bad[:5])
bad = [b["v2"]["btId"] for b in A if (b.get("location") or "").startswith("No setting (") != ("no-setting" in (b.get("flags") or []))]
check("'No setting' and the flag no-setting always go together", not bad, bad[:5])
B = {b["v2"]["btId"]: b for b in A}
bad = [r["beat id"] for r in R if r["outcome"] == "no setting" and (not r["why"] or "by type" in r["why"] or ("wiki" not in r["why"] and not r["why"].startswith("the strip itself")))]
check("every no-setting entry names its evidence", not bad, bad[:5])
want = {"placed": lambda b, r: b["location"] == r["place"] and b["v2"]["placeRating"] == r["rating"], "no setting": lambda b, r: b["location"] == r["place"], "still unknown": lambda b, r: b["v2"]["placeRating"] in ("none", "unknown")}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
DROP = {r["beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "dropped_new_beats_v1.csv"), encoding="utf-8-sig"))}
RETIRED = {t for t, r in ID.items() if r["status"].startswith("retired") and r["legacy beat id"] in DROP}   # retired in the registry, with the reason on file
bad = [r["beat id"] for r in R if (r["beat id"] not in B and r["beat id"] not in RETIRED) or (r["beat id"] in B and not want[r["outcome"]](B[r["beat id"]], r))]
check("every row matches the data or is a recorded retirement", not bad, bad[:5])
bad = [r["beat id"] for r in R if r["beat id"] in B and r["outcome"] in ("placed", "no setting") and (B[r["beat id"]]["v2"].get("unknownLocationProxy") or B[r["beat id"]]["v2"].get("placeRating") not in ("low", "medium"))]
check("placed and no-setting entries are rated and never marked as stand-ins", not bad, bad[:5])
bad = [r["beat id"] for r in R if r["beat id"] in B and r["outcome"] == "still unknown" and ("no-setting" in B[r["beat id"]]["flags"] or "place-assumed" in B[r["beat id"]]["flags"])]
check("unknown entries carry neither the no-setting nor the assumed flag", not bad, bad[:5])
bad = [b["v2"]["btId"] for b in A if "place not named" in (b.get("location") or "") and not b["location"].startswith("Earth") and b["v2"].get("placeRating") not in ("none", "unknown")]
check("a setting with no named place is rated unknown (Earth alone is a place, rated low)", not bad, bad[:5])
sys.exit(1 if fails else 0)
