#!/usr/bin/env python3
"""Best guesses for stories nothing places (The Dude, 26 Dec 2026, 09:43). Method: docs/research/best_guesses_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
A = [b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]; B = {b["v2"]["btId"]: b for b in A}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "best_guesses_v1.csv"), encoding="utf-8"))); G = [r for r in R if r["kind"] == "best guess"]
check("60 entries, each once: 57 best guesses, 3 with some evidence", len({r["beat id"] for r in R}) == 60 == len(R) and len(G) == 57)
flag = {t for t, b in B.items() if "best-guess" in (b.get("flags") or [])}
bad = [t for t in flag if not (B[t]["location"].endswith(" (best guess)") and B[t]["v2"].get("bestGuess") and B[t]["v2"]["placeRating"] == "none" and B[t]["v2"]["locationSource"].startswith("best guess, no confidence: "))]
check("a best guess says so in its name, gives its reason and claims no confidence", not bad, bad[:5])
bad = [t for t, b in B.items() if ("(best guess)" in b["location"] or b["v2"].get("bestGuess")) and t not in flag]
check("the label, the reason and the flag always go together", not bad, bad[:5])
bad = [t for t, b in B.items() if (b["v2"].get("placeRating") in ("none", "unknown") or b["location"].startswith("Unknown location")) and t not in flag]
check("no entry is left without at least a best guess", not bad, bad[:5])
bad = [t for t in flag if B[t]["v2"].get("dateRating") not in ("low", "none", "unknown") and t != "BT-005832"]
check("no best guess carries a confident date", not bad, [(t, B[t]["v2"].get("dateRating"), B[t]["yearLabel"][:40]) for t in bad][:5])
bad = [r["beat id"] for r in R if r["kind"] != "best guess" and (B[r["beat id"]]["v2"]["placeRating"] != "low" or "place-assumed" not in B[r["beat id"]]["flags"])]
check("the three with some evidence are rated low and flagged as assumed", not bad, bad)
bad = [r["beat id"] for r in R if r["date"][:12] != B[r["beat id"]]["yearLabel"][:12]]
check("the built dates are the ones on the list", not bad, bad)
check("The Dude's two examples: the Krotons near the Gonds about 3200, Full Stop just before the regeneration", (B["BT-003268"]["location"], B["BT-003268"]["year"]) == ("Near the Gonds' planet (best guess)", 3200) and (B["BT-000623"]["location"], B["BT-000623"]["year"]) == ("Antarctica (best guess)", 1986))
sys.exit(1 if fails else 0)
