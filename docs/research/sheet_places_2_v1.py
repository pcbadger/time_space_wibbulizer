"""Second set of notes The Dude added to the sheet "Stories without places or dates" (read 25 Dec 2026, 11:49). Each was checked against the page he linked, or our copy of it. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Sheet places 2 (The Dude, 25 Dec 2026, 11:49)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
coord = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, T, F = "Tardis Wiki (local dump), ", "TARDIS.wiki, ", "Tardis Wiki, "
art = B["BT-005688"]; assert (art["title"], art["location"]) == ("The War of Art", "Paloma Centre")
# id: place, y, place rating, date (year, label, from, to, precision, rating) or None, assumed place, assumed date, why
P = {
 "BT-006541": ("England", 3.4, "low", (2021, "2021 CE (assumed: present day; released July to September 2021)", None, None, "year", "low"), True, True, "The Dude: given all the clues, probably England in 2021. " + F + "#FindTheDoctor (series): the clues ran on real websites in 2021 and led to A Message from the Doctor; no page gives a setting"),
 "BT-006622": ("A hospital, England", coord("A hospital, England", 3), "low", (2020.5, "2020 CE (set during 2020)", None, None, "year", "medium"), False, False, "The Dude: hospital, England, 2020. The French Doctor Who wiki, 2020: The Movie: a hospital in the United Kingdom, 2020; England is his reading"),
 "BT-005536": ("Shakespeare's lodgings, London", 1.4, "low", (1599, "1585 to 1613 (midpoint)", 1585, 1613, "range", "low"), False, True, T + "Sonnet (The Vampire Chronicles): the Doctor tells Shakespeare about Venice over drinks in his lodgings. The page names neither the city nor a year; both are assumed from his London years, about 1585 to 1613"),
 "BT-005689": ("Paloma Centre", art["y"], "low", (art["year"], "3110 CE (at the same time as The War of Art)", None, None, "year", "low"), False, False, T + "Amy's History Hunt (video game): follows Amy during The War of Art, which is at the Paloma Centre in 3110 (BT-005688). It begins in the TARDIS and ends at a gallery vault"),
 "BT-006547": ("London", 1.44, "medium", (2024.5, "2020 to 2029 (midpoint)", 2020, 2029, "range", "medium"), False, False, T + "An Unlikely Heist (HM story): London in the 2020s is the main setting; The Dude: present day"),
 "BT-006505": ("An unnamed alien planet", coord("An unnamed alien planet", 12), "medium", None, False, False, T + "And Introducing... (comic story): the Doctor steps out onto an unnamed alien planet; one wordless page, no date, so the assumed range stays")}
rows, led, res = [], [], {}
for t, (p, y, pr, d, ap, ad, why) in P.items():
    b = B[t]; assert b["v2"]["placeRating"] == "none", t
    v = {"location": p, "y": y, "locationConfidence": pr, "v2.placeRating": pr, "v2.placeRatingReview": "25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: one wiki page", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    fl = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location", "location-unknown")]
    if d:
        fl = [x for x in fl if x not in ("date-assumed", "year-placeholder")]
        v.update({"year": d[0], "yearLabel": d[1], "v2.yearFrom": d[2], "v2.yearTo": d[3], "v2.datePrecision": d[4], "v2.dateRating": d[5], "dateConfidence": d[5], "v2.dateStatus": "researched: one wiki page" if not ad else "interpolated", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s%s." % ("assumed. " if ad else "", why), "v2.yearBeforeCorrection": b["yearLabel"]}); led.append([b["title"], b["id"], "date", b["yearLabel"], d[1], TAG, "applied: " + why])
    v["flags"] = fl + (["date-assumed"] if ad else []) + (["place-assumed"] if ap else [])
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why]); res[t] = ["placed", p, pr, why]
b = B["BT-001619"]; why = "The Dude: essentially clips from earlier episodes. " + W + "Doctor Who: 50 Years (TV story): the one-minute 2013 anniversary trailer, which sweeps through every Doctor with stand-ins; the wiki counts it as invalid and gives no setting"
v = {"location": "No setting (trailer)", "locationConfidence": "low", "v2.placeRating": "low", "v2.locationStatus": "ruling", "v2.locationSource": why, "v2.placeRatingReview": "25 Dec 2026: %s." % why, "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False, "flags": [x for x in b["flags"] if x != "place-assumed"] + ["no-setting"]}
rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; led.append([b["title"], b["id"], "place", b["location"], v["location"], TAG, "applied: " + why]); res["BT-001619"] = ["no setting", v["location"], "low", why]
for t, why in {"BT-003860": "The Dude: from the charity anthology Perfect Timing. " + F + "Perfect Timing (1998): Ascension is by Stephen Graves; no Doctor or setting is given", "BT-005921": "The Dude cannot find it. Tardis Wiki, The Brilliant Book 2012 (published 13 October 2011): item 48 of the contents, between the Closing Time pages and The Fabulous, Fantastic Gallery of Characters; title only, nothing on what it is or where it is set. The book itself has not been seen", "BT-006344": "a poem; The Dude will check his copy"}.items():
    rows.append([B[t]["id"], "v2.placeRatingReview", json.dumps((B[t]["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([B[t]["title"], B[t]["id"], "place", B[t]["location"], B[t]["location"], TAG, "still unknown: " + why])
S = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); raw = open(D + "split_beats_v1.json", encoding="utf-8").read(); h = B["BT-006547"]; pg = "An Unlikely Heist (HM story)"
for n, loc, y, year, lab, what in ((2, "Satellite Five, Earth orbit", 7.12, 199909, "199,909 CE (wiki setting)", "Satellite Five in 199909"), (3, "Central Park, Manhattan, New York", 6.17, 1932.62, "14 August 1932 CE (wiki setting)", "Manhattan on 14 August 1932; the Varga plant page puts the scene in Central Park")):
    note = "One beat per setting (The Dude, 24 Dec 2026). %s%s: the setting lines give %s. No separate cast is recorded for this scene." % (T, pg, what); i = "SPL-%s-%d" % (h["id"], n)
    S.append({"host": h["id"], "n": n, "title": h["title"], "location": loc, "y": y, "year": year, "yearLabel": lab, "band basis": "setting split, 25 Dec 2026", "setting": what, "source": TAG, "page": pg, "tier": "title+media", "locationConfidence": "medium", "dateConfidence": "medium", "note": note})
    for k, x in (("v2.placeRating", "medium"), ("v2.dateRating", "medium"), ("v2.placeRatingReview", "25 Dec 2026: %s%s: %s." % (T, pg, what)), ("v2.dateRatingReview", "25 Dec 2026: %s%s: %s." % (T, pg, what)), ("v2.locationSource", T + pg), ("v2.dateSource", T + pg), ("v2.notes", note), ("flags", ["game"])): rows.append([i, k, json.dumps(x, ensure_ascii=False), TAG])
    led.append([h["title"], i, "setting", "", "%s, %s" % (loc, lab), TAG, "applied: " + what])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); hit = 0
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(len(res), hit, collections.Counter(r[2] for r in R[1:]))
