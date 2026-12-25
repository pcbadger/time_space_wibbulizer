"""Mind Snatch (The Dude, 25 Dec 2026, 14:34): its main setting is the Doctor's cottage in Wales, 1976. He read the strip at classicdoctorwhocomics.wordpress.com/fourth-doctor-comics/. TARDIS Guide lists the cottage in Wales too; the Tardis Wiki gives TV Comic 1287 to 1290, August and September 1976. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Mind Snatch (The Dude, 25 Dec 2026, 14:34)"
b = next(b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"] if b["v2"]["btId"] == "BT-001973")
P = "The Doctor's cottage, Wales"; y = round(4 + 0.1 + int(hashlib.sha1(P.encode()).hexdigest(), 16) % 80 / 100, 3)
why = "The Dude, from the strip (classicdoctorwhocomics.wordpress.com/fourth-doctor-comics/): the main setting is the Doctor's cottage in Wales, 1976. TARDIS Guide (tardis.guide/story/mind-snatch/) lists the cottage too, with England and Damara, which are not placed"
v = {"location": P, "y": y, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "ruling", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
     "year": 1976.5, "yearLabel": "1976 CE", "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "year", "v2.dateRating": "medium", "dateConfidence": "medium", "v2.dateStatus": "ruling", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s." % why, "flags": [x for x in b["flags"] if x not in ("placeholder-location", "date-assumed", "place-assumed")]}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[b["title"], b["id"], "place", b["location"], P, TAG, "applied: " + why], [b["title"], b["id"], "date", b["yearLabel"], "1976 CE", TAG, "applied: " + why]])
p = "docs/research/stand_in_places_v1.csv"; T = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in T:
    if r[0] == "BT-001973": r[2:] = ["placed", P, "medium", why]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(T)
print(y, n)
