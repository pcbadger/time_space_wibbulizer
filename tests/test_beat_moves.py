#!/usr/bin/env python3
"""Owner-directed placements (docs/eyespider_combined_list/beat_moves_v1.csv): each listed beat sits immediately before or after its host beat in the same Doctor file.
The Tourist sits immediately before Press Play (The Dude, 21 Dec 2026 21:19)."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
files = {f: [b["id"] for b in json.load(open(f, encoding="utf-8"))["beats"]] for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json"))}
where = {i: (f, n) for f, ids in files.items() for n, i in enumerate(ids)}
rows = list(csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_moves_v1.csv"), encoding="utf-8-sig")))
check("there is at least one move", len(rows) >= 1)
for r in rows:
    b, h = r["beat id"], r["host beat id"]
    ok = b in where and h in where and where[b][0] == where[h][0] and where[b][1] == where[h][1] + (1 if r["side"] == "after" else -1)
    check("%s sits %s %s" % (b, r["side"], h), ok)
check("The Tourist is a Thirteenth Doctor beat, immediately before Press Play", where["V2-FUGITI-0016"][1] + 1 == where["NOV-13-LD02a"][1])
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
