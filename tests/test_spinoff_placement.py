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
# series order is checked only among beats whose date is still our bearing: a sourced wiki year replaces the bearing (The Dude, 21 Dec 2026 08:48)
bearing = lambda ids: [y(i) for i in ids if B[i]["v2"]["dateStatus"] == "interpolated"]
check("Jago & Litefoot: in series order (beats still on the bearing)", bearing(jl) == sorted(bearing(jl)))
check("Jago & Litefoot: all London", all(B[i]["location"].startswith(("London", "Greater London")) for i in jl))
check("Jago & Litefoot: Venus and Roanoke keep their specific places", B["row1250"]["y"] == 9.2 and B["row1251"]["year"] == 1590 and "Roanoak" in B["row1251"]["location"])
pg = ["row1747", "row1749", "row1750", "row1748"]
check("Paternoster: starts 2 years after Talons, in order, London", abs(y("row1747") - (TALONS + 2)) < 0.01 and bearing(pg) == sorted(bearing(pg))
      and all(("London" in B[i]["location"] or "Paternoster Row" in B[i]["location"]) for i in pg))
ch = lambda i: y(i)
check("Churchill: first half before Victory of the Daleks, within two years", all(VICTORY - 2 <= ch(i) < VICTORY for i in ("row1714", "row1715", "row1717")), "%.2f" % VICTORY)
check("Churchill: second half after Victory of the Daleks", all(ch(i) > VICTORY for i in ("row1718", "row1719", "row1720")))
check("Churchill: 55 BC kept; Young Winston's London scene is 1899 (the text wins, The Dude, 24 Dec 2026 09:20)", B["row1716"]["year"] == -55 and int(y("row1721")) == 1899)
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

# ---- second round (The Dude, 16 Dec 2026 20:46) ----
import csv, hashlib
coe = y("V2-TORCHW-0065")
md = ["V2-TORCHW-%04d" % n for n in range(69, 79)]
# The Dude, 21 Dec 2026 20:38: Miracle Day uses the wiki dates (The New World 18 to 21 March 2011, Rendition 22 March 2011), replacing the 16 Dec ruling of two years after Children of Earth
check("Miracle Day: 10 beats, in the USA, on the wiki dates (starts March 2011), over a couple of months", len(md) == 10 and all(i in B for i in md)
      and all(B[i]["location"] == "United States" for i in md) and 2011.2 <= y(md[0]) < 2011.22 and abs(y(md[1]) - 2011.219) < 0.001 and 0.1 < y(md[-1]) - y(md[0]) < 0.25 and [y(i) for i in md] == sorted(y(i) for i in md))
check("Miracle Day episodes are the ten titles in air order", [B[i]["title"] for i in md] == ["The New World", "Rendition", "Dead of Night", "Escape to L.A.", "The Categories of Life", "The Middle Men", "Immortal Sins", "End of the Road", "The Gathering", "The Blood Line"])
check("Children of Earth carries the note that Ianto dies", "Ianto" in B["V2-TORCHW-0065"].get("note", "") and "dies" in B["V2-TORCHW-0065"]["note"])
check("The War Between the Land and the Sea is 2025, London", 2025 <= y("V2-UNIT-0062") < 2026 and B["V2-UNIT-0062"]["location"] == "London")
check("End of Time footnotes point at the TV scenes, not the 3850 novel", y("V2-TORCHW-0067") == y("215b3") and B["V2-TORCHW-0067"]["y"] == B["215b3"]["y"] and y("V2-SARAHJ-0063") == y("215b2"))
pot_end = y("237c")
kate = [25, 26, 27, 28, 30, 31, 32, 33, 34, 39, 40, 41, 42, 43, 45, 49, 50, 51, 52, 53, 54, 55, 57, 58, 60]
check("Kate Stewart UNIT stories sit between the end of The Power of Three and The War Between the Land and the Sea", all(pot_end < y("V2-UNIT-%04d" % n) < y("V2-UNIT-0062") for n in kate))
check("Kate Stewart UNIT stories with a wiki 2010s tag stay in the 2010s and keep series order", all(y("V2-UNIT-%04d" % n) < 2020 for n in kate if n != 60) and [y("V2-UNIT-%04d" % n) for n in kate if n != 60] == sorted(y("V2-UNIT-%04d" % n) for n in kate if n != 60))
check("Kate Stewart stories with a specific wiki year keep it (Indigo Child 2017, Deadstar 2023)", abs(y("V2-UNIT-0059") - 2017.5) < 0.01 and abs(y("V2-UNIT-0061") - 2023.5) < 0.01)
planets = {8: "The Obscura", 10: "Konoi VII", 12: "Davidia", 21: "Cabristan System", 24: "Njagilheim", 26: "Nateus", 28: "Unity", 32: "Micallon", 34: "The Beyond", 36: "Kasterborous", 42: "Mellacron", 44: "Phaidon", 45: "Orrison", 48: "Alpha Cognosco"}
def fh(name): return round(12 + round(0.1 + int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF * 0.74, 2), 2)
check("Named-planet Gallifrey volumes are in the alien band (12.1 to 12.84) at the name-hash value", all(B["V2-GALLIF-%04d" % n]["y"] == fh(p) and 12.1 <= B["V2-GALLIF-%04d" % n]["y"] < 12.85 for n, p in planets.items()))
mem = [B["V2-MEMORY-%04d" % n] for n in range(1, 19)]
check("Memory Tardis: all 18 outside time and space (Remembered TARDIS, vortex band)", all("outside time and space" in b["location"] and b["y"] == -3.0 for b in mem))
check("Memory Tardis: The Great Hunt is concurrent with The Reality War", y("V2-MEMORY-0015") == y("MD-13-RW"))
check("Memory Tardis: no-companion ones use Gallifrey time (Fifth 2268, Fourth 2263)", y("V2-MEMORY-0001") == 2268 and y("V2-MEMORY-0002") == 2263)
check("Memory Tardis: Yaz's story is ten years after her last appearance (Tsuranga 6700)", abs(y("V2-MEMORY-0017") - 6710) < 0.01 and abs(y("V2-MEMORY-0014") - (y("252b") + 10)) < 0.02)
rows = list(csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "parked_spinoffs_v1.csv"), encoding="utf-8")))
parked = {r["beat id"] for r in rows if r["decision"] == "parked"}
flag = {i for i, b in B.items() if b["v2"].get("parked")}
check("Parked list matches the parked flag in the data", parked == flag and len(parked) == 34,   # The ten River Song stories left were unparked on 25 Dec 2026, 10:39; The Unknown, Rivers of Light, Dead Rising, Never Alone and Suspicious Minds unparked and dated by The Dude, 24 Dec 2026
       "%d" % len(parked))
check("Parked: all ten Rose Tyler and 24 Bernice Summerfield beats, none of the River Song TV episodes", sum(1 for i in parked if B[i]["v2"].get("masterGroup") == "Rose Tyler") == 10
      and sum(1 for i in parked if B[i]["v2"].get("masterGroup") == "Bernice Summerfield") == 24 and not any(i in parked for i in ("231b2", "232a", "273a1", "273b")))
check("Parked beats have no sourced date, except The Judgment of Solomon, Walking to Babylon and Dead Romance (dated 25 and 26 Dec 2026)", all((B[i]["v2"].get("dateStatus") or "").split(":")[0] in ("inferred", "interpolated", "placeholder", "matched", "pass 2 fuzzy", "ruling") for i in parked if B[i]["v2"]["btId"] not in ("BT-007126", "BT-007133", "BT-007143")))   # "ruling": a parked beat whose date the owner then set from a wiki page (The Dude, 23 Dec 2026 19:47: wiki is better than placeholder; none sweep batch 11)
check("Kept (sourced date): the two Bernice novels with outside-source dates, and River Song stories with wiki dates", all(i not in parked for i in ("V2-BERNIC-0014", "V2-BERNIC-0024", "row1731", "row1736", "P31-1699")))
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
