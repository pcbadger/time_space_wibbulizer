#!/usr/bin/env python3
"""The dataset holds every line of the Eyespider base chronology for the Doctors saved so far, in the same order (The Dude, 26 Dec 2026, 10:04). Method: scripts/eyespider_match_v1.py."""
import csv, importlib.util, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
s = importlib.util.spec_from_file_location("m", os.path.join(ROOT, "scripts", "eyespider_match_v1.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
out, problems = m.match()
check("every line is held, or explained, and in the list's order", not problems, problems[:6])
D = os.path.join(ROOT, "docs", "eyespider_base_chronology"); rows = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8")))
two, three = rows("second_doctor.csv"), rows("third_doctor.csv")
check("base lists: 308 and 344 lines, numbered in page order; 264 and 293 stories", [len(two), len(three)] == [308, 344] and all([int(r["position"]) for r in x] == list(range(1, len(x) + 1)) for x in (two, three)) and [sum(r["kind"] == "story" for r in x) for x in (two, three)] == [264, 293])
A, pos = m.load(); ids = {b["v2"]["btId"] for b in A}
check("the saved match file is current and names only live entries", [[r["doctor"], int(r["position"]), r["kind"], r["title"], r["status"], r["beat ids"]] for r in rows("matches_v1.csv")] == out and all(t in ids for r in out for t in r[5].split(";") if t))
bad = [b["v2"]["btId"] for b in A if b["v2"].get("masterGroup") in ("Second Doctor", "Third Doctor", "Fourth Doctor") and {"2nd Doctor": "Second Doctor", "3rd Doctor": "Third Doctor", "4th Doctor": "Fourth Doctor"}.get(b.get("doctor"), b["v2"]["masterGroup"]) != b["v2"]["masterGroup"]]
check("no entry is ordered among another Doctor's stories", not bad, bad[:6])
sys.exit(1 if fails else 0)
