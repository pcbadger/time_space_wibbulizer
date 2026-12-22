#!/usr/bin/env python3
"""Legacy confidence labels -> v2 date and place ratings (The Dude and Chas, 22 Dec 2026). Mapping table: docs/eyespider_combined_list/confidence_map_v1.csv; code: scripts/confidence_map_v1.py.
Every beat has a v2.dateRating and v2.placeRating that equals the table applied to its legacy label; legacy labels are untouched; an owner ruling is never 'none';
explicit v2 ratings (including 'none' and 'unknown') are kept; a label with no row is reported; a migrated value says it was migrated and is not a fresh lookup."""
import glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("confidence_map_v1", os.path.join(ROOT, "scripts", "confidence_map_v1.py")); cm = importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
T = cm.load_map()
beats = []
for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    if f.endswith("manifest.json"): continue
    beats += json.load(open(f, encoding="utf-8"))["beats"]
LV = set(cm.LEVELS)
bad = [b["id"] for b in beats if (b.get("v2") or {}).get("dateRating") not in LV or (b.get("v2") or {}).get("placeRating") not in LV]
check("every beat has a date rating and a place rating on the scale", not bad, bad[:5])
for f, (lab, st, rk, bk) in cm.FIELDS.items():
    wrong = []; nobasis = []; unmapped = []
    for b in beats:
        v = b["v2"]; exp = cm.derive(T, f, b.get(lab), v.get(st))
        if exp is None: unmapped.append((b["id"], b.get(lab))); continue
        if v[rk] != exp: wrong.append((b["id"], b.get(lab), v[rk], exp))
        if "not a fresh lookup" not in str(v.get(bk) or "") or lab not in v[bk]: nobasis.append(b["id"])
    check("%s: every legacy label has a row in the table" % f, not unmapped, unmapped[:5])
    check("%s: each rating equals the table applied to the beat's legacy label and status" % f, not wrong, wrong[:5])
    check("%s: each migrated rating records that it was migrated, not looked up afresh" % f, not nobasis, nobasis[:5])
# owner rulings are never none (The Dude, 22 Dec 2026 10:27)
for f, (lab, st, rk, bk) in cm.FIELDS.items():
    rul = [b for b in beats if b.get(lab) == "ruling"]
    check("%s: %d owner rulings, none rated below medium" % (f, len(rul)), rul and all(b["v2"][rk] in ("medium", "high") for b in rul))
    for status in ("", "interpolated", "inferred", "sourced", "pass 2: fan wiki"):
        check("%s: derive(ruling, %r) is medium or high" % (f, status), cm.derive(T, f, "ruling", status) in ("medium", "high"))
# AHistory: only the beat-level placement is high; the story-level label is medium
check("date: AHistory (beat-level) high, AHistory (story-level) medium", cm.derive(T, "date", "AHistory", "sourced") == "high" and cm.derive(T, "date", "AHistory (story-level, not scene-verified)", "existing") == "medium")
# our own unsupported estimates are none; unassessed or contradictory values are unknown
check("interpolated, inferred, placeholder dates are none", all(cm.derive(T, "date", l, "x") == "none" for l in ("interpolated", "inferred", "placeholder")))
check("inferred place is none", cm.derive(T, "place", "inferred", "inferred") == "none")
check("unrated, unknown and blank are unknown (they go to the review)", all(cm.derive(T, f, l, "existing") == "unknown" for f in ("date", "place") for l in ("unrated", "unknown", None, "")))
check("confident + interpolated is contradictory, so unknown; confident + sourced is high", cm.derive(T, "date", "confident", "interpolated") == "unknown" and cm.derive(T, "date", "confident", "sourced") == "high")
check("low-medium maps to low", cm.derive(T, "place", "low-medium", "existing") == "low")
# migrate(): legacy labels untouched, explicit ratings kept, unmapped reported
syn = [{"id": "A", "dateConfidence": "interpolated", "locationConfidence": "ruling", "v2": {"dateStatus": "interpolated", "locationStatus": "inferred"}},
       {"id": "B", "dateConfidence": "high", "locationConfidence": "high", "v2": {"dateRating": "none", "placeRating": "unknown"}},
       {"id": "C", "dateConfidence": "some new label", "locationConfidence": "medium", "v2": {}}]
before = [(b["dateConfidence"], b["locationConfidence"]) for b in syn]
counts, unmapped, kept = cm.migrate(syn, T)
check("migrate leaves the legacy labels unchanged", before == [(b["dateConfidence"], b["locationConfidence"]) for b in syn])
check("migrate derives none for interpolated and medium for a ruling", syn[0]["v2"]["dateRating"] == "none" and syn[0]["v2"]["placeRating"] == "medium")
check("migrate keeps an explicit none and an explicit unknown", syn[1]["v2"]["dateRating"] == "none" and syn[1]["v2"]["placeRating"] == "unknown" and kept == {"date": 1, "place": 1} and "dateRatingBasis" not in syn[1]["v2"])
check("migrate reports an unmapped label and does not guess", unmapped == [("C", "date", "some new label", None)] and "dateRating" not in syn[2]["v2"])
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
