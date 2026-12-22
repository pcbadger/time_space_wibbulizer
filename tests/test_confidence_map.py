#!/usr/bin/env python3
"""Legacy confidence labels -> v2 date and place ratings (The Dude and Chas, 22 Dec 2026). Mapping table: docs/eyespider_combined_list/confidence_map_v1.csv; code: exchanges/all_doctors_first_pass/eyespider/scripts/confidence_map_v1.py.
Every beat has a v2.dateRating and v2.placeRating that equals the table applied to its legacy label; legacy labels are untouched; an owner ruling is never 'none';
explicit v2 ratings (including 'none' and 'unknown') are kept; a label with no row is reported; a migrated value says it was migrated and is not a fresh lookup."""
import glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("confidence_map_v1", os.path.join(ROOT, "exchanges", "all_doctors_first_pass", "eyespider", "scripts", "confidence_map_v1.py")); cm = importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
T = cm.load_map()
beats = []
for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    if f.endswith("manifest.json"): continue
    beats += json.load(open(f, encoding="utf-8"))["beats"]
LV = set(cm.LEVELS)
bad = [b["id"] for b in beats if (b.get("v2") or {}).get("dateRating") not in LV or (b.get("v2") or {}).get("placeRating") not in LV]
check("every beat has a date rating and a place rating on the scale", not bad, bad[:5])
for f, (lab, st, rk, bk) in cm.FIELDS.items():
    wrong = []; stale = []; unmapped = []; explicit = 0
    for b in beats:
        v = b["v2"]
        if v.get(bk):   # a migrated value: the table gives it, and its note names the label it came from and says it is not a fresh lookup
            exp = cm.derive(T, f, b.get(lab), v.get(st))
            if exp is None: unmapped.append((b["id"], b.get(lab))); continue
            if v[rk] != exp: wrong.append((b["id"], b.get(lab), v[rk], exp))
            if "not a fresh lookup" not in v[bk] or lab not in v[bk]: stale.append(b["id"])
        else: explicit += 1   # an explicit rating (editor or correction row): any level on the scale, no migration note, and no mapping is applied (its legacy label or status may have been updated since)
    check("%s: every migrated beat's legacy label has a row in the table" % f, not unmapped, unmapped[:5])
    check("%s: each migrated rating equals the table applied to the beat's legacy label and status" % f, not wrong, wrong[:5])
    check("%s: each migration note names its label and says it is not a fresh lookup" % f, not stale, stale[:5])
    print("      %s: %d explicit (not migrated) ratings" % (f, explicit))
# owner rulings are never none when migrated (The Dude, 22 Dec 2026 10:27); an explicit rating set later by The Dude himself is not a migration and may be any level (Tales of the TARDIS date none, 22 Dec 2026 14:08)
for f, (lab, st, rk, bk) in cm.FIELDS.items():
    rul = [b for b in beats if b.get(lab) == "ruling"]
    check("%s: %d owner rulings, none rated below medium" % (f, len(rul)), rul and all(b["v2"][rk] in ("medium", "high") or not b["v2"].get(bk) for b in rul))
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
stale = [{"id": "S", "dateConfidence": "interpolated", "locationConfidence": "inferred", "v2": {"dateRating": "high", "dateRatingBasis": "migrated from legacy dateConfidence \'interpolated\'", "placeRating": "none", "placeRatingBasis": "old note"}}]
cm.migrate(stale, T)
check("migrate drops a stale migration note when the rating has been set explicitly", "dateRatingBasis" not in stale[0]["v2"] and "placeRatingBasis" not in stale[0]["v2"] and stale[0]["v2"]["dateRating"] == "high")
check("migrate reports an unmapped label and does not guess", unmapped == [("C", "date", "some new label", None)] and "dateRating" not in syn[2]["v2"])
# a real build on a temporary copy, with correction rows that set explicit ratings (none and unknown included)
import csv, shutil, subprocess, tempfile
A = next(b["id"] for b in beats if b.get("dateConfidence") == "unrated" and b.get("locationConfidence") == "unrated")
B = next(b["id"] for b in beats if b.get("dateConfidence") == "interpolated" and b.get("locationConfidence") == "inferred")
C = next(b["id"] for b in beats if b.get("dateConfidence") == "high" and b.get("locationConfidence") == "high")
rows = [(A, "v2.dateRating", "high"), (A, "v2.placeRating", "none"), (B, "v2.dateRating", "unknown"), (B, "v2.placeRating", "medium"), (C, "v2.dateRating", "none")]
tmp = tempfile.mkdtemp()
try:
    shutil.rmtree(tmp); shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", "node_modules", "*.pkl", "__pycache__"))
    with open(os.path.join(tmp, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        for i, fld, val in rows: w.writerow([i, fld, json.dumps(val), "test: explicit rating through the build"])
    r = subprocess.run([sys.executable, "-I", os.path.join(tmp, "exchanges", "all_doctors_first_pass", "eyespider", "scripts", "build_v2.py")], capture_output=True, text=True, env=dict(os.environ, GL_REPO=tmp), cwd=tmp, timeout=240)
    check("the build with explicit rating rows succeeds", r.returncode == 0, (r.stderr or "")[-200:])
    nb = {}; old = {b["id"]: b for b in beats}
    for f in glob.glob(os.path.join(tmp, "data", "*.json")):
        if not f.endswith("manifest.json"):
            for b in json.load(open(f, encoding="utf-8"))["beats"]: nb[b["id"]] = b
    for i, fld, val in rows:
        v = nb[i]["v2"]; k = fld[3:]
        check("%s %s = %s is kept by the build, with no migration note" % (i, k, val), v.get(k) == val and (k + "Basis") not in v, str((v.get(k), v.get(k + "Basis"))))
    check("the other field of an overridden beat is still migrated, with its note", nb[C]["v2"]["placeRating"] == "high" and "placeRatingBasis" in nb[C]["v2"] and nb[B]["v2"]["placeRating"] == "medium")
    check("explicit overrides leave the legacy labels untouched", all((nb[i].get("dateConfidence"), nb[i].get("locationConfidence")) == next((b.get("dateConfidence"), b.get("locationConfidence")) for b in beats if b["id"] == i) for i in (A, B, C)))
    changed = [i for i, b in nb.items() if i not in (A, B, C) and any(b["v2"].get(k) != old[i]["v2"].get(k) for k in ("dateRating", "dateRatingBasis", "placeRating", "placeRatingBasis"))]
    check("every other beat keeps its rating and note from before (migrated stays migrated, an existing explicit rating stays explicit)", not changed, changed[:5])
finally: shutil.rmtree(tmp, ignore_errors=True)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
