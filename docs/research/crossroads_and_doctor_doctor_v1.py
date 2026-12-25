"""The two entries left for a ruling in the same-title check (The Dude, 25 Dec 2026, 21:41). IDs stay reserved. Run once from the repo root, after same_title_mixups_v1.py."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 21:41)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
g, w = B["BT-003587"], B["BT-006364"]; assert "BT-003586" in B
why = "no Seventh Doctor gamebook of this title exists; the DWM 135 comic is the story; held by BT-003586"
drops = [[g["id"], g["title"], "%s (%s)" % (why, TAG)]]
P = "Brick Boulevard, a LEGO world"; pw = "TARDIS.wiki, Doctor, Doctor, Doctor (webcast): Brick Boulevard; placed as a world of its own"; dw = "assumed: no date in the story; around its release in January 2016"
v = {"era": "Webcast • LEGO Dimensions", "location": P, "y": round(-1 + 0.1 + int(hashlib.sha1(P.encode()).hexdigest(), 16) % 80 / 100, 3), "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": "25 Dec 2026: %s." % pw, "v2.locationSource": pw, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": w["location"], "v2.unknownLocationProxy": False,
     "year": 2016.0, "yearLabel": "2014 to 2018 (midpoint)", "v2.yearFrom": 2014, "v2.yearTo": 2018, "v2.datePrecision": "range", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateStatus": "interpolated", "v2.dateSource": dw, "v2.dateRatingReview": "25 Dec 2026: %s." % dw, "flags": [x for x in w["flags"] if x not in ("place-assumed", "date-assumed")] + ["date-assumed"]}
rows = [[w["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
led = [[g["title"], g["id"], "story", "separate entry", "retired", TAG, "applied: " + why], [w["title"], w["id"], "place", w["location"], P, TAG, "applied: " + pw], [w["title"], w["id"], "date", w["yearLabel"], v["yearLabel"], TAG, "applied: " + dw]]
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), (D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
