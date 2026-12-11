#!/usr/bin/env python3
"""Build data/test.json (First Doctor working dataset) from the accepted research candidate.

Source: exchanges/first_doctor/guide_conformance/conformed_candidate.csv (383 rows, pinned by the
First Doctor research freeze). Nothing is dropped: every row becomes one beat. Values are copied as
they are; no date, location, cast or transit value is changed. Run from anywhere:

    python3 tools/build_test_json.py            # writes data/test.json
    python3 tools/build_test_json.py --check    # exits 1 if data/test.json differs from the CSV

Owner rulings that differ from the candidate are listed in tools/test_json_overrides.csv and applied on top
(each must match the value it replaces). The candidate CSV is never edited.

Conversion rules (see docs/build_guide.md section 6.5):
  * beats are ordered by personal_order (rows without one keep their CSV order, after the numbered rows)
  * flags: a JSON list string ('["novel"]', '[]') or a comma string becomes a list, nothing added or removed
  * transit: legacy ship becomes space and summons becomes scoop (none occur in this dataset); every other value, including blank, is copied as stored
  * plot_scope is kept as `plotScope`; the app uses it to tell variants and non-plot rows apart
  * `friends` and `foes` come from the candidate's friends_proposed / foes_proposed columns (the split the
    research freeze carried from the legacy column); `Solo` is not asserted anywhere, so a withheld Solo is blank
    here and `castStatus` says why. `companions` stays as the legacy column and is not edited
  * every beat carries "series": "1st Doctor" (the dataset it belongs to), because the Soul pilot row
    has doctor "Soul" and would otherwise fall out of the First Doctor filter
"""
import csv, json, sys, os, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "exchanges", "first_doctor", "guide_conformance", "conformed_candidate.csv")
OUT = os.path.join(ROOT, "data", "test.json")
OVERRIDES = os.path.join(ROOT, "tools", "test_json_overrides.csv")


# Transit vocabulary decided in build guide 5.2: "summons" is merged into "scoop" and "ship" is replaced by "space".
# Other values, including blank, are copied unchanged (the blank-transit policy is still open).
TRANSIT_MAP = {"summons": "scoop", "ship": "space"}


def parse_flags(s):
    s = (s or "").strip()
    if not s:
        return []
    if s.startswith("["):
        return [str(x) for x in json.loads(s)]
    return [t.strip() for t in s.split(",") if t.strip()]


def num(s):
    s = (s or "").strip()
    if s == "":
        return None
    f = float(s)
    return int(f) if f.is_integer() else f


def apply_overrides(beats):
    """Apply owner rulings recorded in tools/test_json_overrides.csv (id, field, from, to, authority, date).
    The candidate CSV is never edited; each override must match the value it replaces or the build stops."""
    if not os.path.exists(OVERRIDES):
        return 0
    by_id = {b["id"]: b for b in beats}
    n = 0
    with open(OVERRIDES, encoding="utf-8", newline="") as f:
        for o in csv.DictReader(f):
            b = by_id[o["id"]]
            if str(b.get(o["field"]) or "") != o["from"]:
                raise SystemExit(f"override for {o['id']}.{o['field']}: expected {o['from']!r}, found {b.get(o['field'])!r}")
            b[o["field"]] = o["to"]
            n += 1
    return n


def build():
    with open(SRC, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    numbered = sorted((r for r in rows if r["personal_order"].strip()), key=lambda r: int(float(r["personal_order"])))
    rest = [r for r in rows if not r["personal_order"].strip()]
    beats = []
    for r in numbered + rest:
        b = {
            "id": r["id"],
            "doctor": r["doctor"],
            "series": "1st Doctor",
            "era": r["era"],
            "title": r["title"],
            "location": r["location"],
            "year": num(r["year"]),
            "yearLabel": r["yearLabel"],
            "y": num(r["y"]),
            "transit": TRANSIT_MAP.get(r["transit"], r["transit"]),
            "companions": r["companions"],
            "friends": r["friends_proposed"],
            "foes": r["foes_proposed"],
            "castStatus": r["cast_side_status"],
            "event": r["event"],
            "note": r["note"],
            "category": r["category"],
            "flags": parse_flags(r["flags"]),
            "branchId": r["branchId"] or None,
            "branchFromId": r["branchFromId"] or None,
            "plotScope": r["plot_scope"],
            "personalOrder": num(r["personal_order"]),
            "mainlineOrder": num(r["mainline_order"]),
            "afterTV": r["afterTV"],
            "confidence": r["confidence"],
            "sourceNote": r["sourceNote"],
            "storyId": r["storyId"] or None,
            "parentStoryId": r["parentStoryId"] or None,
            "encounterId": r["encounterId"] or None,
            "encounterType": r["encounterType"] or None,
            "temporalTransition": r["temporalTransition"] or None,
        }
        if r["verification"].strip():
            b["verification"] = json.loads(r["verification"])
        beats.append(b)
    apply_overrides(beats)
    return {
        "doctorIndex": 1,
        "doctor": "1st Doctor",
        "eraRange": "TEST DATASET: First Doctor working candidate (research freeze, not production). "
                    "All beats from conformed_candidate.csv, including variant and non-plot rows.",
        "datasetType": "test",
        "beats": beats,
        "companionBranches": [],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    text = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    if a.check:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print("data/test.json is out of date; run tools/build_test_json.py"); sys.exit(1)
        print("data/test.json is up to date"); return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    d = json.loads(text)
    print(f"wrote {OUT}: {len(d['beats'])} beats")


if __name__ == "__main__":
    main()
