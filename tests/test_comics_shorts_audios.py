#!/usr/bin/env python3
"""Comics, short stories and audios (The Dude, 25 Dec 2026, 18:15). Method: docs/research/comics_shorts_audios_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
W = {"BT-006740": ("BBC studio, London", "medium", 1), "BT-000608": ("The Spar, a stolen spaceship, near Kembel", "medium", 12), "BT-006147": ("Haber-Bosch 7", "low", 12), "BT-005376": ("A space station, not named", "low", 12), "BT-005390": ("A village, not named", "low", 12), "BT-004263": ("Canterbury, England", "medium", 3), "BT-007254": ("A cavern with an ancient altar, not named", "low", 12), "BT-005112": ("A space station, not named", "low", 11), "BT-005036": ("A human colony, not named", "low", 11), "BT-005117": ("Earth", "low", 6), "BT-005645": ("A rooftop, not named", "low", 6), "BT-004594": ("A time-locked planet, not named", "low", 12), "BT-001190": ("The Doctor's TARDIS", "low", -3)}
bad = [t for t, (p, r, band) in W.items() if (B[t]["location"], B[t]["v2"]["placeRating"], B[t]["y"] // 1) != (p, r, band) or (r == "low") != ("place-assumed" in B[t]["flags"])]
check("13 places set, in their bands, with every low one marked assumed", not bad, bad)
a = B["BT-000608"]; check("Cloud of Suspicion falls inside The Daleks' Master Plan, 4000 CE", (a["year"], a["v2"]["dateRating"]) == (4000.012, "medium") and "date-assumed" not in a["flags"])
a = B["BT-004263"]; check("The Crowd is medieval, with no year claimed", (a["v2"]["yearFrom"], a["v2"]["yearTo"], a["v2"]["dateRating"]) == (500, 1500, "low"))
check("Untitled 0019 keeps its 2024 date", B["BT-006740"]["year"] == 2024.5)
sys.exit(1 if fails else 0)
