"""Third batch of places (The Dude, 25 Dec 2026, 12:41), from TARDIS.wiki pages and from what the Doctors' biography pages in the Tardis Wiki dump say happens in each story. Read 25 Dec 2026. Run once from the repo root, after guide_places_v1.py."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 12:41)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
B_ = "Tardis Wiki, %s Doctor/Biography page, "
KEEP = None
rows, led, res = [], [], {}
# id: place, y, place rating, date, date is assumed, why. date: (year, label, from, to, precision, rating) or KEEP
P = {
 "BT-005574": ("Spaceship Kaydon 36", c("Spaceship Kaydon 36", 12), "medium", KEEP, True, B_ % "Eleventh" + "Vortex Run: the Doctor and Amy arrive on the ship as the vortex hits it; TARDIS.wiki (tardis.wiki/wiki/Vortex_Run_(video_game)) agrees. No date given"),
 "BT-005899": ("Maze of the Dead, Alfava Metraxis", c("Maze of the Dead, Alfava Metraxis", 12), "medium", (5050.5, "5001 to 5100 (midpoint)", 5001, 5100, "range", "low"), True, B_ % "Eleventh" + "Maze of the Dead: the Doctor returns to the maze and makes for the Byzantium; TARDIS.wiki (tardis.wiki/wiki/Maze_of_the_Dead_(video_game)) agrees. The planet and the 51st century are those of The Time of Angels, so the date is assumed"),
 "BT-005143": ("The TARDIS memory core", c("The TARDIS memory core", -2.12), "medium", KEEP, True, B_ % "Tenth" + "Eye of the TARDIS: the Doctor's mind is trapped in the TARDIS memory core. No date given"),
 "BT-005875": ("Sewers, Victorian England", c("Sewers, Victorian England", 3), "medium", (1869.5, "1837 to 1901 (midpoint)", 1837, 1901, "range", "medium"), False, "TARDIS.wiki, The Keys of Time (tardis.wiki/wiki/The_Keys_of_Time_(video_game)): Sontarans have crashed in Victorian England and the Doctor searches the sewers; the years are Victoria's reign"),
 "BT-005250": ("London", 1.44, "medium", (1941, "1940 to 1941 (midpoint)", 1940, 1941, "range", "medium"), False, B_ % "Tenth" + "Doctor In A Dash: the chase passes through the London Blitz, which ran from 1940 to 1941"),
 "BT-001853": ("Earth orbit", c("Earth orbit", 7), "medium", KEEP, True, B_ % "Fourth" + "Dear Humans: the Doctor watches the Earth from orbit. No date given"),
 "BT-000590": ("Golgauth", c("Golgauth", 12), "low", KEEP, True, B_ % "War" + "the Doctor, the Master and the Squire land on Golgauth; The Then and the Now is one of three stories cited for it"),
 "BT-005718": ("Clundanius XI", c("Clundanius XI", 12), "medium", (2011, "1511 to 2511 (midpoint)", 1511, 2511, "range", "low"), True, "Tardis Wiki, Downtime (comic story): the setting field gives Clundanius XI, and the Eleventh Doctor's biography page has him take his companions to a bar there in this story. No date given; assumed, an alien world"),
 "BT-005353": ("A Silurian colony ship", c("A Silurian colony ship", 12), "medium", (3499.5, "3000 to 3999 (midpoint)", 3000, 3999, "range", "low"), True, "Tardis Wiki, Lost in Time (video game), Exodus of the Silurian: the Doctor and Martha come to help a Silurian ship that left Earth in the far future. The years are assumed, the range already used for other far-future stories"),
 "BT-007314": ("Earth", 6.5, "low", KEEP, False, "the listing already on file for its 1943 date describes a war-torn Earth; no exact place"),
 "BT-005226": ("A science convention, Earth", c("A science convention, Earth", 6), "low", KEEP, True, B_ % "Tenth" + "Time Flies: the TARDIS crashes at a science convention. No world named; Earth is assumed"),
 "BT-003103": ("A planet at war, not named", c("A planet at war, not named", 12), "low", KEEP, True, B_ % "Sixth" + "Work is Hell: the Doctor and Peri land in a war fought to stimulate an economy. No world named; an alien one is assumed"),
 "BT-002454": ("Maurice Sullivan's house, Earth", c("Maurice Sullivan's house, Earth", 6), "low", KEEP, True, B_ % "Fourth" + "Christmas with the Plasmavores: the Doctor arrives at Maurice Sullivan's house. No town named; Earth is assumed"),
 "BT-006551": ("A kingdom with slave mines, not named", c("A kingdom with slave mines, not named", 12), "low", KEEP, True, B_ % "Thirteenth" + "The Death List: the Doctor confronts a king and frees his slave mines. No world named; an alien one is assumed"),
 "BT-005741": ("England", c("England", 3), "low", (1968, "1968", None, None, "year", "medium"), False, B_ % "Eleventh" + "Waving Through Time: the Doctor auditions for a Carry On film in 1968. England is assumed, as the films were British"),
}
ASSUMED_PLACE = {"BT-005226", "BT-003103", "BT-002454", "BT-006551", "BT-005741"}   # the page describes the setting, but the world or country is ours
for t, (p, y, pr, d, ad, why) in P.items():
    b = B[t]; v = {"location": p, "y": y, "locationConfidence": pr, "v2.placeRating": pr, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: one outside page family", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    fl = [x for x in b["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed")] + (["place-assumed"] if t in ASSUMED_PLACE else [])
    if d:
        fl = [x for x in fl if x not in ("date-assumed", "year-unknown", "year-placeholder")] + (["date-assumed"] if ad else [])
        v.update({"year": d[0], "yearLabel": d[1], "v2.yearFrom": d[2], "v2.yearTo": d[3], "v2.datePrecision": d[4], "v2.dateRating": d[5], "dateConfidence": d[5], "v2.dateStatus": "interpolated" if ad else "researched: one outside page family", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s%s." % ("assumed. " if ad else "", why)}); led.append([b["title"], b["id"], "date", b["yearLabel"], d[1], TAG, "applied: " + why])
    v["flags"] = fl; rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why])
    if b["v2"]["placeRating"] == "none": res[t] = ["placed", p, pr, why]
S = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); raw = open(D + "split_beats_v1.json", encoding="utf-8").read()
def split(t, n, loc, y, year, lab, pr, dr, src, why, dwhy, cast=None, **extra):
    h = B[t]; i = "SPL-%s-%d" % (h["id"], n); note = "One beat per setting (The Dude, 24 Dec 2026). %s: %s." % (src, why) + (" Cast is from the same page, not checked against the story." if cast else " No cast is recorded for this scene.")
    S.append({"host": h["id"], "n": n, "title": h["title"], "location": loc, "y": y, "year": year, "yearLabel": lab, "band basis": "setting split, 25 Dec 2026", "setting": loc, "source": TAG, "page": src, "tier": "title+media", "locationConfidence": pr, "dateConfidence": dr, "note": note})
    f = {"v2.placeRating": pr, "v2.dateRating": dr, "v2.placeRatingReview": "25 Dec 2026: %s: %s." % (src, why), "v2.dateRatingReview": "25 Dec 2026: %s: %s." % (src, dwhy), "v2.locationSource": src, "v2.dateSource": src + ": " + dwhy, "v2.notes": note, "flags": [h["category"]] + (["date-assumed"] if "assumed" in dwhy else []), **{k.replace("__", "."): x for k, x in extra.items()}}
    if cast: f.update({"friends": cast, "v2.castRating": "low", "v2.castSource": "INFERRED from the page for the whole story (%s); scene presence not checked" % src})
    rows.extend([i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in f.items()); led.append([h["title"], i, "setting", "", "%s, %s" % (loc, lab), TAG, "applied: %s; %s" % (why, dwhy)])
def same(t): b = B[t]; return b["year"], b["yearLabel"], dict(v2__yearFrom=b["v2"]["yearFrom"], v2__yearTo=b["v2"]["yearTo"], v2__datePrecision="range")
nod = "no date is given; assumed, the same range as the rest of the story"
NOD = "no date is given; assumed, the same range as the rest of the story"
y, l, e = same("BT-005250"); src = B_ % "Tenth" + "Doctor In A Dash"; src = src.strip()
split("BT-005250", 2, "The Time Vortex", c("The Time Vortex", -3), y, l, "medium", "low", src, "the chase starts and ends in the Time Vortex, where the Doctor destroys the device", NOD, **e)
split("BT-005250", 3, "New Earth", c("New Earth", 12), 5000000023, "5B + 23 CE (assumed: the time of New Earth)", "medium", "low", src, "the chase passes through New Earth", "no date is given; assumed, the time of the television story New Earth", v2__datePrecision="approximate")
split("BT-005250", 4, "The Moon", c("The Moon", 8), y, l, "medium", "low", src, "the chase passes over the lunar surface", NOD, **e)
y, l, e = 2011, "1511 to 2511 (midpoint)", dict(v2__yearFrom=1511, v2__yearTo=2511, v2__datePrecision="range")
split("BT-005718", 2, "Lujhimene", c("Lujhimene", 12), y, l, "medium", "low", "Tardis Wiki, Running to Stay Still (comic story)", "the setting field gives Lujhimene, and the Eighth Doctor's biography page has the Eleventh attacked there", NOD, **e)
split("BT-005718", 3, "The Doctor's TARDIS", c("The Doctor's TARDIS", -2.12), y, l, "low", "low", "Tardis Wiki, First Rule (comic story)", "the setting field gives the Doctor's TARDIS first", NOD, **e)
led.append([B["BT-005875"]["title"], B["BT-005875"]["id"], "setting", "", "", TAG, "lead, not applied: TARDIS.wiki, The Keys of Time: Bio Lab and Dalek Ship are level names only"])
for t, why in {"BT-005898": "TARDIS.wiki, Escape the Silence (tardis.wiki/wiki/Escape_the_Silence_(video_game)): levels in a park, a village, a town and a city, none named", "BT-005378": "TARDIS.wiki, Jobsworth Judoon (tardis.wiki/wiki/Jobsworth_Judoon_(video_game)): the TARDIS is locked behind a force field; where it is parked is not said", "BT-004778": B_ % "Ninth" + "Robot Rose: the Doctor questions two Roses; no place given", "BT-000576": "TARDIS.wiki, Origins (tardis.wiki/wiki/Origins_(comic_story)): the vortex, a world with three moons and a cult's planet, none named", "BT-006993": "TARDIS.wiki and Tardis Wiki, Shatterpoint: no setting or plot on either page", "BT-005719": "Tardis Wiki, Kill God and Fast Asleep: Golgauth, but in the War Doctor's part, which has its own entries; where the Eleventh Doctor is, is not shown", "BT-006368": B_ % "Twelfth" + "Catch a Falling Star: the talk after Gabby's rescue from the Time Vortex; where they talk is not said"}.items():
    b = B[t]; rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + why])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); hit = 0
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(len(res), hit, collections.Counter(r[2] for r in R[1:]))
