#!/usr/bin/env python3
"""Century ranges (The Dude, 21 Dec 2026 20:38: "enter ranges"): stored endpoints and plotted midpoints of the 23 whole-century beats, including the BC case (no year zero:
1st century BC = -100 to -1, midpoint -50.5). The Caves of Androzani (V2-FIFTHD-0022) is held, not ranged: its story already has an AHistory-dated beat (137, 2884)."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {'V2-FIRSTD-0323': (1901, 2000), 'V2-THIRDD-0050': (1901, 2000), 'V2-THIRDD-0157': (1901, 2000), 'V2-THIRDD-0351': (1901, 2000), 'CM03-0114': (1901, 2000),
          'P31-0602': (1901, 1950), 'CM10-0042': (1926, 1975), 'row385': (1801, 1900), 'P31-1657': (1801, 1900), 'row161': (-100, -1), 'P31-0946': (2101, 2200),
          'V2-THIRDD-0290': (2301, 2400), 'CM10-0047': (2801, 2900), 'row942': (5801, 5900),
          # 21st century (The Dude, 22 Dec 2026 08:55: 2001 to 2026; late 21st century is a future setting, 2051 to 2100)
          'row143': (2001, 2026), 'CM02-0037': (2001, 2026), 'CM02-0023': (2001, 2026), 'P31-0505': (2001, 2026), 'P31-0503': (2001, 2026), 'P31-1093': (2001, 2026), 'P31-1506': (2001, 2026), 'V2-THIRDD-0238': (2051, 2100), 'row1391': (2051, 2100)}
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
for i, (lo, hi) in EXPECT.items():
    v = B[i]["v2"]
    check("%s: range %d to %d, plotted at the midpoint" % (i, lo, hi), v.get("yearFrom") == lo and v.get("yearTo") == hi and v.get("datePrecision") == "range" and abs(B[i]["year"] - (lo + hi) / 2) < 1e-9, "%s %s" % (B[i]["year"], v.get("yearFrom")))
    check("%s: one wiki page, medium, qualifier kept in the label" % i, v["dateStatus"] == "researched: one wiki page" and B[i]["dateConfidence"] == "medium" and "midpoint" in B[i]["yearLabel"] and "%d to %d" % (lo, hi) in B[i]["yearLabel"])
check("1st century BC is -100 to -1 (no year zero), midpoint -50.5", B["row161"]["year"] == -50.5)
check("early (first half) and mid (middle half) 20th century qualifiers give 1901-1950 and 1926-1975", EXPECT["P31-0602"] == (1901, 1950) and EXPECT["CM10-0042"] == (1926, 1975) and B["P31-0602"]["year"] == 1925.5 and B["CM10-0042"]["year"] == 1950.5)
check("no 21st-century range plots past the present unless it is a late-21st-century setting", all(EXPECT[i][1] <= 2026 or i in ("V2-THIRDD-0238", "row1391") for i in EXPECT if EXPECT[i][0] >= 2001))
check("The Caves of Androzani V2-FIFTHD-0022 is held (still interpolated)", B["V2-FIFTHD-0022"]["v2"]["dateStatus"] == "interpolated" and B["137"]["v2"]["dateStatus"] == "sourced")
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
