"""Two corrections from Chas's review of PR 189 (25 Dec 2026, 16:22). Jungle Jam: TARDIS Guide tags it as set in the past, so its assumed range is the thousand years up to its 2014 release, not one centred on 2600. The Lesson of the Unholy Water: the well is on the page, England is inferred, so the place is flagged as assumed. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Chas, PR 189 round 55 (25 Dec 2026, 16:22)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
j, l = B["BT-006146"], B["BT-005890"]
dw = "TARDIS Guide tags it as set in the past and gives no year; the thousand years up to its release in 2014 are assumed"; lw = "England is inferred from the section it sits in, The Almost People; the page names only the well and the monastery"
rows = [[j["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in {"year": 1514.0, "yearLabel": "1014 to 2014 (midpoint)", "v2.yearFrom": 1014, "v2.yearTo": 2014, "v2.dateRating": "low", "v2.dateRatingReview": "25 Dec 2026: assumed. %s." % dw}.items()]
rows += [[l["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in {"flags": l["flags"] + ["place-assumed"], "v2.placeRatingReview": l["v2"]["placeRatingReview"] + " %s." % lw}.items()]
led = [[j["title"], j["id"], "date", j["yearLabel"], "1014 to 2014 (midpoint)", TAG, "applied: " + dw], [l["title"], l["id"], "place", l["location"], l["location"], TAG, "flagged as assumed: " + lw]]
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
