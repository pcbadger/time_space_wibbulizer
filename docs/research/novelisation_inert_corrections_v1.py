#!/usr/bin/env python3
"""Compares the inert correction rows of five removed novelisations with the beat that survives (reviewer, PR 132). Nothing is transferred: a novelisation's date is not the TV story's date.
Writes docs/migration/novelisation_inert_corrections_v1.csv. Run from the repo root after a build and after novelisation_survivors_v1.py."""
import csv, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sv = {r["retired legacy beat id"]: r["surviving legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "novelisation_survivors_v1.csv"), encoding="utf-8-sig"))}
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
def get(b, field):
    cur = b
    for k in field.split("."):
        if not isinstance(cur, dict) or k not in cur: return None
        cur = cur[k]
    return cur
out = []
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if r and r[0] in sv:
        bid, field, val = r[0], r[1], r[2]
        try: val = json.loads(val)
        except Exception: pass
        cur = get(B[sv[bid]], field)
        rel = "same" if str(cur) == str(val) else ("survivor has no value" if cur in (None, "") else "different")
        out.append([bid, field, str(val)[:200], sv[bid], str(cur)[:200], rel, "not transferred"])
with open(os.path.join(ROOT, "docs", "migration", "novelisation_inert_corrections_v1.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["retired legacy beat id", "field", "retired novelisation value", "surviving legacy beat id", "surviving beat value", "comparison", "action"]); w.writerows(out)
print(len(out), "rows"); import collections; print(collections.Counter((r[0], r[5]) for r in out))
