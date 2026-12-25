#!/usr/bin/env python3
"""Dates that are there only to plot a story (The Dude, 25 Dec 2026, 09:45). Method: docs/research/plotting_dates_v1.py."""
import csv, glob, hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "plotting_dates_v1.csv"), encoding="utf-8")))
K = [r for r in R if r["result"] == "low, assumed"]
check("63 different entries on file: 62 kept as plotting dates, 1 moved by The Dude", len(R) == 63 and len({r["beat id"] for r in R}) == 63 and len(K) == 62)
sha = hashlib.sha256("\n".join(sorted("|".join((r["beat id"], r["year"], r["label"], r["y"], r["year from"], r["year to"], r["date source"])) for r in R)).encode()).hexdigest()[:16]
check("the baseline taken from main is untouched", sha == "785a53b3dfd172eb", sha)
MOVED = {"BT-002531", "BT-003327"}   # placed from their own stories since (tests/test_same_title_mixups.py); the dates stay
bad = [r["beat id"] for r in K if (lambda b: b["year"] != float(r["year"]) or b["yearLabel"] != r["label"] or (b["y"] != float(r["y"]) and r["beat id"] not in MOVED) or str(b["v2"].get("yearFrom") or "") != r["year from"] or str(b["v2"].get("yearTo") or "") != r["year to"] or (b["v2"].get("dateSource") or "") != r["date source"])(B[r["beat id"]])]
check("year, label, range, plot position and source are unchanged", not bad, bad[:5])
bad = [r["beat id"] for r in K if (lambda b: b["v2"]["dateRating"] != "low" or b["dateConfidence"] != "low" or "date-assumed" not in b["flags"] or "year-placeholder" in b["flags"] or "assumed, not evidence" not in b["v2"]["dateRatingReview"])(B[r["beat id"]])]
check("each is low, marked assumed and no longer flagged as a placeholder", not bad, bad[:5])
WAY = {"from the previous story": "date of the previous story", "from the next story": "date of the next story", "between two neighbouring stories": "interpolated between"}
bad = [r["beat id"] for r in K if [k for k, v in WAY.items() if v in r["label"]] != [r["date taken"]] or r["date taken"] not in B[r["beat id"]]["v2"]["dateRatingReview"]]
check("where each year was borrowed from matches its original label", not bad, bad[:5])
d = B["BT-005625"]; check("Death of the Doctor, the 2010 story, sits with its own entry; the promotional video does not move", (d["year"], d["y"], d["v2"]["dateRating"]) == (B["BT-006885"]["year"], B["BT-006885"]["y"], "medium") and B["BT-005626"]["year"] == 1981.12)
bad = [t for t, b in B.items() if "plotting placeholder" in (b.get("yearLabel") or "") and (b["v2"].get("dateRating") not in ("low", "none", "unknown") or b.get("dateConfidence") != "low" or "date-assumed" not in b["flags"] or "assumed" not in b["v2"].get("dateRatingReview", ""))]
check("no date labelled a plotting placeholder is rated above low or left unmarked", not bad, bad[:5])
sys.exit(1 if fails else 0)
