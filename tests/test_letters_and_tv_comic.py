#!/usr/bin/env python3
"""Second-pass places, the Ninth Doctor's letters, and the untitled TV Comic strips (The Dude, 26 Dec 2026, 07:47). Method: docs/research/letters_and_tv_comic_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
X = {"BT-001315": "BT-001314", "BT-001321": "BT-001312", "BT-002205": "BT-001920"}
check("three copies are retired, IDs reserved, and the entries they copied remain", all(t not in B and ID[t]["status"].startswith("retired") and k in B for t, k in X.items()))
LET = {"BT-004816": "2006 CE", "BT-004814": "about 1869 CE", "BT-004820": "2012 CE", "BT-004818": "200,100 CE", "BT-004817": "November 1987 CE", "BT-004819": "September 2006 CE"}
bad = [t for t, l in LET.items() if B[t]["yearLabel"] != l or B[t]["v2"]["dateRating"] != "medium" or B[t]["v2"]["placeRating"] != "low" or "place-assumed" not in B[t]["flags"]]
check("the six Ninth Doctor letters are dated from the book's list; where he wrote them is assumed", not bad, bad)
P = {"BT-005528": "Starship UK", "BT-006289": "The Gallifrey Museum", "BT-001952": "London and Kent, England", "BT-006749": "Finetime (colony on an alien planet)", "BT-006743": "The Time Hotel, London"}
check("five more places from the second pass", all(B[t]["location"] == p and B[t]["v2"]["placeRating"] != "none" for t, p in P.items()))
C = {"BT-001312": ("London", "#842–845"), "BT-001289": ("South America", "#812–815"), "BT-001290": ("Verno", "#816–819"), "BT-001310": ("Egypt", "#820–823"), "BT-001324": ("CyberCity, on a planet not named", "#850–853"), "BT-001337": ("A jungle planet, not named", "#885–889"), "BT-001335": ("A village in Britain", "#992–999")}
bad = [t for t, (p, n) in C.items() if B[t]["location"] != p or not B[t]["era"].endswith(n)]
check("seven real TV Comic strips carry their own issues and settings", not bad, bad)
check("The Kingdom Builders is a Third Doctor strip", B["BT-001335"]["doctor"] == "3rd Doctor" and not B["BT-001335"].get("companions"))
check("the rest of Fractures and Knightfall is in 2000", all(B[t]["year"] == 2000 for t in ("BT-006992", "BT-006993", "BT-006995", "BT-006996")))
G = {"BT-000968": "BT-000967", "BT-001279": "BT-001278", "BT-001285": "BT-001284", "BT-001317": "BT-001338", "BT-000680": "BT-000685", "BT-000690": "BT-000691", "BT-001132": None, "BT-001050": None, "BT-001133": None, "BT-001320": None, "BT-001323": None, "BT-001381": None, "BT-001392": None, "BT-001393": None, "BT-001394": None, "BT-001395": None}
check("sixteen entries with no strip of their own are retired (The Dude, 08:00), and what they copied remains", len(G) == 16 and all(t not in B and ID[t]["status"].startswith("retired") and (k is None or k in B) for t, k in G.items()) and any(b["title"] == "The Gaze of the Gorgon" for b in B.values()))
sys.exit(1 if fails else 0)
