"""Children in Need 2003 (The Dude, 25 Dec 2026, 16:21): some Doctors play The Weakest Link, so it goes on the Game Station, five years before the Ninth Doctor arrives there in Bad Wolf (200,100): 200,095. No source gives a setting. The Tardis Wiki lists Anne Robinson in the cast, and notes that the real Anne Robinson later played the Anne Droid in Bad Wolf. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Children in Need 2003 (The Dude, 25 Dec 2026, 16:21)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
IDS = ("BT-002239", "BT-002240", "BT-002241"); P = "Earth Orbit — Game Station / Satellite Five (200,095 CE)"; rows, led = [], []
why = "The Dude: the Doctors play The Weakest Link, which the Game Station runs in Bad Wolf. No source gives a setting, so the place is assumed"
dwhy = "The Dude: five years before the Ninth Doctor arrives on the Game Station in 200,100 (Bad Wolf). Assumed"
for t in IDS:
    b = B[t]
    v = {"location": P, "y": B["BT-004848"]["y"], "locationConfidence": "low", "v2.placeRating": "low", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "ruling", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
         "year": 200095, "yearLabel": "200,095 CE (assumed: five years before Bad Wolf)", "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "approximate", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateStatus": "ruling", "v2.dateSource": dwhy, "v2.dateRatingReview": "25 Dec 2026: %s." % dwhy, "flags": [x for x in b["flags"] if x not in ("date-assumed", "place-assumed", "placeholder-location")] + ["date-assumed", "place-assumed"]}
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
    led += [[b["title"], b["id"], "place", b["location"], P, TAG, "applied: " + why], [b["title"], b["id"], "date", b["yearLabel"], v["yearLabel"], TAG, "applied: " + dwhy]]
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8")))
for r in Q:
    if r[0] in IDS: r[2:] = ["placed", P, "low", why]
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
