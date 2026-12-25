"""Third set of sheet notes (The Dude, 25 Dec 2026, 12:23), and the first batch of titles looked up directly on TARDIS Guide and TARDIS.wiki, the sites he is working from. All pages read 25 Dec 2026. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 12:23)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
G, T = "TARDIS Guide, ", "TARDIS.wiki, "
good = B["BT-005774"]; assert (good["title"], good["year"]) == ("A Good Man Goes to War", 5146)
KEEP = None
# id: place, y, place rating, date, date is assumed, why. date: (year, label, from, to, precision, rating) or KEEP for the range already assumed
P = {
 "BT-006291": ("A doll factory, England", c("A doll factory, England", 3), "medium", (1984.5, "1970 to 1999 (midpoint)", 1970, 1999, "range", "low"), True, G + "Baby Sleepy Face: a doll factory in England. No date there; The Dude: plastic dolls, so probably late 20th century"),
 "BT-004914": ("Garazone Bazaar", 11.44, "medium", KEEP, True, T + "Bizarre Bazaar! (comic story): part 1 is set in the Garazone Bazaar, on the fringes of Orion"),
 "BT-006426": ("Seventh Transept, The Maldovarium", 11.962, "medium", (5146, "~5146 CE (assumed: the time of A Good Man Goes to War)", None, None, "approximate", "low"), True, G + "Bring Me the Head of Dorium Maldovar: the Maldovarium and the Seventh Transept. No date; The Dude: about the time of A Good Man Goes to War, since Dorium does not seem to time travel"),
 "BT-006361": ("Seventh Transept, The Maldovarium", 11.962, "medium", (5146, "~5146 CE (assumed: the time of A Good Man Goes to War)", None, None, "approximate", "low"), True, G + "Bring Me the Head of Dorium Maldovar: the Maldovarium and the Seventh Transept. No date; The Dude: about the time of A Good Man Goes to War, since Dorium does not seem to time travel"),
 "BT-005572": ("Lake District, England", 3.164, "medium", KEEP, True, G + "Evacuation Earth: the Doctor and Amy go to the Lake District to watch humanity leave Earth. No date given"),
 "BT-005573": ("A family starship near the Horsehead Nebula", c("A family starship near the Horsehead Nebula", 11), "medium", KEEP, True, G + "The Mazes of Time: a family starship near the Horsehead Nebula. No date given"),
 "BT-002558": ("Hartlewick, England", c("Hartlewick, England", 3), "medium", (1923.5, "1923 CE (TARDIS Guide)", None, None, "year", "medium"), False, G + "The Hartlewick Horror: Hartlewick, England, in 1923"),
 "BT-004594": ("Gallifrey", 13.4, "low", (3713, "3363 to 4063 (midpoint)", 3363, 4063, "range", "low"), True, G + "The Golden Child: Gallifrey is the only place named; the Time War, so the owner's range for it"),
 "BT-006548": ("ChronosCorp HQ, Earth", c("ChronosCorp HQ, Earth", 6), "medium", KEEP, True, G + "Worlds Collide: ChronosCorp HQ, on Earth in the future; no year given"),
 "BT-006549": ("ChronosCorp HQ, Earth", c("ChronosCorp HQ, Earth", 6), "low", KEEP, True, G + "Worlds Collide: ChronosCorp HQ, on Earth in the future; the page lists the Thirteenth Doctor only, so for the Fifteenth this is the same game's setting"),
 "BT-006550": ("London", 1.44, "medium", (2019.5, "~2019 CE (21st century; its release year is assumed)", None, None, "approximate", "low"), True, T + "The Edge of Time (video game): opens in a London laundrette in the 21st century; plotted at 2019, its release year")}
rows, led, res = [], [], {}
for t, (p, y, pr, d, ad, why) in P.items():
    b = B[t]; v = {"location": p, "y": y, "locationConfidence": pr, "v2.placeRating": pr, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: one outside page", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    fl = [x for x in b["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed")]
    if d:
        fl = [x for x in fl if x not in ("date-assumed", "year-unknown", "year-placeholder")] + (["date-assumed"] if ad else [])
        v.update({"year": d[0], "yearLabel": d[1], "v2.yearFrom": d[2], "v2.yearTo": d[3], "v2.datePrecision": d[4], "v2.dateRating": d[5], "dateConfidence": d[5], "v2.dateStatus": "interpolated" if ad else "researched: one outside page", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s%s." % ("assumed. " if ad else "", why)}); led.append([b["title"], b["id"], "date", b["yearLabel"], d[1], TAG, "applied: " + why])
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
y, l, e = same("BT-004914"); split("BT-004914", 2, "A besieged white castle, beyond a tear in space and time", -1.5, y, l, "medium", "low", T + "Bizarre Bazaar! (comic story)", "part 2, Blood on the Carpet, is set at a white castle reached through a tear in space and time", nod, "Rose Tyler", **e)
y, l, e = same("BT-005572"); split("BT-005572", 2, "SS Lucy Gray, evacuation ship", c("SS Lucy Gray, evacuation ship", 11), y, l, "medium", "low", G + "Evacuation Earth", "the listed location is the evacuation ship SS Lucy Gray, in space", nod, "Amy Pond", **e)
y, l, e = same("BT-005573")
for n, p, yy in ((2, "Telos", 12.41), (3, "Peru", 6.23)): split("BT-005573", n, p, yy, y, l, "medium", "low", G + "The Mazes of Time", p + " is one of the listed locations", nod, "Amy Pond", **e)
y, l, e = same("BT-006550"); W = T + "The Edge of Time (video game)"
split("BT-006550", 2, "Sir Manfred Grayle's home, London", 1.44, 1890.5, "1880 to 1901 (midpoint)", "medium", "low", W, "a scene at Sir Manfred Grayle's home in late Victorian London", "late Victorian; 1880 to 1901 is assumed for that", v2__yearFrom=1880, v2__yearTo=1901, v2__datePrecision="range")
split("BT-006550", 3, "SS Lucia Minor", c("SS Lucia Minor", 11), y, l, "medium", "low", W, "scenes aboard the spaceship SS Lucia Minor", nod, **e)
split("BT-006550", 4, "Temple of the First, Metebelis IV", 12.85, y, l, "medium", "low", W, "the Temple of the First on Metebelis IV", nod, **e)
for t, why in {"BT-004608": G + "The Twilight Enclave: the Time War, with no place listed", "BT-004586": G + "Domain of the Snake: the Time War; Gallifrey is only threatened, and no place is listed", "BT-005189": G + "Déjà Donna: an extra story in a 2023 paperback; no place listed"}.items():
    b = B[t]; rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + why])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); hit = 0
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(len(res), hit, collections.Counter(r[2] for r in R[1:]))
