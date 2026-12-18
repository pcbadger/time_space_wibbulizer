#!/usr/bin/env python3
"""Regression fixtures for the broad-class scripts (from Chas's review, PR 72)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import broad_class_v1 as bc, story_class_v1 as sc
fails = []
def check(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + " " + n + (("  (" + d + ")") if d else "")); ok or fails.append(n)
pt = bc.planet_types()
def beat(loc, yl="", year=None, status="pass 2: fan wiki", friends="", grp="Fourth Doctor", era="Audio"):
    return {"id": "T", "title": "T", "era": era, "location": loc, "friends": friends, "companions": "", "yearLabel": yl, "year": year,
            "v2": {"masterGroup": grp, "unknownLocationProxy": False, "dateStatus": status, "media": "Audio"}}
# off-world words beat scenery words
check("forest planet is space, not Earth", bc.classify(beat("Unnamed forest planet"), pt)["setting"] == "space")
check("planet castle is space", bc.classify(beat("Unnamed planet — medieval-style castle"), pt)["setting"] == "space")
check("planet and Atlantic stay unknown", bc.classify(beat("Alien planet and the Atlantic"), pt)["setting"] == "unknown")
check("Outer solar system label alone is unknown", bc.classify(beat("Outer solar system"), pt)["setting"] == "unknown")
check("orbit is flagged near-Earth", "NEAR-EARTH" in bc.classify(beat("Earth orbit station"), pt)["notes"] or bc.classify(beat("Space station in orbit"), pt)["notes"].startswith("NEAR-EARTH"))
# era evidence
check("unverified match is a lead, not evidence", bc.year_evidence(beat("London", "1975 CE (matched, not verified)", 1975)) is None)
check("20th century crosses 1960: held open", bc.year_evidence(beat("London", "the 20th century (midpoint 1950.0; Tardis Wiki)", 1950)) is None)
check("21st century crosses 2030: held open", bc.year_evidence(beat("London", "the 21st century (midpoint 2050.0)", 2050)) is None)
check("19th century fits one era", bc.year_evidence(beat("London", "the 19th century (midpoint 1850.0)", 1850)) == 1850.5)
check("1960s fits one era", bc.year_evidence(beat("London", "the 1960s (midpoint 1965.0)", 1965)) == 1964.5)
check("1950s is past", bc.era_of(1955) == "past" and bc.era_of(1960) == "present" and bc.era_of(2030) == "present" and bc.era_of(2031) == "future")
# year parser
check("each span counted once", sc.years_in("In 2001 the Doctor") == [2001])
check("BC is skipped", sc.years_in("in 1200 BC and 1300 BCE") == [])
check("20th century held open in text", sc.years_in("the 20th century") == [])
check("19th century counts", sc.years_in("the 19th century") == [1850.5])
check("2030s spans present and future: held open in text", sc.years_in("the 2030s") == [])
check("1960s in text uses the shared midpoint", sc.years_in("the 1960s") == [1964.5])
check("lowercase bc is skipped", sc.years_in("in 1200 bc") == [] and sc.years_in("the 5th century bc") == [])
check("lowercase bc label gives no date", bc.year_evidence(beat("London", "1200 bc", -1200)) is None or bc.year_evidence(beat("London", "1200 bc", -1200)) < 0)
check("label: 2030s held open", bc.year_evidence(beat("London", "the 2030s (midpoint 2035.0)", 2035)) is None)
check("label: BC century is not AD", bc.year_evidence(beat("London", "the 5th century BC", -450)) in (None, -450))
# wiki category path uses the same rule
for cat, want in (("Stories set in the 20th century", None), ("Stories set in the 21st century", None), ("Stories set in the 2030s", None),
                  ("Stories set in the 19th century", 1850.5), ("Stories set in the 1960s", 1964.5), ("Stories set in 1975", 1975)):
    got = sc.cat_evidence([cat], pt)["year"]; check("category path: " + cat, got == want, str(got))
# the three paths agree on every period
for lbl, txt, cat in (("the 19th century", "the 19th century", "Stories set in the 19th century"), ("the 20th century", "the 20th century", "Stories set in the 20th century"),
                      ("the 2030s", "the 2030s", "Stories set in the 2030s"), ("the 1980s", "the 1980s", "Stories set in the 1980s")):
    a = bc.year_evidence(beat("London", lbl + " (midpoint 0)", 0)); b = (sc.years_in(txt) or [None])[0]; c = sc.cat_evidence([cat], pt)["year"]
    check("three paths agree: " + lbl, a == b == c, "%s %s %s" % (a, b, c))
# century is not an Earth vote
r = sc.classify_text("[[Planet X]], [[21st century]]", "", pt)
check("21st century alone does not make Earth", r["setting"] != "earth", r["setting"])
# adaptation links
import subprocess, csv
LINKS = "docs/eyespider_combined_list/adaptation_links_v1.csv"
if os.path.exists(LINKS): os.remove(LINKS)   # a stale CSV must not pass
run = subprocess.run([sys.executable, "-I", "scripts/adaptation_links_v1.py"], capture_output=True, text=True)
check("adaptation_links_v1.py ran successfully and wrote its CSV", run.returncode == 0 and os.path.exists(LINKS), run.stderr[-200:])
if run.returncode != 0 or not os.path.exists(LINKS): print("RESULT: FAIL"); sys.exit(1)
L = list(csv.DictReader(open("docs/eyespider_combined_list/adaptation_links_v1.csv")))
check("no link has a blank media", all(l["media"] and l["parent media"] for l in L))
check("scene and footnote beats are never linked", not any("footnote" in l["media"] or "footnote" in l["parent media"] for l in L))
check("An Unearthly Child segments are not linked", not any(l["title"].startswith("An Unearthly Child") and l["parent title"].startswith("An Unearthly Child") for l in L))
check("Star Beast audio is linked to the comic (not excluded as independent)", any(l["adaptation beat"] == "V2-FOURTH-0654" and "Star Beast" in l["parent title"] for l in L))
# disagreeing era sources keep the era open (the midpoint is a display proxy)
Rr = list(csv.DictReader(open("docs/eyespider_combined_list/broad_class_stories_v1.csv")))
check("sources-disagree rows keep era open", all(r["era"] in ("unknown", "") for r in Rr if "sources disagree" in r["evidence"] and r["confidence"] != "ruling"))
# inheritance is child to parent only (Pond Life: 233.5a and V2-ELEVEN-0426 are not both donors)
P = "docs/eyespider_combined_list/adaptation_inheritance_proposed_v1.csv"
if os.path.exists(P):
    for r in csv.DictReader(open(P)):
        ids = r["beat ids"].split("; ")
        if "CM35-0027" in ids or r["title"].startswith("Pond Life"):
            check("Pond Life does not take two parents as donors", not ({"233.5a", "V2-ELEVEN-0426"} <= set(r["donor beat ids"].split("; "))), r["donor beat ids"])
    check("inheritance export has donor, relation and conflict columns", all(k in r for k in ("donor beat ids", "relation", "conflict")) if os.path.getsize(P) > 200 else True)
print("RESULT:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
