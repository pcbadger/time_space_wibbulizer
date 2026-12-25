"""Two pieces from The Brilliant Book 2012, read on the pages The Dude sent from the Internet Archive copy (25 Dec 2026, 15:26). Facts only; no text is copied.
Apply Within, pages 138 and 139 (Closing Time section): the Doctor fills in a job form for the Sanderson & Grainger shop and gives his address as Craig Owens's house in Colchester, the day before he expects to die. So it is set during Closing Time.
The Lesson of the Unholy Water, page 82 (The Almost People section): a Brother Smith, drawn as the Eleventh Doctor, has a monastery's holy well sealed in the early 17th century. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Brilliant Book 2012 (The Dude, 25 Dec 2026, 15:26)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
S = "The Brilliant Book 2012, page %s (screen from The Dude): "
P = {
 "BT-005921": ("Craig Owens's house, Colchester, England", 2, (2011.74, "2011 CE (during Closing Time)", None, None, "year"), S % "138 and 139" + "a job form the Doctor fills in for the shop in Closing Time, giving Craig's house in Colchester as his address. That he writes it there is inferred; the year is Closing Time's"),
 "BT-005890": ("The Well of the Mother's Tears, a monastery in England", 3, (1617.0, "1601 to 1633 (midpoint)", 1601, 1633, "range"), S % "82" + "Brother Smith, drawn as the Eleventh Doctor, has the monastery's well sealed. The page says early 17th century, read as its first third. The section is The Almost People, so it is taken to be the monastery island of that story, which gives England"),
}
rows, led = [], []
for t, (p, band, d, why) in P.items():
    b = B[t]
    v = {"location": p, "y": c(p, band), "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: the story itself", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
         "year": d[0], "yearLabel": d[1], "v2.yearFrom": d[2], "v2.yearTo": d[3], "v2.datePrecision": d[4], "v2.dateRating": "medium", "dateConfidence": "medium", "v2.dateStatus": "researched: the story itself", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s." % why, "flags": [x for x in b["flags"] if x not in ("placeholder-location", "date-assumed", "place-assumed")]}
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
    led += [[b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why], [b["title"], b["id"], "date", b["yearLabel"], d[1], TAG, "applied: " + why]]
b = B["BT-005924"]; w = "The Dude looked through The Brilliant Book 2012 and saw nothing untitled. Our list first had this entry as Three Months, Three Companions., from that book; it was renamed to a number on 23 Dec 2026 because its identity was not settled. That is the title to look for"
rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % w, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + w])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8")))
for r in Q:
    if r[0] in P: r[2:] = ["placed", P[r[0]][0], "medium", P[r[0]][3]]
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
