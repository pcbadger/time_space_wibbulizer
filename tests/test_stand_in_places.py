#!/usr/bin/env python3
"""The 311 "Unknown location" stand-ins (The Dude, 25 Dec 2026, 07:46). Method: docs/research/stand_in_places_v1.py."""
import collections, csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
A = [b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "stand_in_places_v1.csv"), encoding="utf-8"))); C = collections.Counter(r["outcome"] for r in R)
check("311 entries, each once: 81 placed, 121 with no setting, 109 unknown", len({r["beat id"] for r in R}) == 311 and C == {"placed": 81, "no setting": 121, "still unknown": 109}, dict(C))
bad = [b["v2"]["btId"] for b in A if (b.get("location") or "").startswith("Unknown location") and b["v2"].get("placeRating") not in ("none", "unknown")]
check("an entry that reads 'Unknown location' is always rated unknown", not bad, bad[:5])
bad = [b["v2"]["btId"] for b in A if (b.get("location") or "").startswith("No setting (") != ("no-setting" in (b.get("flags") or []))]
check("'No setting' and the flag no-setting always go together", not bad, bad[:5])
sys.exit(1 if fails else 0)
