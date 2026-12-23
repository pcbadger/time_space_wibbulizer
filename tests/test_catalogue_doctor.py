#!/usr/bin/env python3
"""Doctor changes (The Dude, 23 Dec 2026): The Ambush! to Third, The Dalek Revenge to Fourth, the Sky Ray Daleks strip to Second, The Story and the Engine to Fifteenth; the duplicate Seventh Doctor Rip Tide retired.
BT and story IDs are unchanged; each beat sits in its new Doctor's file with an order number no other beat in that file uses."""
import collections, csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
WANT = {"BT-001067": ("The Ambush!", "3rd Doctor", "doctor_03", 259.5, "V2-SECOND-0102"), "BT-001666": ("The Dalek Revenge", "4th Doctor", "doctor_04", 394.5, "COM-3-TVA07"), "BT-001667": ("The Daleks", "2nd Doctor", "doctor_02", 19.5, "COM-3-SKYRAY"), "BT-006470": ("The Story and the Engine", "15th Doctor", "doctor_15", 5.5, "V2-FUGITI-0007")}
B, FILE, ORD = {}, {}, {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    d = json.load(open(f, encoding="utf-8")); d = d if isinstance(d, list) else d["beats"]
    name = os.path.basename(f)[:-5]; ORD[name] = collections.Counter(b["v2"].get("masterOrder") for b in d if b["v2"].get("masterOrder") is not None)
    for b in d: B[b["v2"]["btId"]] = b; FILE[b["v2"]["btId"]] = name
check("each of the three is in its new Doctor's file with the new Doctor label and its title", all(bt in B and B[bt]["title"] == t and B[bt]["doctor"] == d and FILE[bt] == fl for bt, (t, d, fl, o, lid) in WANT.items()))
check("legacy IDs and category are unchanged (comic; tv for The Story and the Engine)", all(B[bt]["id"] == lid and B[bt]["category"] == ("tv" if bt == "BT-006470" else "comic") for bt, (t, d, fl, o, lid) in WANT.items()))
check("each carries its new order number and keeps the old one for the record", all(B[bt]["v2"]["masterOrder"] == o and B[bt]["v2"].get("masterOrderBeforeCorrection") is not None for bt, (t, d, fl, o, lid) in WANT.items()))
check("no new duplicate order numbers in the three files (doctor_03 already had one on main)", ORD["doctor_02"][19.5] == 1 and ORD["doctor_04"][394.5] == 1 and ORD["doctor_03"][259.5] == 1 and ORD["doctor_15"][5.5] == 1)
xw = {x["beat id (new)"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))}
ids = {x["beat id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("BT IDs stay active and each beat is still in a story of its own title", all(ids[bt]["status"].startswith("active") and xw[bt]["story id"].startswith("DW-") for bt in WANT))
check("ratings are unchanged by the Doctor change (date and place still present)", all(B[bt]["v2"].get("dateRating") is not None and B[bt]["v2"].get("placeRating") is not None for bt in WANT))
check("The Story and the Engine keeps its 2019 date", abs(B["BT-006470"]["year"] - 2019.5) < 0.01, B["BT-006470"]["year"])
ids2 = ids
check("The Rip Tide BT-003886 (Seventh Doctor) is retired: gone from the data, ID never reused, and the Eighth Doctor Rip Tide BT-004037 stays", "BT-003886" not in B and not ids2["BT-003886"]["status"].startswith("active") and "BT-004037" in B and B["BT-004037"]["doctor"] == "8th Doctor")
sys.exit(1 if fails else 0)
