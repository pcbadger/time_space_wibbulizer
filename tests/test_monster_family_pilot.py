#!/usr/bin/env python3
"""Every Autons/Nestene tag in pass6_monsters_v1.csv must have an accepted decision in monster_filter_pilot_117.csv, and no held beat may carry one."""
import csv, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(os.path.join(R, p), encoding="utf-8-sig", newline="")))
pilot = {r["beat id"]: r for r in rd("docs/research/monster_filter_pilot_117.csv")}
held = {r["beat id"] for r in rd("docs/research/monster_held_117.csv")}
fails = []
tagged = {}
for r in rd("docs/eyespider_combined_list/pass6_monsters_v1.csv"):
    f = [m.strip() for m in r["monsters"].split(";") if m.strip() in ("Autons", "Nestene")]
    if f: tagged[r["beat id"]] = f
for b in tagged:
    d = pilot.get(b, {}).get("decision")
    if d != "accept": fails.append("%s has a family tag without an accepted decision (%s)" % (b, d))
for b in held:
    if b in tagged: fails.append("%s is held but still tagged" % b)
print("tagged beats %d, tags %d, held %d" % (len(tagged), sum(map(len, tagged.values())), len(held)))
for f in fails: print("FAIL " + f)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
