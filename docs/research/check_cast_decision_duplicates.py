"""Research ledger for PR 114 bcdbd65c1f5fc2977965f0efd51c91bfa5dc9956.
High confidence in exact CSV duplication, cause unknown without input lineage.
267 decisions, 233 distinct. 16 added repeats and 18 held repeats.
Examples AUD-1-009a Ace and row744 Bernice Summerfield. No inference
about story identity or cast. Preserve raw inputs and assign source IDs.
Run with the PR 114 docs/research directory as argument after generating.
"""
import csv
from collections import Counter
from pathlib import Path
import sys


def duplicates(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        counts = Counter(map(tuple, rows))
    return sum(n - 1 for n in counts.values())


if __name__ == "__main__":
    root = Path(sys.argv[1])
    failures = {name: duplicates(root / name) for name in
                ("cast_decisions_114_v1.csv", "cast_candidates_held_v1.csv")}
    print(failures)
    sys.exit(int(any(failures.values())))
