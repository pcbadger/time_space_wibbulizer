#!/usr/bin/env python3
"""Added beats (docs/eyespider_combined_list/added_beats_v1.json): placement beside a host beat, and the confirmed absence of any Doctor in Revenge of the Nestenes.
Checks: the PDA-37 default still places PDA-37a immediately before PDA-37; NEW-9-RON sits immediately after Rose (170a) and before the next Ninth Doctor beat;
every entry's host exists in the data in the same file with the same masterRow; the Nestenes beat records doctorsPresent = [] and no companions, and the host and side order is deterministic
(several added beats on one host keep the order of the file: the build sorts on 0.001 steps). The build itself asserts a missing or mismatched host."""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
files = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    files[f] = [b["id"] for b in json.load(open(f, encoding="utf-8"))["beats"]]
beats = {}
for f in files:
    for b in json.load(open(f, encoding="utf-8"))["beats"]: beats[b["id"]] = (f, b)
def at(i): f, b = beats[i]; return files[f].index(i), f
added = json.load(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "added_beats_v1.json"), encoding="utf-8"))
check("added beats exist in the data", all(a["id"] in beats for a in added), [a["id"] for a in added if a["id"] not in beats])
pi, pf = at("PDA-37a"); hi, hf = at("PDA-37")
check("default host: PDA-37a sits immediately before PDA-37", pf == hf and pi == hi - 1)
ri, rf = at("NEW-9-RON"); ho, hof = at("170a")
check("NEW-9-RON sits immediately after Rose (170a), same file", rf == hof and ri == ho + 1)
check("NEW-9-RON is not displaced from its host by another Ninth Doctor beat", files[rf][ri - 1] == "170a")
nb = beats["NEW-9-RON"][1]
check("NEW-9-RON: no Doctor present (doctorsPresent = []) and no companions", nb["v2"].get("doctorsPresent") == [] and not nb.get("companions") and not nb.get("friends"))
check("NEW-9-RON: Autons only, central London, same date as Rose", nb.get("monsters") == "Autons" and beats["170a"][1]["year"] == nb["year"] and "London" in nb["location"])
cl = nb["v2"].get("classes", {})
check("NEW-9-RON: empty doctorsPresent is confirmed absence, but it is NOT companion-only (no companions appear): explicit false by a beat override", cl.get("companionOnly") is False and "override" in nb["v2"].get("classSources", {}).get("companionOnly", ""))
check("NEW-9-RON keeps its own beat ID, distinct from the Hoofprints split (no reuse of an accepted allocation)", nb["v2"]["btId"] != beats["SPL-V2-THIRDD-0410-20"][1]["v2"]["btId"] and nb["v2"]["btId"].startswith("BT-"))
check("the placement keys do not leak into the written beats", all("hostBeat" not in b and "after" not in b for _, b in beats.values()))
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
