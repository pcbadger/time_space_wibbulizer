"""Comics, short stories and audios with no place (The Dude, 25 Dec 2026, 18:15): 13 placed from the Tardis Wiki dump, TARDIS Guide, reviews and the private text library, plus his ruling on Untitled 0019.
A setting that a source describes but does not name is called "..., not named", rated low and flagged place-assumed. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 18:15)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
G = "TARDIS Guide: "; W = "Tardis Wiki: "; T = "the story text (private library, not committed): "
P = [("BT-006740", "BBC studio, London", 1.21, "medium", "The Dude, 18:15: another case of the Doctor working for the BBC; he introduces BBC programmes", "ruling"),
 ("BT-000608", "The Spar, a stolen spaceship, near Kembel", 12.36, "medium", G + "aboard the Spar, taken from Mavic Chen, between Day of Armageddon and Devil's Planet. The page is for Cloud of Suspicion; the second title in this entry has no source yet", None),
 ("BT-006147", "Haber-Bosch 7", None, "low", G + "Haber-Bosch 7 is the only place listed; that the Doctor is there is assumed", None),
 ("BT-005376", "A space station, not named", 12, "low", W + "the story page has the Doctor answer a distress call from a space station and stay there throughout", None),
 ("BT-005390", "A village, not named", 12, "low", W + "the Doctor finds Leela protecting a village; its world is not given", None),
 ("BT-004263", "Canterbury, England", 3, "medium", W + "Doom's biography page: medieval England, outside Canterbury Cathedral, where Charley calls the Doctor; then a tavern", None),
 ("BT-007254", "A cavern with an ancient altar, not named", 12, "low", T + "the TARDIS lands in a vast cavern with a bloodstained altar; its world is not given", None),
 ("BT-005112", "A space station, not named", 11, "low", G + "a space station in the future; the publisher's blurb for the book mentions a toy factory in space", None),
 ("BT-005036", "A human colony, not named", 11, "low", G + "a human colony in the future", None),
 ("BT-005117", "Earth", 6, "low", G + "Earth is the only place listed; that the Doctor is there is assumed", None),
 ("BT-005645", "A rooftop, not named", 6, "low", W + "the story page ends with the travellers trapped on a rooftop; its world is not given", None),
 ("BT-004594", "A time-locked planet, not named", 12, "low", "a TARDIS Guide review: Susan goes to a time-locked planet; the War Doctor is there too", None),
 ("BT-001190", "The Doctor's TARDIS", -2.12, "low", W + "the Doctor and Jamie are said to be in the TARDIS squash court throughout; where Zoe is, is not stated", None)]
DATE = {"BT-000608": ({"year": 4000.012, "yearLabel": "4000 CE (between Day of Armageddon and Devil's Planet)", "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "year"}, "medium", G + "the year 4000, between Day of Armageddon and Devil's Planet"),
 "BT-004263": ({"year": 1000.0, "yearLabel": "500 to 1500 (midpoint)", "v2.yearFrom": 500, "v2.yearTo": 1500, "v2.datePrecision": "range"}, "low", W + "Doom's biography page: medieval England, no year")}
rows, led, out = [], [], {}
for t, place, y, rate, why, st in P:
    b = B[t]; fl = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location")] + (["place-assumed"] if rate == "low" else [])
    y = c(place, 12) if y is None else c(place, y) if isinstance(y, int) else y
    v = {"location": place, "y": y, "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": st or "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    led.append([b["title"], b["id"], "place", b["location"], place, TAG, "applied: " + why])
    if t in DATE:
        d, dr, dw = DATE[t]; fl = [x for x in fl if x != "date-assumed"]
        v.update(d); v.update({"v2.dateRating": dr, "dateConfidence": dr, "v2.dateStatus": "sourced", "v2.dateSource": dw, "v2.dateRatingReview": "25 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], d["yearLabel"], TAG, "applied: " + dw])
    v["flags"] = fl; rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; out[t] = ["placed", place, rate, why]
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in out: r[2:] = out[r[0]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(n, len(rows))
