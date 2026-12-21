"""Research check for DW-01266. Run from repo root against a candidate build."""
import json
from pathlib import Path


def check(beats):
    rows = [b for b in beats if b.get("storyId") == "DW-01266"]
    if not rows:
        raise AssertionError("Missing Hell Planet story")
    issues = []
    for beat in rows:
        # Flag known conflicting coordinates only. The 70 Myr interval
        # is relative, so any replacement still needs a source review.
        if beat["year"] in (2751, -8420):
            issues.append((beat["id"], "legacy interpolated year"))
        if beat["v2"].get("unknownLocationProxy"):
            issues.append((beat["id"], "unresolved display proxy"))
    if issues:
        raise AssertionError(issues)


if __name__ == "__main__":
    check(json.loads(Path("data/doctor_04.json").read_text(encoding="utf-8"))["beats"])
