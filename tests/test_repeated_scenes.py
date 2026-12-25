#!/usr/bin/env python3
"""The 52 second copies (The Dude, 25 Dec 2026, 08:56). Method: docs/research/repeated_scenes_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
R = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "repeated_scenes_v1.csv"), encoding="utf-8"))); X = [r for r in R if r["view"] == "retired"]
check("52 copies are retired and their IDs reserved", len(X) == 52 and all(r["beat id"] not in B and ID[r["beat id"]]["status"].startswith("retired") for r in X))
bad = [r["beat id"] for r in X if r["other entry"] not in B or B[r["other entry"]]["doctor"] != r["doctor"] or ID[r["beat id"]]["story id"] != B[r["other entry"]]["storyId"]]
check("every Doctor keeps an entry in the same story", not bad, bad[:5])
check("the scenes marked keep or check are untouched", all(r["beat id"] in B for r in R if r["view"] != "retired"))
check("Four Doctors (comic) and The Four Doctors (audio) are two stories", {b["storyId"] for b in B.values() if b["title"] == "Four Doctors"} == {"DW-03502"} and {b["storyId"] for b in B.values() if b["title"] == "The Four Doctors"} == {"DW-01954"})
check("the Tenth and Eleventh Doctors keep their Marinus scenes in Four Doctors", {b["doctor"] for b in B.values() if b["title"] == "Four Doctors" and b["location"] == "Marinus"} == {"10th Doctor", "11th Doctor"})
G = [b for b in B.values() if b["title"] == "Waiting for Gadot"]
check("Waiting for Gadot has the Third, Fourth, Fifth and Sixth Doctors once each", sorted(b["doctor"] for b in G) == ["3rd Doctor", "4th Doctor", "5th Doctor", "6th Doctor"] and len({b["storyId"] for b in G}) == 1)
L = list(csv.reader(open(os.path.join(ROOT, "docs", "research", "story_evidence_ledger_v1.csv"), encoding="utf-8-sig", newline="")))
check("the evidence ledger holds seven-column rows only, no merge leftovers", {len(r) for r in L} == {7})
sys.exit(1 if fails else 0)
