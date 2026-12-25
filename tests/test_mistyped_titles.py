#!/usr/bin/env python3
"""Three doubles retired and two titles corrected (The Dude, 25 Dec 2026, 21:19). Method: docs/research/mistyped_titles_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
X = {"BT-005402": "BT-005374", "BT-003226": "BT-003209", "BT-002229": "BT-002485"}
check("the three doubles are retired, IDs reserved, and the real entries remain", all(t not in B and ID[t]["status"].startswith("retired") and k in B for t, k in X.items()))
W = {"BT-005374": "Freedom or Death", "BT-003209": "To Cut a Blade of Grass", "BT-002485": "War of the Words", "BT-005714": "Take a Bow (Tie)"}
check("titles match the wiki pages", all(B[t]["title"] == n for t, n in W.items()), [B[t]["title"] for t in W])
sys.exit(1 if fails else 0)
