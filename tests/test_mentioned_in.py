#!/usr/bin/env python3
"""Unseen events mentioned in a story (The Dude, 24 Dec 2026): v2.mentionedIn links to the story without putting the Doctor in it."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(n, ok, d=""):
    print(("PASS  " if ok else "FAIL  ") + n + ("" if ok else "  %s" % (d,)))
    if not ok: fails.append(n)
B = [b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
M = [b for b in B if b["v2"].get("mentionedIn")]; by = {}
for b in B: by.setdefault(b["storyId"], []).append(b)
check("mentioned-in beats are on file", len(M) >= 19, len(M))
bad = [b["id"] for b in M if b["storyId"] == b["v2"]["mentionedIn"]["storyId"] or any(not x["v2"].get("mentionedIn") for x in by[b["storyId"]])]
check("none shares a story ID with the story that mentions it, or with any seen beat", not bad, bad[:5])
bad = [b["id"] for b in M if b["v2"]["mentionedIn"]["storyId"] not in by]
check("every link points at a live story", not bad, bad[:5])
bad = [b["id"] for b in M if b["category"] != "untelevised" or not b["title"].startswith("Untelevised") or b["v2"]["mentionedIn"]["title"] not in b["event"] or b["title"] == b["v2"]["mentionedIn"]["title"]]
check("each is untelevised, named after the event, and says where it is mentioned", not bad, bad[:5])
for f in ("date", "place"):   # each field on its own (Chas, 24 Dec 2026)
    bad = [b["id"] for b in M if f + "-assumed" in b["flags"] and b["v2"].get(f + "Rating") != "low"]
    check("an assumed %s is rated low" % f, not bad, bad[:5])
ids = {b["id"] for b in B}
check("the five wrong-Doctor copies are retired and the right Doctors keep the stories", not ids & {"V2-THIRDD-0197", "V2-THIRDD-0286", "V2-FOURTH-0523", "V2-FIFTHD-0031", "V2-SIXTHD-0510"} and {"BT-001574", "BT-001659", "BT-002329", "BT-002597", "BT-003482"} <= {b["v2"]["btId"] for b in B})
R = [b for b in B if b["v2"].get("sceneRole")]
bad = [b["id"] for b in R if (b["category"] == "untelevised") != (b["v2"]["sceneRole"] == "flashback") or ("untelevised" in b["flags"]) != (b["category"] == "untelevised")]
check("a scene that is part of the narrative is never untelevised; a flashback is", len(R) >= 87 and not bad, (len(R), bad[:5]))
check("The Day of the Doctor has no untelevised beat", not [b["id"] for b in B if b["title"] == "The Day of the Doctor" and b["category"] == "untelevised"])
check("the three prelude duplicates are retired and the preludes remain", not ids & {"V2-SECOND-0222", "V2-THIRDD-0074", "V2-FOURTH-0513"} and {"BT-001123", "BT-001417", "BT-002322"} <= {b["v2"]["btId"] for b in B})
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
