"""Emit a research-only CSV to stdout. Never write to the catalogue."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ("identity", "date", "location", "personal_order", "companions", "friends", "foes", "monsters")
RATINGS = {"unknown", "low", "medium", "high", "disputed"}


def baseline(beat, field):
    if field not in ("date", "location"):
        return "unknown"
    label = (beat.get(field + "Confidence") or "").strip().lower()
    status = ((beat.get("v2") or {}).get(field + "Status") or "").lower()
    flags = set(beat.get("flags") or [])
    weak = ("interpolat", "inferred", "placeholder", "not verified", "lead only",
            "copied from host", "estimate", "low-medium")
    markers = ({"year-placeholder", "year-inferred", "year-interpolated"} if field == "date"
               else {"placeholder-location", "location-inferred"})
    if label == "disputed":
        return label
    if flags & markers or any(term in label or term in status for term in weak):
        return "low"
    return label if label in RATINGS else "unknown"


def generate(root=ROOT):
    data = root / "data"
    records = {}
    for name in json.loads((data / "manifest.json").read_text(encoding="utf8"))["datasets"]:
        for beat in json.loads((data / name).read_text(encoding="utf8"))["beats"]:
            key = beat["id"]
            if not key or key in records or not beat.get("storyId"):
                raise ValueError(f"Missing or duplicate identifier at {key}")
            records[key] = beat
    with (root / "docs/research/confidence_reviews_v1.csv").open(encoding="utf8", newline="") as stream:
        overrides = {}
        for row in csv.DictReader(stream):
            key, field = row["beat_id"], row["field"]
            if (key not in records or field not in FIELDS or row["rating"] not in RATINGS
                    or not row["basis"].strip() or not row["source"].strip()
                    or row["story_id"] != records[key]["storyId"] or (key, field) in overrides):
                raise ValueError(f"Invalid or duplicate review: {key} {field}")
            overrides[key, field] = row["rating"]
    for key, beat in sorted(records.items()):
        ratings = [overrides.get((key, field), baseline(beat, field)) for field in FIELDS]
        yield [key, beat["storyId"], *ratings]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["beat_id", "story_id", *FIELDS])
    writer.writerows(generate())
