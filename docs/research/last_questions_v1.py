"""The Dude's answers to the last open questions (24 Dec 2026, 17:12, form of 20 questions and a note). Answers that keep the stored value need no row: The Steward's Story (Eighth), A letter from the Doctor (Tenth).
The Strange Case of the Skinny Man is a feature, not a story: dropped. The Bidding War is only the Ninth Doctor's. The Three Little Sontarans has no Doctor in it: one beat stays, filed beside the Third Doctor for placement only, with doctorsPresent empty.
The Terror of the Umpty Ums is the Thirteenth Doctor's; the wiki adds that she is imagined by the boy, which is noted. Paradox Lost: the beat that spanned both settings becomes the 1910 beat and the separate 1910 beat goes. Run once from the repo root, last."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Last questions (The Dude, 24 Dec 2026, 17:12)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"004865": "A feature, not a story", "004866": "A feature, not a story", "001856": "The Fourth Doctor's story, already there as BT-001855", "004676": "Only the Ninth Doctor is in it (BT-004675)", "004673": "Only the Ninth Doctor is in it (BT-004675)",
        "001568": "No Doctor in it; one beat stays as BT-001567", "006101": "The Thirteenth Doctor's story, already there as BT-006103", "006102": "The Thirteenth Doctor's story, already there as BT-006103", "006104": "The Thirteenth Doctor's story, already there as BT-006103",
        "003516": "The Tenth Doctor's novel, already there as BT-004488", "005666": "London 1910 is now BT-005665"}
PLACE = {"004037": ("Cornwall, England", 3, "medium"), "003134": ("Hyf", 11, "low"), "003176": ("Vespin", 12, "low"), "003342": ("Earth", 6, "low"), "005700": ("Jean's home, England", 3, "low"), "003741": ("Jaxus", 12, "low"), "006103": ("Children's home, England", 3, "low"), "005665": ("London, England", 1, "medium")}
DATE = {"002727": (2025, 2027, "low", "present day, release year 2026", 1), "003169": (8162, 8162, "low", "AHistory estimate", 0), "003741": (2200, 2500, "low", "the future, no year stated", 1), "006483": (2200, 2500, "low", "the future, no year stated", 1), "006201": (2019, 2021, "low", "present day, release year 2020", 1),
        "003342": (2012, 2016, "low", "present day, release year 2014", 1), "005700": (2023, 2027, "low", "present day, release year 2025", 1), "006103": (2018, 2022, "low", "present day, release year 2020", 1), "005665": (1910, 1910, "medium", "wiki story page", 0)}
OTHER = {"001567": {"v2.doctorsPresent": [], "v2.cls_companionOnly": "false", "note": "A Time Lord Fairy Tales story with no Doctor in it (The Dude, 24 Dec 2026). Filed beside the Third Doctor for placement only."},
         "006103": {"note": "The Doctor here is the boy David's imagined Thirteenth Doctor, according to the wiki."}}
def coord(place, band):
    k = [b["y"] for b in B.values() if b["location"].strip().lower() == place.lower() and int(b["y"] // 1) == band]
    return round(statistics.median(k), 3) if k else round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
vals, led = {}, []
for t, (p, band, rate) in PLACE.items():
    b = B[t]; vals.setdefault(t, {}).update({"location": p, "y": coord(p, band), "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": rate, "v2.placeRatingReview": "24 Dec 2026: owner answer. %s." % p, "v2.locationBeforeCorrection": b["location"],
        "flags": [x for x in b.get("flags") or [] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]}); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: owner answer (rating %s)" % rate])
for t, (lo, hi, rate, why, a) in DATE.items():
    b = B[t]; v = vals.setdefault(t, {}); one = lo == hi; txt = "%d CE" % lo if one else "%d CE to %d CE" % (lo, hi); why = ("assumed: " if a else "") + why
    v.update({"year": float(lo) if one else (lo + hi) / 2, "yearLabel": "%s (%s)" % (txt, why), "dateConfidence": rate, "v2.yearFrom": None if one else lo, "v2.yearTo": None if one else hi, "v2.datePrecision": "year" if one else "range", "v2.dateRating": rate, "v2.dateRatingReview": "24 Dec 2026: owner answer. %s, %s." % (txt, why),
              "v2.dateStatus": "ruling", "v2.dateSource": TAG + ": " + why, "v2.yearBeforeCorrection": b["yearLabel"], "flags": [x for x in v.get("flags", b.get("flags") or []) if x not in ("date-assumed", "year-placeholder", "year-inferred", "year-interpolated")] + (["date-assumed"] if a else [])}); led.append([b["title"], b["id"], "date", b["yearLabel"], v["yearLabel"], TAG, "applied: owner answer (rating %s)" % rate])
for t, v in OTHER.items(): vals.setdefault(t, {}).update(v)
rows = [[B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in vals.items() for k, x in v.items()]
rows.append(["GL-11-CALL", "note", json.dumps("The phone call from Trenzalore, made near the end of The Time of the Doctor."), "[Desk Clive, 24 Dec 2026] " + TAG])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, w in DROP.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(DATE), "dates,", len(PLACE), "places,", len(DROP), "retired")
