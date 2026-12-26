#!/usr/bin/env python3
"""Eleven places found by checking every remaining entry twice (The Dude, 25 Dec 2026, 21:57). Method: docs/research/two_pass_places_v1.py."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
W = {"BT-001825": ("Ollendorf 2", "medium"), "BT-002462": ("Iping, Sussex, England", "medium"), "BT-004778": ("The Doctor's TARDIS", "medium"), "BT-005628": ("Vorgenson's live show, venue not named", "low"), "BT-007312": ("London", "medium"), "BT-007313": ("A black-ops space station, orbiting a black hole", "medium"),
     "BT-005719": ("Golgauth", "medium"), "BT-007300": ("The Museum of the Bizarre", "medium"), "BT-000625": ("Gallifrey", "low"), "BT-002463": ("London", "low"), "BT-002652": ("A planet in the Latot system", "medium")}
bad = [t for t, (p, r) in W.items() if (B[t]["location"], B[t]["v2"]["placeRating"]) != (p, r) or ("place-assumed" in B[t]["flags"]) != (r == "low") or B[t]["v2"].get("unknownLocationProxy")]
check("eleven places are in the data; only the three low ones are flagged as assumed", not bad, bad)
check("We Are the Daleks!: the Third Doctor's story no longer has the 1987 date of the Seventh Doctor's", B["BT-001825"]["year"] != 1987 and "date-assumed" in B["BT-001825"]["flags"])
check("Physician, Heal Thyself stays unknown: no page names where the War Doctor is", B["BT-004653"]["v2"]["placeRating"] == "none")
sys.exit(1 if fails else 0)
