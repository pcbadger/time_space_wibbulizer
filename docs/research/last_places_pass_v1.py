"""Another pass on the entries with no place: six placed from reviews and neighbouring episodes (The Dude, 26 Dec 2026, 09:07). Five of the six are assumptions and say so. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 26 Dec 2026, 09:07)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}; Y["London"] = 1.4
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
F = {
 "BT-001190": ("Earth, place not named", 6, "medium", "review at who-review.com, 2 May 2022: the TARDIS leaves Zoe behind on Earth, where she meets Tom; no town or year is given"),
 "BT-003642": ("Earth, place not named", 6, "low", "assumed: review at Warped Factor, February 2022: the author they meet is from Earth; where they meet is not said"),
 "BT-002913": ("A Sontaran training planet, not named", 12, "low", "assumed: review at Doctor Who Verdict, 3 December 2026: the story turns on an android planet used for Sontaran training; it does not say where the Doctor is in each scene"),
 "BT-007185": ("London", 1, "low", "assumed: review at TARDIS Guide: it picks up where Castaways left off, which is London in 1860; it then moves through time"),
 "BT-006993": ("Geneva, Switzerland", 5, "low", "assumed: it follows Debrief, set at UNIT's Geneva headquarters, and opens with the same people under arrest; no source names its place"),
 "BT-004586": ("Kyloska", 12, "low", "assumed: the last part of a story whose first two parts are on Kyloska; Big Finish's summary names only Gallifrey, as the threatened target"),
}
DT = {"BT-007185": (1860, "1860 CE", "assumed: it picks up where Castaways, set in 1860, left off; it then moves through time")}
rows, led = [], []
for t, (p, band, rate, why) in F.items():
    b = B[t]; fl = [x for x in b.get("flags", []) if x not in ("placeholder-location", "transit-default-unverified", "location-unknown", "place-assumed")] + (["place-assumed"] if rate == "low" else [])
    v = {"location": p, "y": c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 26 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "sourced" if rate == "medium" else "interpolated", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why])
    if t in DT:
        y, lab, dw = DT[t]; fl = [x for x in fl if x != "date-assumed"] + ["date-assumed"]
        v.update({"year": y, "yearLabel": lab, "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "year", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateStatus": "interpolated", "v2.dateSource": dw, "v2.dateRatingReview": "26 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    v["flags"] = fl; rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in F and r[2] != "placed": r[2:] = ["placed", F[r[0]][0], F[r[0]][2], F[r[0]][3]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(F), n, len(rows))
