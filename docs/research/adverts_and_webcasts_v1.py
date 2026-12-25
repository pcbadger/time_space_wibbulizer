"""Adverts and webcasts (The Dude, 25 Dec 2026, 17:11): four placed, Who Is The Master? refiled under the Twelfth Doctor with its IDs kept, six retired; at 17:41 The Lesson of the Unholy Water joined The Rebel Flesh, and at 17:54 The Story of Aladdin was allowed and placed.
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
put("BT-002293", "Gallifrey, outside the Capitol", 13.12, "The Dude: an older Leela outside the Capitol. The Tardis Wiki puts her on a ledge above the fall of Gallifrey. The Doctor is not in this scene", (4063.0, "4063 CE (assumed: the last day of the Time War)", "approximate", "low", "The Dude: late in the Time War; the Tardis Wiki says its last day, which our Time War ruling puts at 4063"), {"v2.doctorsPresent": []})
put("BT-006043", "The Doctor's TARDIS", -2.12, "The Dude: entirely within the TARDIS")
put("BT-007188", "England", c("England", 3), "The Dude: England in the 2020s, with an older Tegan and no Doctor", None, {"v2.doctorsPresent": []})
put("BT-005890", "England — St John's Monastery island, the Well of the Mother's Tears", B["BT-005769"]["y"], "The Dude, 17:41: the same place as The Rebel Flesh and The Almost People. The Tardis Wiki sets both at St John's Monastery, on an island")
put("BT-001837", "Aladdin's cave, Earth", B["BT-002077"]["y"], "The Dude, 17:54: the Crackerjack pantomime Aladdin (BBC One, 24 December 1974), in which the Third Doctor, played by Terry Walsh, uses the TARDIS to get Aladdin out of a cave. Borderline canon, allowed. Two cast lists credit Walsh as Doctor Who", None,
    {"year": 1050.0, "yearLabel": "800 to 1300 (midpoint)", "v2.yearFrom": 800, "v2.yearTo": 1300, "v2.dateRating": "low", "v2.dateSource": "assumed: the same range as our other visit to Aladdin's cave, The Nobility of Faith (BT-002077)", "v2.dateRatingReview": "25 Dec 2026: no source gives a story date; 1974 is only the broadcast. Assumed: the range used for The Nobility of Faith."})
led.append([B["BT-001837"]["title"], B["BT-001837"]["id"], "date", B["BT-001837"]["yearLabel"], "800 to 1300", TAG, "applied: assumed, the range used for The Nobility of Faith"])
for t, x in (("BT-006771", "The Dude, 17:44: an advert with nothing new"), ("BT-003694", "the quiz inside Search Out Space, so the same story; held by BT-003693"), ("BT-004868", "a feature, not a story"), ("BT-004869", "a feature, not a story"), ("BT-006375", "a scene from Death in Heaven; held by BT-006211"), ("BT-006776", "a feature, not a story")):
    b = B[t]; drops.append([b["id"], b["title"], "%s (%s)" % (x, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + x])
# The same beat, refiled under the Twelfth Doctor with its IDs kept (Chas, round 61), and the short closing scene of The Final Battle as its own beat (The Dude, 17:35: the wiki is right)
w = "The Dude, and the Tardis Wiki page Who Is The Master? (webcast): Missy speaks to the Twelfth Doctor's TARDIS while he is out; the Tenth Doctor is seen only in old footage"
put("BT-005475", "The Twelfth Doctor's TARDIS", -2.12, w, None, {"doctor": "12th Doctor", "era": "Video • TARDIS Index Files", "v2.masterOrderBeforeCorrection": B["BT-005475"]["v2"]["masterOrder"], "v2.masterOrder": 63.5, "v2.doctorsPresent": [], "v2.cls_companionOnly": "false",
    "year": 2014.0, "yearLabel": "1014 to 3014 (midpoint)", "v2.yearFrom": 1014, "v2.yearTo": 3014, "v2.dateRating": "low", "v2.dateSource": "assumed: after Death in Heaven", "v2.dateRatingReview": "25 Dec 2026: no source gives a date; assumed after Death in Heaven, give or take a thousand years."})
led.append(["Who Is The Master?", B["BT-005475"]["id"], "Doctor", "10th Doctor", "12th Doctor", TAG, "applied: " + w])
h = B["BT-002293"]; i = "SPL-%s-2" % h["id"]; W2 = "the Tardis Wiki page The Final Battle (webcast), which The Dude confirmed on 25 Dec 2026, 17:35"; note = "Closing scene: Leela arrives in the Fourth Doctor's TARDIS. Source: %s." % W2
p = D + "split_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw)
J.append({"host": h["id"], "n": 2, "title": h["title"], "location": "The Doctor's TARDIS", "y": -2.12, "year": h["year"], "yearLabel": h["yearLabel"], "band basis": "setting split, 25 Dec 2026", "setting": "The Doctor's TARDIS", "source": TAG, "page": "The Final Battle (webcast)", "tier": "title+media", "locationConfidence": "medium", "dateConfidence": "low", "note": note})
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
v = {"friends": "Leela", "v2.castRating": "medium", "v2.castSource": W2, "v2.placeRating": "medium", "v2.dateRating": "low", "v2.placeRatingReview": "25 Dec 2026: %s." % W2, "v2.dateRatingReview": "25 Dec 2026: the Fourth Doctor's own time; no source gives a date, so the earlier assumed range is kept.", "v2.locationSource": W2, "v2.dateSource": "assumed: after The Perfect Prisoners", "v2.yearFrom": h["v2"]["yearFrom"], "v2.yearTo": h["v2"]["yearTo"], "v2.notes": note, "flags": ["mini", "date-assumed"]}
rows.extend([i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([h["title"], i, "setting", "", "The Doctor's TARDIS", TAG, "applied: " + note])
with open(D + "beat_moves_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([B["BT-005475"]["id"], B["BT-006211"]["id"], "after", TAG + ": the wiki page refers back to Dark Water, so it follows that story"])
cast = [[B[t]["id"], n, "friends", "%s: %s" % (TAG, w), "The Dude's word"] for t, n, w in (("BT-002293", "Leela", "an older Leela; the Tardis Wiki page agrees"), ("BT-007188", "Tegan Jovanka", "an older Tegan"))] + [[B["BT-005475"]["id"], "Missy", "foes", TAG + ": Missy speaks throughout; the Tardis Wiki page agrees", "The Dude's word and the wiki page"]]
gone = [[B["BT-002499"]["id"], "friends", "Romana I", TAG + ": the companion is the second Romana; the Tardis Wiki infobox agrees"]]
for p, x, nl in ((D + "pass6_cast_additions_v1.csv", cast, "\n"), (D + "cast_removals_v1.csv", gone, "\n"), (D + "beat_corrections_v1.csv", rows, "\n"), (D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in out: r[2:] = list(out[r[0]]); n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(n, len(rows), len(drops))
