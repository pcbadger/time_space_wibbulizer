#!/usr/bin/env python3
"""Third batch of places (The Dude, 25 Dec 2026, 12:41). Method: docs/research/guide_places_2_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
# id: place, place rating, from, to, date rating, date assumed, place assumed
WANT = {"BT-005574": ("Spaceship Kaydon 36", "medium", 1258, 3258, "low", 1, 0), "BT-005899": ("Maze of the Dead, Alfava Metraxis", "medium", 5001, 5100, "low", 1, 0), "BT-005143": ("The TARDIS memory core", "medium", 932, 2932, "low", 1, 0), "BT-005875": ("Sewers, Victorian England", "medium", 1837, 1901, "medium", 0, 0), "BT-005250": ("London", "medium", 1940, 1941, "medium", 0, 0), "BT-001853": ("Earth orbit", "medium", 965, 2965, "low", 1, 0), "BT-000590": ("Golgauth", "low", 3363, 4063, "low", 1, 0), "BT-005718": ("Clundanius XI", "medium", 1511, 2511, "low", 1, 0), "BT-005353": ("A Silurian colony ship", "medium", 3000, 3999, "low", 1, 0), "BT-007314": ("Earth", "low", None, None, "medium", 0, 0), "BT-005226": ("A science convention, Earth", "low", 1087, 3087, "low", 1, 1), "BT-003103": ("A planet at war, not named", "low", -1008, 992, "low", 1, 1), "BT-002454": ("Maurice Sullivan's house, Earth", "low", 1302, 3302, "low", 1, 1), "BT-006551": ("A kingdom with slave mines, not named", "low", 934, 2934, "low", 1, 1), "BT-005741": ("Pinewood Studios, Buckinghamshire, England", "medium", None, None, "medium", 0, 0)}
got = lambda b: (b["location"], b["v2"]["placeRating"], b["v2"].get("yearFrom"), b["v2"].get("yearTo"), b["v2"]["dateRating"], int("date-assumed" in b["flags"]), int("place-assumed" in b["flags"]))
bad = [(t, got(B[t])) for t in WANT if got(B[t]) != WANT[t] or B[t]["v2"].get("unknownLocationProxy")]
check("fifteen entries: place, ratings, exact range and assumed flags", not bad, bad)
check("Waving Through Time is March 1968 and Warsmith keeps 1943", (B["BT-005741"]["year"], B["BT-007314"]["year"]) == (1968.19, 1943))
rd = lambda f, k: {x[k]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", f), encoding="utf-8-sig"))}
CW, ID = rd("beat_story_crosswalk_v1.csv", "beat id (new)"), rd("beat_ids_v1.csv", "beat id")
NEW = {"BT-007672": ("BT-005250", "The Time Vortex", "medium", 942, 2942, "doctor_10.json"), "BT-007673": ("BT-005250", "New Earth", "medium", None, None, "doctor_10.json"), "BT-007674": ("BT-005250", "The Moon", "medium", 942, 2942, "doctor_10.json"), "BT-007675": ("BT-005718", "Lujhimene", "medium", 1511, 2511, "doctor_11.json"), "BT-007676": ("BT-005718", "The Doctor's TARDIS", "low", 1511, 2511, "doctor_11.json")}
bad = [t for t, (h, p, r, a, z, f) in NEW.items() if t not in B or not (got(B[t]) == (p, r, a, z, "low", 1, 0) and B[t]["storyId"] == CW[t]["story id"] == ID[t]["story id"] == B[h]["storyId"] and CW[t]["file"] == ID[t]["file"] == f and ID[t]["status"].startswith("active"))]
check("five added scenes: place, ratings, range and identity", not bad, bad)
check("New Earth uses the year of the television story", B["BT-007673"]["year"] == 5000000023)
check("one looked up and still unknown (three more: tests/test_two_pass_places.py, tests/test_last_places_pass.py), with what was found on file", all(B[t]["v2"]["placeRating"] == "none" and "still unknown" in B[t]["v2"]["placeRatingReview"] for t in ("BT-005898",)))
check("Hidden Mysteries: the Thirteenth Doctor's copy is retired, An Unlikely Heist keeps its five scenes, the Tenth Doctor's entry stays", "BT-005320" not in B and ID["BT-005320"]["status"].startswith("retired") and all("Hidden Mysteries" in B[t]["v2"]["notes"] for t in ("BT-006547", "BT-007666", "BT-007667", "BT-007668", "BT-007669")) and "BT-005319" in B)
sys.exit(1 if fails else 0)
