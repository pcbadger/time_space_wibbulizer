#!/usr/bin/env python3
"""Checks for the spin-off placement bearings (The Dude, 16 Dec 2026): anchors, ranges and the ten-year exception."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = {}
for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    if f.endswith("manifest.json"): continue
    d = json.load(open(f, encoding="utf-8")); d = d["beats"] if isinstance(d, dict) else d
    for b in d: B.setdefault(b["id"], b)
fails = []
def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + ((" (" + detail + ")") if detail else "")); ok or fails.append(name)
y = lambda i: float(B[i]["year"])
TALONS, BOOM, UTOPIA, STOLEN, VICTORY = y("93"), y("178"), y("200a"), y("211a"), y("218")
k9 = [b for b in B.values() if b["v2"].get("masterGroup") == "K9 (Australian series)"]
check("K9: 26 episodes, all London 2050", len(k9) == 26 and all(b["location"] == "London (2050)" and 2050 <= b["year"] < 2051 for b in k9))
check("K9: settled as an owner ruling", all(b["v2"]["dateStatus"] == "sourced" and "The Dude ruling" in b["v2"]["dateSource"] for b in k9))
jl = ["row1591", "row1592", "row1680", "row1681", "row1682", "row1683", "row1684", "row1679", "row1686"]
check("Jago & Litefoot: first is 6 months after Talons, last is 3.5 years after", abs(y("row1591") - (TALONS + 0.5)) < 0.01 and abs(y("row1686") - (TALONS + 3.5)) < 0.01)
check("Jago & Litefoot: in series order", [y(i) for i in jl] == sorted(y(i) for i in jl))
check("Jago & Litefoot: all London", all(B[i]["location"].startswith(("London", "Greater London")) for i in jl))
check("Jago & Litefoot: Venus and Roanoke keep their specific places", B["row1250"]["y"] == 9.2 and B["row1251"]["year"] == 1590 and "Roanoak" in B["row1251"]["location"])
pg = ["row1747", "row1749", "row1750", "row1748"]
check("Paternoster: starts 2 years after Talons, in order, London", abs(y("row1747") - (TALONS + 2)) < 0.01 and [y(i) for i in pg] == sorted(y(i) for i in pg)
      and all(("London" in B[i]["location"] or "Paternoster Row" in B[i]["location"]) for i in pg))
ch = lambda i: y(i)
check("Churchill: first half before Victory of the Daleks, within two years", all(VICTORY - 2 <= ch(i) < VICTORY for i in ("row1714", "row1715", "row1717")), "%.2f" % VICTORY)
check("Churchill: second half after Victory of the Daleks", all(ch(i) > VICTORY for i in ("row1718", "row1719", "row1720")))
check("Churchill: 55 BC and 1895 kept (specific, over ten years outside)", B["row1716"]["year"] == -55 and abs(y("row1721") - 1895.5) < 0.01)
s1 = ["V2-TORCHW-%04d" % n for n in (5, 6, 7, 11, 12, 14, 15, 16, 17, 18, 19)]
check("Torchwood S1: between Boom Town and Utopia, in order", all(BOOM < y(i) < UTOPIA for i in s1) and [y(i) for i in s1] == sorted(y(i) for i in s1))
check("Torchwood S1 finale is concurrent with the Utopia Cardiff scene", y("V2-TORCHW-0021") == UTOPIA)
s2 = ["V2-TORCHW-%04d" % n for n in (26, 27, 28, 31, 33, 36, 37, 38, 40, 42, 43, 44, 45)]
check("Torchwood S2: after S1, in order, ending just before The Stolen Earth", all(UTOPIA < y(i) < STOLEN for i in s2) and [y(i) for i in s2] == sorted(y(i) for i in s2) and 0 < STOLEN - y("V2-TORCHW-0045") < 0.05)
check("Torchwood: Captain Jack Harkness keeps AHistory 1941", y("V2-TORCHW-0020") == 1941)
check("Torchwood: Children of Earth in 2009, Cardiff", 2009 <= y("V2-TORCHW-0065") < 2010 and B["V2-TORCHW-0065"]["location"] == "Cardiff")
tv = [i for i in s1 + s2 + ["V2-TORCHW-0021", "V2-TORCHW-0065", "V2-TORCHW-0020"]]
check("Torchwood TV is all Cardiff", all(B[i]["location"] == "Cardiff" and B[i]["y"] == 4.166 for i in tv))
check("Torchwood Out of Time is Cardiff, not the Cathedral of Contemplation", B["V2-TORCHW-0018"]["location"] == "Cardiff")
g = {n: B["V2-GALLIF-%04d" % n] for n in range(1, 55)}
check("Gallifrey series start at 2363 (the Doctor aged 800)", min(g[n]["year"] for n in (3, 4, 6, 9, 12, 14, 15, 18, 20, 22, 23, 25, 27)) >= 2363 and abs(g[4]["year"] - 2363.25) < 0.01)
check("Gallifrey series sit on Gallifrey", all(g[n]["y"] == 13.15 for n in (3, 4, 6, 9, 14, 15, 18, 20, 22, 23, 25, 27, 30, 31, 33, 35, 37, 41, 43, 46, 47)))
check("Gallifrey Time War volumes sit between 3363 and 4063", all(3363 <= g[n]["year"] <= 4063 for n in (5, 8, 10, 11, 13, 16, 17, 19, 21, 24, 26, 28, 29, 32, 34, 36, 38, 40, 42, 44, 45, 48, 49, 50, 53, 54)))
check("Gallifrey: Intervention Earth (England 2015), A Blind Eye (Vienna 1939), Weapon of Choice (3653) keep specific dates", g[1]["year"] == 2015 and g[7]["year"] == 1939 and g[2]["year"] == 3653)
for i in ("V2-SARAHJ-0061", "V2-SARAHJ-0065", "V2-SARAHJ-0070", "V2-SARAHJ-0079"): check("SJA website item in Bannerman Road: " + i, "Bannerman Road" in B[i]["location"] and B[i]["y"] == 1.339)
check("SJA: Death of the Doctor is left alone", "Snowdon" in B["SPIN-SJA-403"]["location"])
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
