#!/usr/bin/env python3
"""Salvation goes to the Thirteenth Doctor; Full Stop is the Twelfth Doctor's alone (The Dude, 25 Dec 2026, 10:24). Method: docs/research/salvation_full_stop_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
F = {f: json.load(open(f, encoding="utf-8"))["beats"] for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f}
B = {b["v2"]["btId"]: b for x in F.values() for b in x}; ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
T = [b["v2"]["btId"] for f, x in F.items() if f.endswith("doctor_13.json") for b in x]
s = B["BT-000814"]
check("Salvation (audio) is a Thirteenth Doctor story, same ID, right after Ghosts", s["doctor"] == "13th Doctor" and s["id"] == "V2-FIRSTD-0405" and s["storyId"] == "DW-00351" and T.index("BT-000814") == T.index("BT-005357") + 1)
check("its place and date stand, and the First Doctor novel's cast is gone", (s["location"], s["year"]) == ("Powell Estate", 2022.5) and "Dodo" not in s["friends"] and "Cleo Proctor" in s["friends"] and not s.get("monsters") and not s.get("foes"))
check("the First Doctor novel Salvation is untouched", B["BT-000801"]["doctor"] == "1st Doctor" and B["BT-000801"]["title"] == "Salvation" and B["BT-000801"]["year"] == 1965)
L = [b for b in B.values() if b["title"] == "Full Stop" or b["v2"].get("titleBeforeCorrection") == "Full Stop"]
check("Full Stop has one entry, the Twelfth Doctor's, placed only as a best guess (The Dude, 26 Dec 2026, 09:43)", [(b["v2"]["btId"], b["doctor"], b["location"]) for b in L] == [("BT-000623", "12th Doctor", "Antarctica (best guess)")])
gone = ["BT-%06d" % n for n in range(612, 623)]
check("the other eleven are retired and their IDs reserved", all(t not in B and ID[t]["status"].startswith("retired") and ID[t]["story id"] == "DW-00265" for t in gone))
sys.exit(1 if fails else 0)
