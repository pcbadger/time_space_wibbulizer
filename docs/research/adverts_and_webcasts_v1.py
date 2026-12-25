"""Adverts and webcasts (The Dude, 25 Dec 2026, 17:11): four placed, Who Is The Master? refiled under the Twelfth Doctor, five retired.
The Tardis Wiki pages for Search Out Space, Who Is The Master? and The Final Battle were read; those for The Passenger and The Eleventh Doctor Returns would not load. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Adverts and webcasts (The Dude, 25 Dec 2026, 17:11)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
rows, led, drops, out = [], [], [], {}
def put(t, place, y, why, date=None, extra=None):
    b = B[t]; fl = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location")]
    v = {"location": place, "y": y, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "ruling", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    led.append([b["title"], b["id"], "place", b["location"], place, TAG, "applied: " + why])
    if date:
        year, lab, prec, rate, dwhy = date
        if rate != "low": fl = [x for x in fl if x != "date-assumed"]
        v.update({"year": year, "yearLabel": lab, "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": prec, "v2.dateRating": rate, "dateConfidence": rate, "v2.dateStatus": "ruling", "v2.dateSource": dwhy, "v2.dateRatingReview": "25 Dec 2026: %s." % dwhy})
        led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dwhy])
    v["flags"] = fl; v.update(extra or {})
    rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); out[t] = ("placed", place, "medium", why)
put("BT-002499", "Australia", c("Australia", 6), "The Dude: Australia, with the Fourth Doctor and the second Romana", (1980.5, "1980 CE", "year", "medium", "The Dude: 1980"))
put("BT-002293", "Gallifrey, outside the Capitol", 13.12, "The Dude: an older Leela outside the Capitol. The Tardis Wiki puts her on a ledge above the fall of Gallifrey, then briefly in the Fourth Doctor's TARDIS", (4063.0, "4063 CE (assumed: the last day of the Time War)", "approximate", "low", "The Dude: late in the Time War; the Tardis Wiki says its last day, which our Time War ruling puts at 4063"))
put("BT-006043", "The Doctor's TARDIS", -2.12, "The Dude: entirely within the TARDIS")
put("BT-007188", "England", c("England", 3), "The Dude: England in the 2020s, with an older Tegan and no Doctor", None, {"v2.doctorsPresent": []})
for t, x in (("BT-003694", "the quiz inside Search Out Space, so the same story; held by BT-003693"), ("BT-004868", "a feature, not a story"), ("BT-004869", "a feature, not a story"), ("BT-006375", "a scene from Death in Heaven; held by BT-006211"), ("BT-006776", "a feature, not a story"), ("BT-005475", "Missy speaks to the Twelfth Doctor's TARDIS, so it belongs to the Twelfth Doctor; the Tenth is only seen in old footage; held by the new entry NEW-12-WITM")):
    b = B[t]; drops.append([b["id"], b["title"], "%s (%s)" % (x, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + x])
h = B["BT-006211"]; src = "The Dude, and the Tardis Wiki page Who Is The Master? (webcast)"
p = D + "added_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw)
J.append({"id": "NEW-12-WITM", "doctor": "12th Doctor", "era": B["BT-005475"]["era"], "title": "Who Is The Master?", "location": "The Twelfth Doctor's TARDIS", "year": 2014.9, "yearLabel": "1014 to 3014 (midpoint)", "y": -2.12, "transit": "vortex", "companions": "", "foes": "Missy",
  "event": "Missy broadcasts to the Twelfth Doctor's TARDIS while he is out", "note": "Missy broadcasts to the Twelfth Doctor's TARDIS while he is out. The Tenth Doctor is seen only in old footage.", "category": "mini", "flags": ["mini", "date-assumed"], "locationConfidence": "medium", "dateConfidence": "low", "hostBeat": h["id"], "after": True,
  "v2": {"masterRow": h["v2"]["masterRow"], "masterGroup": "Twelfth Doctor", "masterOrder": int(h["v2"]["masterRow"].split("#")[1]), "media": B["BT-005475"]["v2"]["media"], "beatSource": "added: refiled from the Tenth Doctor on The Dude's word, 25 Dec 2026, 17:11", "sourceIds": ["NEW-12-WITM"], "doctorsPresent": [], "locationStatus": "ruling", "locationSource": src, "placeRating": "medium", "placeRatingReview": "25 Dec 2026: %s: the console room of the Twelfth Doctor's TARDIS." % src,
    "yearFrom": 1014, "yearTo": 3014, "datePrecision": "range", "dateStatus": "interpolated", "dateSource": "assumed: after Death in Heaven", "dateRating": "low", "dateRatingReview": "25 Dec 2026: no source gives a date; assumed after Death in Heaven, give or take a thousand years.", "masterOrderReview": "25 Dec 2026: assumed; the wiki page says it refers back to Dark Water, so it follows that story.", "castRating": "medium", "castSource": src}})
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=(len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip())) or 1) + ("\n" if raw.endswith("\n") else ""))
rows.append(["NEW-12-WITM", "v2.cls_companionOnly", json.dumps("false"), TAG])   # no Doctor and no companion either
led.append(["Who Is The Master?", "NEW-12-WITM", "story", "Tenth Doctor", "Twelfth Doctor", TAG, "applied: " + src])
cast = [[B[t]["id"], n, "friends", "%s: %s" % (TAG, w), "The Dude's word"] for t, n, w in (("BT-002293", "Leela", "an older Leela; the Tardis Wiki page agrees"), ("BT-007188", "Tegan Jovanka", "an older Tegan"))]
gone = [[B["BT-002499"]["id"], "friends", "Romana I", TAG + ": the companion is the second Romana; the Tardis Wiki infobox agrees"]]
for p, x, nl in ((D + "pass6_cast_additions_v1.csv", cast, "\n"), (D + "cast_removals_v1.csv", gone, "\n"), (D + "beat_corrections_v1.csv", rows, "\n"), (D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in out: r[2:] = list(out[r[0]]); n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(n, len(rows), len(drops))
