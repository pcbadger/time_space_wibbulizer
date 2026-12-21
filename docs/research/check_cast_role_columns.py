"""PR114 a1f86fc4a7e14d35df9fb54b0e9802a49136c916, round 383.
High confidence CSV mapping defect. row() copies scalar role into two fields.
21 monsters and 12 foes lack a matching rating column, 11 friends-only
also rate companions. Example SPL-row316-22 DW-03267 BT-004352 Daleks,
monsters only, previous empty. No judgement on actual presence or allegiance.
Resolve with side-specific columns or one record per side. Preserve source IDs.
Run with cast_decisions_114_v1.csv as argument.
"""
import csv
import sys
from collections import Counter

errors = Counter()
with open(sys.argv[1], encoding="utf-8-sig", newline="") as stream:
    for row in csv.DictReader(stream):
        if row["decision"] != "added":
            continue
        sides = set(row["side(s)"].split("+"))
        for side in ("friends", "companions", "monsters", "foes"):
            value = row.get(side + "_role_confidence", "").strip().lower()
            if side in sides and value in ("", "n/a", "not applicable"):
                errors["missing " + side] += 1
            if side not in sides and value not in ("", "unknown", "n/a", "not applicable"):
                errors["unexpected " + side] += 1
print(dict(errors))
sys.exit(int(bool(errors)))
