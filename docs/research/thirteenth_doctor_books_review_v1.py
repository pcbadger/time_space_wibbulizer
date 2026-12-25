"""Chas's round 73 check, applied 25 Dec 2026: the two scenes added to At Childhood's End carry the book as their date source, not the split's default. Run once from the repo root, after thirteenth_doctor_books_v1.py."""
import csv, json
TAG = "Guide places (The Dude, 25 Dec 2026, 21:07)"
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f:
    for i, s in (("SPL-NOV-13-NSA05-2", "sourced"), ("SPL-NOV-13-NSA05-3", "interpolated")):
        csv.writer(f, lineterminator="\n").writerows([[i, "v2.dateStatus", json.dumps(s), TAG], [i, "v2.dateOffsetDerived", "false", TAG]])
