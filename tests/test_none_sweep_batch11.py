#!/usr/bin/env python3
"""None sweep batch 11 (The Dude, 23 Dec 2026): spinoffs.json and variants_apocrypha.json. Method: docs/research/none_sweep_batch11_v1.py.
Checks: every 'none' date or place rating in the two files has a review note saying the wikis were looked at (none now means looked, not 'inferred, never checked'); ratings and stored places, dates and IDs are
untouched; every decision is on file and matches the data; the evidence and two-wiki audit files exist with the expected columns; the number of 'none' ratings without a note may never rise."""
import csv, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "docs", "research")
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for fn in ("spinoffs", "variants_apocrypha"):
    for b in json.load(open(os.path.join(ROOT, "data", fn + ".json"), encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(R, "none_sweep_batch11_decisions_v1.csv"), encoding="utf-8")))
ev = list(csv.DictReader(open(os.path.join(R, "none_sweep_batch11_evidence_v1.csv"), encoding="utf-8")))
aud = list(csv.DictReader(open(os.path.join(R, "none_sweep_batch11_two_wiki_audit_v1.csv"), encoding="utf-8")))
KEY = {"date": "dateRating", "place": "placeRating"}
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) == 405, len(dec))
SUPERSEDED = {(r[0], "date" if r[1] == "v2.dateRating" else "place") for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith(("Guide places (The Dude, 25 Dec", "Guide places (The Dude, 26 Dec", "River Song (The Dude, 25 Dec", "Perfect Timing (The Dude, 25 Dec", "Stand-in places (The Dude, 25 Dec", "Unknown places (The Dude, 25 Dec", "Private text pass (24 Dec", "Owner rulings (The Dude, 24 Dec", "Second source (24 Dec", "Setting split (24 Dec", "Earth band fix (24 Dec", "Line check (24 Dec", "Owner answer (The Dude, 24 Dec", "Mentioned in (The Dude, 24 Dec", "Page rule (The Dude, 24 Dec", "Last questions (The Dude, 24 Dec", "Constant Doctor (The Dude, 24 Dec", "Duplicates and River Song (The Dude, 24 Dec", "Shalka and The Unknown (The Dude, 24 Dec", "Assumed date (The Dude, 24 Dec", "Assumed place (The Dude, 24 Dec"))}
dec = [r for r in dec if (r["beat id"], r["field"]) not in SUPERSEDED]   # fields rated by the later passes of 24 Dec have their own tests
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
dec = [r for r in dec if r["beat id"] not in GONE]   # retired later: nothing left to compare
check("every decided beat is in the data", all(r["beat id"] in B for r in dec))
app = [r for r in dec if r["outcome"] == "applied"]; rest = [r for r in dec if r["outcome"] != "applied"]
check("an applied wiki value is rated low and a field the wiki could not settle stays none", all(B[r["beat id"]]["v2"].get(KEY[r["field"]]) == "low" and r["rating (after)"] == "low" for r in app) and all(B[r["beat id"]]["v2"].get(KEY[r["field"]]) == "none" and r["rating (after)"] == "none" for r in rest), (len(app), len(rest)))
check("every decided field carries a note that the wikis were looked at, dated 23 Dec 2026", all(re.match(r"23 Dec 2026: looked at ", B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") or "") for r in dec))
check("an applied note cites the owner ruling (wiki is better than placeholder)", all("Wiki is better than placeholder" in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") for r in app))
check("an unsettled field's note says the stored value was not changed", all("stored value was not changed" in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review") for r in rest))
check("fields left alone keep their stored place or date", all((B[r["beat id"]]["yearLabel"] if r["field"] == "date" else B[r["beat id"]]["location"])[:100] == r["stored value (before)"] for r in rest))
def ap(r): return json.loads(r["applied value"])
check("an applied date is the plotted year, with the placeholder kept before it", all(B[r["beat id"]]["year"] == ap(r)["year"] and B[r["beat id"]]["v2"].get("yearBeforeCorrection", "").startswith(r["stored value (before)"][:40]) for r in app if r["field"] == "date"))
check("an applied range is stored as a range from the wiki years", all(B[r["beat id"]]["v2"].get("yearFrom") == ap(r)["from"] and B[r["beat id"]]["v2"].get("yearTo") == ap(r)["to"] for r in app if r["field"] == "date" and ap(r)["from"] != ap(r)["to"]))
check("an applied place is the wiki place with its gazetteer band, the placeholder kept before it", all(B[r["beat id"]]["location"] == ap(r)["location"] and abs(B[r["beat id"]]["y"] - ap(r)["y"]) < 1e-9 and B[r["beat id"]]["v2"].get("locationBeforeCorrection", "").startswith(r["stored value (before)"][:40]) for r in app if r["field"] == "place"))
check("only a placeholder is ever replaced", all(re.search(r"inferred|placeholder|interpol|not a story date|typical placement|Unknown location", (B[r["beat id"]]["v2"].get("yearBeforeCorrection", "") if r["field"] == "date" else B[r["beat id"]]["v2"].get("locationBeforeCorrection", "")) if r["outcome"] == "applied" else (B[r["beat id"]]["yearLabel"] if r["field"] == "date" else B[r["beat id"]]["location"]), re.I) for r in dec) and sum(1 for r in dec if r["stored value kind"] != "placeholder") == 0)
check("every finding names the pages looked at or says none was found", all(r["finding"] and r["pages"] for r in dec))
check("evidence rows name the wiki and result", len(ev) > 400 and all(r["wiki"] in ("Tardis Wiki (local dump)", "TARDIS.wiki") and r["result"] for r in ev), len(ev))
check("both wikis appear in the evidence", {r["wiki"] for r in ev} == {"Tardis Wiki (local dump)", "TARDIS.wiki"})
check("the audit lists each story and medium once with an agreement value", len({(r["story"], r["medium"]) for r in aud}) == len(aud) and all(r["agreement"] in ("agree", "differ", "one wiki only", "neither gives a setting") for r in aud), len(aud))
# ratchet: 'none' ratings with no review note in these two files
BASE = {"date": 0, "place": 0}   # after this sweep every none in spinoffs and variants_apocrypha has a note
cnt = {k: sum(1 for b in B.values() if b["v2"].get(KEY[k]) == "none" and not b["v2"].get(KEY[k] + "Review")) for k in KEY}
check("the number of none ratings without a note may never rise (ratchet)", all(cnt[k] <= BASE[k] for k in KEY), cnt)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
