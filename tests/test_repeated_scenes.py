#!/usr/bin/env python3
"""The 52 second copies (The Dude, 25 Dec 2026, 08:56). Method: docs/research/repeated_scenes_v1.py."""
import csv, glob, hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "repeated_scenes_v1.csv"), encoding="utf-8"))); X = [r for r in R if r["view"] == "retired"]
check("52 copies are retired and their IDs reserved", len(X) == 52 and all(r["beat id"] not in B and ID[r["beat id"]]["status"].startswith("retired") for r in X))
bad = [r["beat id"] for r in X if r["other entry"] not in B or B[r["other entry"]]["doctor"] != r["doctor"] or ID[r["beat id"]]["story id"] != B[r["other entry"]]["storyId"]]
check("every Doctor keeps an entry in the same story", not bad, bad[:5])
check("the scenes marked keep or check are all live", all(r["beat id"] in B for r in R if r["view"] != "retired"))
check("Four Doctors (comic) and The Four Doctors (audio) are two stories", {b["storyId"] for b in B.values() if b["title"] == "Four Doctors"} == {"DW-03502"} and {b["storyId"] for b in B.values() if b["title"] == "The Four Doctors"} == {"DW-01954"})
check("the Tenth and Eleventh Doctors keep their Marinus scenes in Four Doctors", {b["doctor"] for b in B.values() if b["title"] == "Four Doctors" and b["location"] == "Marinus"} == {"10th Doctor", "11th Doctor"})
G = [b for b in B.values() if b["title"] == "Waiting for Gadot"]
check("Waiting for Gadot has the Third, Fourth, Fifth and Sixth Doctors once each", sorted(b["doctor"] for b in G) == ["3rd Doctor", "4th Doctor", "5th Doctor", "6th Doctor"] and len({b["storyId"] for b in G}) == 1)
L = list(csv.reader(open(os.path.join(ROOT, "docs", "research", "story_evidence_ledger_v1.csv"), encoding="utf-8-sig", newline="")))
check("the evidence ledger holds seven-column rows only, no merge leftovers", {len(r) for r in L} == {7})
F = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "repeated_scenes_fields_v1.csv"), encoding="utf-8")))
get = lambda b, f: b["v2"].get(f[3:]) if f.startswith("v2.") else b.get(f)
C = [r for r in F if r["result"] == "carried over"]
bad = [(r["kept"], r["field"]) for r in C if r["field"] != "flags" and get(B[r["kept"]], r["field"]) != json.loads(r["retired value"])]
check("what only the retired copy had is on the entry kept", len(C) == 32 and not bad, bad[:5])
check("every other difference has a written reason", all(r["reason"] for r in F))
NARR = "BT-005893 BT-002066 BT-000877 BT-000874 BT-002349 BT-002490 BT-001372 BT-000557 BT-003873 BT-000093 BT-000344".split()
bad = [r["other entry"] for r in X if r["beat id"] in NARR and B[r["other entry"]]["v2"].get("sceneRole") != "narrative"]
check("the eleven narrative rulings are on the entries kept", sum(r["beat id"] in NARR for r in X) == 11 and not bad, bad)
IDS = {b["id"] for b in B.values()}
SPLIT = {"BT-007497": ("SPL-CM01-0378-2", "Marinus"), "BT-007498": ("SPL-CM01-0426-2", "Marinus"), "BT-007336": ("SPL-V2-THIRDD-0371-2", "Unnamed planet resembling a jumbled Earth, in a distant galaxy")}
bad = [t for t, (i, p) in SPLIT.items() if t not in B or (B[t]["id"], B[t]["location"]) != (i, p) or i[4:-2] not in IDS]
check("the three second scenes keep their IDs, places and hosts", not bad, bad)
sig = hashlib.sha256(json.dumps([[B[t].get(k) for k in ("title", "doctor", "event", "location", "year", "y")] + [B[t]["v2"].get("placeRating"), B[t]["v2"].get("dateRating")] for t in sorted(r["beat id"] for r in R if r["view"] != "retired")], ensure_ascii=False).encode()).hexdigest()[:16]
check("the 15 uncertain and 7 genuine scenes hold the same content as before", sig == "e0e66201c5abda02", sig)
bad = [t for t, i in (("BT-007661", "GADOT-5"), ("BT-007662", "GADOT-6")) if t not in B or B[t]["id"] != i or "date-assumed" not in B[t]["flags"] or B[t]["v2"]["placeRating"] != "low" or B[t]["v2"]["dateRating"] != "low" or "Tardis Wiki" not in B[t]["v2"]["locationSource"]]
check("the two added Gadot entries keep their IDs, are marked as assumed and name a source for the place", not bad, bad)
KIND = {r["kept"] for r in C if r["field"] == "category"}
bad = [t for t in KIND if B[t]["category"] != "short" or "short" not in B[t]["flags"] or "novel" in B[t]["flags"]]
check("the ten short stories are short stories in both category and flags", len(KIND) == 10 and not bad, bad)
H = B["BT-003874"]
check("The Heroine, the Hero and the Megalomaniac: 5000 to 5999 throughout, rated low", (H["v2"]["yearFrom"], H["v2"]["yearTo"], H["v2"]["dateRating"], H["v2"]["datePrecision"]) == (5000, 5999, "low", "range") and 5000 <= H["year"] <= 5999 and "5000" in H["yearLabel"] and "date-assumed" not in H["flags"] and "year-placeholder" not in H["flags"])
bad = [t for t in ("BT-007661", "BT-007662") if "place-assumed" not in B[t]["flags"] or "inferred" not in B[t]["v2"]["placeRatingReview"] or "assumed" not in B[t]["v2"].get("masterOrderReview", "")]
check("the Gadot sightings' place and position are marked as assumed", not bad, bad)
CW = {r["beat id (new)"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_story_crosswalk_v1.csv"), encoding="utf-8-sig"))}
bad = [t for t, i, f in (("BT-007661", "GADOT-5", "doctor_05.json"), ("BT-007662", "GADOT-6", "doctor_06.json")) if (ID[t]["legacy beat id"], ID[t]["story id"], ID[t]["file"], ID[t]["status"]) != (i, "DW-00947", f, "active") or i not in CW[t].values() or "DW-00947" not in CW[t].values()]
check("the Gadot entries are in the registry and the crosswalk", not bad, bad)
N9 = B["BT-002056"]
check("Nine Minutes Past Four stays at 1912.5, with both sources on file", N9["year"] == 1912.5 and "4043" in N9["v2"]["dateRatingReview"] and "Time War" in N9["v2"]["dateRatingReview"])
sys.exit(1 if fails else 0)
