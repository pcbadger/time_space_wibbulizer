#!/usr/bin/env python3
"""The six rules and the true copies (The Dude, 24 Dec 2026, 16:23): docs/research/page_rules_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info and not ok else "")); ok or fails.append(name)
rd = lambda *p: list(csv.DictReader(open(os.path.join(ROOT, *p), encoding="utf-8-sig")))
B = {b["id"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
T = {b["v2"]["btId"]: b for b in B.values()}
D = [r for r in rd("docs", "eyespider_combined_list", "dropped_new_beats_v1.csv") if "24 Dec 2026, 16:23" in r["reason"]]
REG = {r["legacy beat id"]: r for r in rd("docs", "migration", "beat_ids_v1.csv")}
check("140 copies are retired, each in the registry", len(D) == 140 and all(r["beat id"] not in B and REG[r["beat id"]]["status"].startswith("retired") for r in D), len(D))
keep = [next(w for w in r["reason"].replace(":", " ").split() if w.startswith("BT-")) for r in D]
check("each names a surviving beat of the same story and Doctor", all(k in T and T[k]["title"].lower().strip('"') == r["title"].lower().strip('"') for k, r in zip(keep, D)), [(k, r["title"]) for k, r in zip(keep, D) if k not in T or T[k]["title"].lower().strip('"') != r["title"].lower().strip('"')][:5])
M = {r["order_group"] + " #" + r["order_position"]: r for r in rd("docs", "eyespider_combined_list", "master_story_list_v0.1.0.csv")}
rows = {r["beat id"] for r in D}
foot = [r for r in rd("docs", "eyespider_combined_list", "master_beats_v0.1.0.csv") if "REPEATED FOOTNOTE" in (M.get(r["doctor"] + " #" + r["order_position"]) or {}).get("conflicts", "")]
check("no repeated footnote (same Doctor and story, different scene) was retired", not [r for r in D if "/r" in r["beat id"] and "footnote" in r["reason"] and "our row was added" not in r["reason"]] and len(foot) > 0)
P = [b for b in B.values() if str(b["v2"].get("locationSource")).startswith("Page rule (The Dude, 24 Dec 2026, 16:23)")]
check("page places are rated low or medium and are not flagged as placeholders", len(P) > 100 and all(b["v2"]["placeRating"] in ("low", "medium") and "placeholder-location" not in (b.get("flags") or []) for b in P), len(P))
check("a world with no clue is alien and says so", all(12 <= b["y"] < 13 for b in P if "class-assumed-alien" in (b.get("flags") or []) and not b["id"].startswith("SPL-")))
a, b = T["BT-005935"], T["BT-005936"]
check("Summer Falls: the adventure is untelevised, the book is in-universe fiction, and each points to the other", a["category"] == "untelevised" and "BT-005936" in a["note"] and "in-universe-fiction" in b["flags"] and "BT-005935" in b["note"])
W = ["DEC-3-4TH", "SS-4-TSB", "NOV-13-15D", "NOV-13-AIL4", "V2-FIFTEE-0065", "V2-WARDOC-0118", "SPL-V2-WARDOC-0118-2", "COM-2-TVC19"]
check("the seven misfiled or repeated beats and the old Ion Mask beat are retired; the right Doctors keep the stories", all(i not in B and REG[i]["status"].startswith("retired") for i in W) and {"BT-001767", "BT-002540", "BT-003101", "BT-004962", "BT-005721", "BT-000778", "BT-000779"} <= set(T))
ion = [b for b in B.values() if b["title"] == "The Man in the Ion Mask"]; third = [b["id"] for b in json.load(open(os.path.join(ROOT, "data", "doctor_03.json"), encoding="utf-8"))["beats"]]
check("The Man in the Ion Mask is one Third Doctor beat straight after The Daemons", [b["doctor"] for b in ion] == ["3rd Doctor"] and third.index("COM-3-DWMS91") == third.index("61") + 1)
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(1 if fails else 0)
