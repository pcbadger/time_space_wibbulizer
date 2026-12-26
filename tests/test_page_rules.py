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
C = rd("docs", "research", "retired_copies_v1.csv")   # one row per retired copy, read from the data just before they were retired (Chas, 24 Dec 2026)
check("every retired copy has one mapping row", {r["retired beat id"] for r in C} == {r["beat id"] for r in D} and len(C) == len(D))
check("a copy and its survivor are the same story and the same Doctor", not [r for r in C if r["retired story"] != r["survivor story"] or r["retired Doctor"] != r["survivor Doctor"]])
check("the mapping agrees with the ID registry", all(REG[r["%s beat id" % k]]["beat id"] == r["%s BT ID" % k] and REG[r["%s beat id" % k]]["story id"] == r["%s story" % k] for r in C for k in ("retired", "survivor")))
M = {r["order_group"] + " #" + r["order_position"]: r for r in rd("docs", "eyespider_combined_list", "master_story_list_v0.1.0.csv")}
foot = {k for k, r in M.items() if "footnote" in r["media"]}
check("no footnote row (a scene of its own in the list) was retired as a copy", len(foot) > 100 and not [r for r in C if r["retired master row"] in foot])
check("every true copy was a row we added, and its survivor is the listed footnote", all(M[r["retired master row"]]["status"].startswith("mine only") and r["survivor master row"] in foot for r in C if r["rule"] == "true copy"))
gone = [r for r in C if r["survivor beat id"] not in B]
WHY = {r["beat id"]: r["reason"] for r in rd("docs", "eyespider_combined_list", "dropped_new_beats_v1.csv")}
check("a survivor is live, or was retired later by its own named ruling", all(REG[r["survivor beat id"]]["status"].startswith("retired") and "The Dude" in WHY.get(r["survivor beat id"], "") and "16:23" not in WHY[r["survivor beat id"]] for r in gone), [r["survivor BT ID"] for r in gone])
P = [b for b in B.values() if str(b["v2"].get("locationSource")).startswith("Page rule (The Dude, 24 Dec 2026, 16:23)")]
check("page places are rated low or medium and are not flagged as placeholders", len(P) > 100 and all(b["v2"]["placeRating"] in ("low", "medium") and "placeholder-location" not in (b.get("flags") or []) for b in P), len(P))
check("a world with no clue is alien and says so", all(12 <= b["y"] < 13 for b in P if "class-assumed-alien" in (b.get("flags") or []) and not b["id"].startswith("SPL-")))
a, b = T["BT-005935"], T["BT-005936"]
check("Summer Falls: the adventure is untelevised, the book is in-universe fiction, and each points to the other", a["category"] == "untelevised" and "BT-005936" in a["note"] and "in-universe-fiction" in b["flags"] and "BT-005935" in b["note"])
W = ["DEC-3-4TH", "SS-4-TSB", "NOV-13-15D", "NOV-13-AIL4", "V2-FIFTEE-0065", "V2-WARDOC-0118", "SPL-V2-WARDOC-0118-2", "COM-2-TVC19"]
check("the seven misfiled or repeated beats and the old Ion Mask beat are retired; the right Doctors keep the stories", all(i not in B and REG[i]["status"].startswith("retired") for i in W) and {"BT-001767", "BT-002540", "BT-003101", "BT-004962", "BT-005721", "BT-000778", "BT-000779"} <= set(T))
ion = [b for b in B.values() if b["title"] == "The Man in the Ion Mask"]; third = [b["id"] for b in json.load(open(os.path.join(ROOT, "data", "doctor_03.json"), encoding="utf-8"))["beats"]]
check("The Man in the Ion Mask is one Third Doctor beat, just before his part of The Forgotten, where Eyespider has it (The Dude, 26 Dec 2026, 10:04)", [b["doctor"] for b in ion] == ["3rd Doctor"] and third.index("COM-3-DWMS91") == third.index("MD-3-COM-FORG") - 1)
W = ["V2-TENTHD-0012", "V2-FOURTE-0028", "V2-EIGHTH-0315", "CM34-0022", "CM01-0334-ESWD", "SS-6-3LS", "SS-11-LD01", "NOV-12-LD01", "V2-APOCRY-0017", "TLV-7TH-01", "SPL-NOV-11-NSA12-2"]
check("last questions: the eleven beats are retired", all(i not in B and REG[i]["status"].startswith("retired") for i in W))
one = lambda t: [b.get("doctor") for b in B.values() if b["title"] == t]
check("last questions: one Doctor each", one("The Bidding War") == ["9th Doctor"] and one("The Terror of the Umpty Ums") == ["13th Doctor"] and one("Anything You Can Do") == ["4th Doctor"] and not one("The Strange Case of the Skinny Man"))
s3 = T["BT-001567"]; check("The Three Little Sontarans has no Doctor and is not companion-only", s3["v2"]["doctorsPresent"] == [] and s3["v2"]["classes"].get("companionOnly") is False and len(one("The Three Little Sontarans")) == 1)
check("Paradox Lost has one beat per setting", sorted(b["year"] for b in B.values() if b["title"] == "Paradox Lost") == [1910, 2789])
check("The Constant Doctor: one Fifth and one Twelfth Doctor beat on Lemaria at one date, and the First Doctor's visit as an unseen event", sorted(one("The Constant Doctor")) == ["12th Doctor", "5th Doctor"] and len({(b["year"], b["y"]) for b in B.values() if b["title"] == "The Constant Doctor"}) == 1 and B["UNS-1-LEMARIA"]["v2"]["mentionedIn"]["title"] == "The Constant Doctor")
au = [b for b in json.load(open(os.path.join(ROOT, "data", "doctor_05.json"), encoding="utf-8"))["beats"]]; k = [b["id"] for b in au].index("row183")
check("The Auton Infinity: Snowdonia, then the spaceship in the vortex, one date", au[k + 1]["id"] == "V2-FIFTHD-0021" and au[k + 1]["y"] < -3 and au[k + 1]["year"] == au[k]["year"] and "Snowdonia" in au[k]["location"])
ion = B["COM-3-DWMS91"]; check("The Man in the Ion Mask keeps its printed 1976 beside the owner-directed range", ion["v2"].get("yearPrinted") == 1976 and "owner-directed" in ion["yearLabel"] and 1971 <= ion["year"] <= 1973)
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(1 if fails else 0)
