#!/usr/bin/env python3
"""Dates that are there only to plot a story (The Dude, 25 Dec 2026, 09:45). Method: docs/research/plotting_dates_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "plotting_dates_v1.csv"), encoding="utf-8")))
bad = [r["beat id"] for r in R if r["beat id"] not in B or B[r["beat id"]]["year"] != float(r["year"])]
check("63 entries on file, every year unchanged", len(R) == 63 and not bad, bad[:5])
bad = [t for t, b in B.items() if "plotting placeholder" in (b.get("yearLabel") or "") and (b["v2"].get("dateRating") not in ("low", "none", "unknown") or b.get("dateConfidence") != "low" or "date-assumed" not in b["flags"] or "assumed" not in b["v2"].get("dateRatingReview", ""))]
check("no date labelled a plotting placeholder is rated above low or left unmarked", not bad, bad[:5])
sys.exit(1 if fails else 0)
