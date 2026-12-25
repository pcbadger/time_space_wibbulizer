"""Fifth batch of places (The Dude, 25 Dec 2026, 14:11): his new sheet note on Worlds Collide, the numbered Untitled entries matched to their wiki pages, and more titles from TARDIS Guide. Each Untitled entry was matched through its place in the release order in master_story_list_v0.1.0.csv. Read 25 Dec 2026. Run once from the repo root, after guide_places_3_v1.py."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 14:11)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, G = "Tardis Wiki, ", "TARDIS Guide, "
KEEP = None
rows, led, res = [], [], {}
yr = lambda a, z, r: ((a + z) / 2 + 0.5, "%d to %d (midpoint)" % (a, z), a, z, "range", r)
# id: place, y, place rating, date, date is assumed, why. date: (year, label, from, to, precision, rating) or KEEP
P = {
 "BT-006741": ("York Castle, Yorkshire", c("York Castle, Yorkshire", 3), "medium", (1739.27, "7 April 1739 CE", None, None, "day", "medium"), False, W + "Untitled (FCBD2024 comic story): the setting field gives York Castle, 7 April 1739; the Doctor and Ruby meet Dick Turpin"),
 "BT-006703": ("The sky above the Western Front", c("The sky above the Western Front", 5), "medium", (1917.5, "1917 CE", None, None, "year", "medium"), False, W + "Untitled (DWM 598 comic story), also called Wild Ride: in part one the TARDIS appears in front of the Red Baron over the Western Front in 1917"),
 "BT-006479": ("A treehouse, Earth", c("A treehouse, Earth", 6), "medium", (1962.5, "1962 CE", None, None, "year", "medium"), False, W + "Untitled (FCBD2022 comic story): the Fugitive Doctor tracks Monstario to four children's treehouse in 1962. The 1963 scene at Totter's Lane is the First Doctor's"),
 "BT-003195": ("The Ratcave", c("The Ratcave", 1), "medium", yr(1984, 1988, "low"), True, W + "Untitled (1986 TV story): the Sixth Doctor introduces Roland Rat: The Series from the Ratcave. London, and the years two either side of the 1986 broadcast, are assumed"),
 "BT-003589": ("A riverside, Earth", c("A riverside, Earth", 3), "medium", yr(1986, 1990, "low"), True, W + "Untitled (1988 TV story): the Seventh Doctor and Ace sit by a river on Earth. The years two either side of the 1988 broadcast are assumed"),
 "BT-003590": ("Greenwich, London", c("Greenwich, London", 1), "medium", yr(1999, 2001, "low"), True, W + "Untitled (DWM 169 short story): the Seventh Doctor walks Ian Chesterton home from the Greenwich observatory at the turn of the millennium; the exact years are assumed"),
 "BT-004950": ("An art gallery, the Moon", c("An art gallery, the Moon", 8), "medium", KEEP, True, W + "Untitled (short story), Doctor Who Storybook 2007: the Doctor and Rose visit an art gallery on the Moon. No date given"),
 "BT-006189": ("On top of the TARDIS, in space", c("On top of the TARDIS, in space", -2.12), "medium", KEEP, True, W + "Untitled (12D comic story): the Doctor and Clara eat chips on top of the TARDIS in space. No date given"),
 "BT-003181": ("A jungle, not named", c("A jungle, not named", 12), "low", KEEP, True, W + "Untitled 3 (The Doctor Who Fun Book comic story): the Doctor and Peri search a jungle for the TARDIS. No world named; an alien one is assumed"),
 "BT-000598": ("A street with a police box, not named", c("A street with a police box, not named", 3), "low", yr(1963, 1967, "low"), True, W + "Untitled (TVC 696 comic story): a police officer stops the Doctor at a police box. England, and the years two either side of its 1965 release, are assumed"),
 "BT-000673": ("A street with a police box, not named", c("A street with a police box, not named", 3), "low", yr(1964, 1968, "low"), True, W + "Untitled (TVC 740 comic story): the Doctor walks into the wrong police box as an officer steps out. England, and the years two either side of its 1966 release, are assumed"),
 "BT-004726": ("Salem Village, Massachusetts", c("Salem Village, Massachusetts", 6), "medium", (1692.5, "1692 CE", None, None, "year", "medium"), False, G + "Doctor Jones (tardis.guide/story/doctor-jones/): Martha is accused of witchcraft in Salem in 1692 and the Ninth Doctor rescues her. The page also lists London; that the rescue is in Salem is inferred"),
 "BT-005055": ("New Colorado", c("New Colorado", 11), "low", KEEP, True, G + "Swarm Enemies (tardis.guide/story/swarm-enemies/): the only place listed, in the future. That the Doctor is there is inferred"),
 "BT-005156": ("A deserted farm, Earth", c("A deserted farm, Earth", 4), "medium", yr(1964, 1976, "low"), True, G + "Windswept (tardis.guide/story/windswept/): a deserted farm on Earth, in the past. The Tardis Wiki has Donna read a newspaper about Harold Wilson, so the years from his first to his last as Prime Minister are assumed"),
 "BT-006146": ("India", c("India", 6), "low", KEEP, True, G + "Jungle Jam (tardis.guide/story/jungle-jam/): the only place listed, in the past; no year. That the Doctor is there is inferred"),
 "BT-006142": ("An alien planet, not named", c("An alien planet, not named", 12), "low", KEEP, True, G + "Robot vs Robot (tardis.guide/story/robot-vs-robot/): an unnamed planet is the only place listed, in the future"),
 "BT-005452": ("Brooklyn, New York", c("Brooklyn, New York", 6), "medium", KEEP, False, G + "Cindy, Cleo and the Magic Sketchbook (tardis.guide/story/cindy-cleo-and-the-magic-sketchbook/): Brooklyn, in the present. The Tardis Wiki says the Doctor is not in it, only drawings of him; the place is the story's"),
}
ASSUMED_PLACE = {t for t in P if ", not named" in P[t][0]} | {"BT-005055", "BT-006146"}   # the page describes the setting, but the world, country or presence is ours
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
src = W + "Untitled (DWM 598 comic story), also called Wild Ride"
split("BT-006703", 2, "Hastings, England", c("Hastings, England", 3), 1066.79, "14 October 1066 CE", "medium", "medium", src, "in part three the Doctor and Donna land in the Battle of Hastings and meet King Harold", "the Battle of Hastings, 14 October 1066; the wiki gives the year", "Donna Noble", v2__datePrecision="day")
split("BT-006703", 3, "The sky above London", c("The sky above London", 1), 1975.0, "1970 to 1979 (midpoint)", "medium", "medium", src, "in part four the TARDIS appears above a snowy London and the creature jumps out", "the wiki gives December 1970-something", "Donna Noble", v2__yearFrom=1970, v2__yearTo=1979, v2__datePrecision="range")
# dates only
def date(t, d, assumed, why):
    b = B[t]; fl = [x for x in b["flags"] if x not in ("date-assumed", "year-unknown", "year-placeholder")] + (["date-assumed"] if assumed else [])
    v = {"year": d[0], "yearLabel": d[1], "v2.yearFrom": d[2], "v2.yearTo": d[3], "v2.datePrecision": d[4], "v2.dateRating": d[5], "dateConfidence": d[5], "v2.dateStatus": "interpolated" if assumed else "researched: one outside page", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s%s." % ("assumed. " if assumed else "", why), "flags": fl}
    rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([b["title"], b["id"], "date", b["yearLabel"], d[1], TAG, "applied: " + why])
date("BT-006548", yr(2017, 2021, "low"), True, "The Dude, sheet note, 25 Dec 2026: present-day Earth; two years either side of its release in January 2019. TARDIS Guide's summary says future Earth; his reading is used")
date("BT-006740", (2024.5, "2024 CE", None, None, "year", "medium"), False, W + "Untitled (2024 TV story): the setting field gives 2024")
DUP = {"BT-006707": "the same strip as Wild Ride (BT-006703): both are the comic in Doctor Who Magazine 598", "BT-006402": "the same strip as Untitled 0016 (BT-006189): both are the backup in Titan's Twelfth Doctor issue 2", "BT-003182": "the same strip as Untitled 0008 (BT-003181): both are Untitled 3 in The Doctor Who Fun Book", "BT-004961": "the same short story as Untitled 0014 (BT-004950): both are Untitled in Doctor Who Storybook 2007"}
Y94 = W + "Untitled (DWY94 comic story): one strip in the Doctor Who Yearbook 1994 with all seven Doctors; no place given"
MORE = {t: Y94 for t in ("BT-000363", "BT-001365", "BT-001458", "BT-002172", "BT-002921", "BT-003197", "BT-003591")}
MORE.update({t: "probable duplicate, waiting for The Dude: " + w for t, w in DUP.items()})
MORE.update({"BT-004951": W + "eleven untitled backup strips share this entry; one is by Lake Windermere (10DY3 3), the rest give no place", "BT-006740": W + "Untitled (2024 TV story): the Doctor introduces BBC programmes; no place given", "BT-002608": G + "The Last Action Figure (tardis.guide/story/the-last-action-figure/): the United Kingdom and Los Angeles are listed; which Doctor is where is not said", "BT-005714": G + "Take a Bow Tie (tardis.guide/story/take-a-bow-tie/): no place listed", "BT-007305": G + "Dr Black (tardis.guide/story/dr-black/): no place listed", "BT-007254": G + "The Feast of the Stone (tardis.guide/story/the-feast-of-the-stone/): no place listed", "BT-006784": G + "The Storyteller's Arrival (tardis.guide/story/the-storytellers-arrival/): the universe ruined by Sutekh, during Empire of Death; no place named", "BT-001973": G + "Mind Snatch (tardis.guide/story/mind-snatch/): Damara, England and the Doctor's cottage in Wales are listed; where he is seen is not said"})
for t, why in MORE.items():
    b = B[t]; rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + why])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); hit = 0
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(len(res), hit, collections.Counter(r[2] for r in R[1:]))
