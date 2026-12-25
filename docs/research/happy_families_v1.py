"""Happy Families (The Dude, 25 Dec 2026, 16:29): December 1993, central London. The Tardis Wiki page Untitled (Happy Families) gives a studio as the setting, the Third Doctor as scorer on the game show, and 4 December 1993 as the broadcast date. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Happy Families (The Dude, 25 Dec 2026, 16:29)"
b = next(b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"] if b["v2"]["btId"] == "BT-001811")
P = "A television studio, central London"; y = round(1 + 0.1 + int(hashlib.sha1(P.encode()).hexdigest(), 16) % 80 / 100, 3)
why = "The Dude: central London. The Tardis Wiki page Untitled (Happy Families) gives a studio as the setting, with the Third Doctor as scorer on the game show"
dwhy = "The Dude: December 1993. The Tardis Wiki gives 4 December 1993 as the broadcast date"
v = {"location": P, "y": y, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "ruling", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
     "year": 1993.92, "yearLabel": "December 1993 CE", "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "month", "v2.dateRating": "medium", "dateConfidence": "medium", "v2.dateStatus": "ruling", "v2.dateSource": dwhy, "v2.dateRatingReview": "25 Dec 2026: %s." % dwhy, "flags": [x for x in b["flags"] if x not in ("date-assumed", "place-assumed", "placeholder-location")]}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[b["title"], b["id"], "place", b["location"], P, TAG, "applied: " + why], [b["title"], b["id"], "date", b["yearLabel"], "December 1993 CE", TAG, "applied: " + dwhy]])
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] == "BT-001811": r[2:] = ["placed", P, "medium", why]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(y, n)
