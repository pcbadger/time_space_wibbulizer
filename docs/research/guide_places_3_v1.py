"""Fourth batch of places (The Dude, 25 Dec 2026, 13:53), from TARDIS Guide, TARDIS.wiki and every page of the Tardis Wiki dump that mentions the story. Read 25 Dec 2026. Run once from the repo root, after guide_places_2_v1.py."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 13:53)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, G = "Tardis Wiki, ", "TARDIS Guide, "
KEEP = None
rows, led, res = [], [], {}
omn = W + "Open Mic Night (comic story): the Tenth, Eleventh and Twelfth Doctors take turns on stage. No town or world named; Earth is assumed"
cc = W + "The Doctors Do... Classic Comedy (comic story): the three Doctors go on air at a radio station. No town or world named; Earth is assumed"
# id: place, y, place rating, date, date is assumed, why. date: (year, label, from, to, precision, rating) or KEEP
P = {
 "BT-004247": ("A dead rogue planet", c("A dead rogue planet", 12), "medium", KEEP, True, G + "Lost Amongst the Stars (tardis.guide/story/lost-amongst-the-stars/): the Doctor and his friends explore a dead rogue planet, the main setting"),
 "BT-000592": ("Golgauth", c("Golgauth", 12), "medium", KEEP, True, W + "The Malignant: the Eleventh Doctor is brought to the Overcast homeworld, which is Golgauth, to answer for his crimes; The Then and the Now is cited. The story puts this 900 years after the War Doctor's part; the date is not changed"),
 "BT-002734": ("The Space Citadel", c("The Space Citadel", 12), "medium", KEEP, True, W + "Companion (The First Adventure) and Elixir of Life: the Fifth Doctor steals the invasion plans, and his companion is rescued from the monsters of the Space Citadel. No date given"),
 "BT-003105": ("The Solar System, near Mars", c("The Solar System, near Mars", 9), "low", KEEP, True, "TARDIS.wiki, Crisis in Space (tardis.wiki/wiki/Crisis_in_Space_(novel)): the setting field gives the Solar System, and the threat is a false Phobos, a moon of Mars. No single scene is placed"),
 "BT-005089": ("Howling Hill", c("Howling Hill", 3), "low", KEEP, True, G + "The Horror of Howling Hill (tardis.guide/story/the-horror-of-howling-hill/), and the Tardis Wiki summary: the Doctor and Martha look into the legend of Howling Hill. No country named; England is assumed"),
 "BT-005445": ("A comedy stage, not named", c("A comedy stage, not named", 6), "low", KEEP, True, omn), "BT-005446": ("A comedy stage, not named", c("A comedy stage, not named", 6), "low", KEEP, True, omn), "BT-005447": ("A comedy stage, not named", c("A comedy stage, not named", 6), "low", KEEP, True, omn),
 "BT-005448": ("A radio station, not named", c("A radio station, not named", 6), "low", KEEP, True, cc), "BT-005449": ("A radio station, not named", c("A radio station, not named", 6), "low", KEEP, True, cc), "BT-005450": ("A radio station, not named", c("A radio station, not named", 6), "low", KEEP, True, cc),
 "BT-001582": ("A scientific laboratory, not named", c("A scientific laboratory, not named", 6), "low", KEEP, True, W + "Prologue: The Third Doctor (comic story): the Doctor fights the Master in a scientific laboratory. No town or world named; Earth is assumed"),
 "BT-002418": ("A large mansion, not named", c("A large mansion, not named", 6), "low", KEEP, True, W + "Prologue: The Fourth Doctor (comic story): the Doctor and K9 are attacked by Cybermen in a large mansion. No town or world named; Earth is assumed"),
 "BT-004261": ("A Kubthukian court, not named", c("A Kubthukian court, not named", 12), "low", KEEP, True, W + "Doctor Who and the Adaptation of Death (short story): the Kubthukians kidnap the Doctor as evidence for a trial. Where the court sits is not said; an alien world is assumed"),
 "BT-004538": ("A strange hospital, not named", c("A strange hospital, not named", 12), "low", KEEP, True, G + "Nowhere, Never (tardis.guide/story/nowhere-never/): the Doctor and Alex are patients in a strange hospital. No world named; an alien one is assumed"),
 "BT-000576": ("The cult's planet, not named", c("The cult's planet, not named", 12), "low", KEEP, True, "TARDIS.wiki, Origins (tardis.wiki/wiki/Origins_(comic_story)): the Doctor visits a village on the cult's planet. The planet is not named"),
 "BT-006368": ("The Doctor's TARDIS", c("The Doctor's TARDIS", -2.12), "low", KEEP, True, W + "The Good Companion (comic story) and Gabby Gonzalez: Gabby is set down in the Twelfth Doctor's TARDIS, and Catch a Falling Star picks up from there"),
 "BT-005378": ("The Doctor's TARDIS", c("The Doctor's TARDIS", -2.12), "low", KEEP, True, "TARDIS.wiki, Jobsworth Judoon (tardis.wiki/wiki/Jobsworth_Judoon_(video_game)): the Judoon lock the TARDIS behind a force field and the Doctor must break the codes. His being aboard is inferred"),
 "BT-002772": ("The Doctor's TARDIS", c("The Doctor's TARDIS", -2.12), "low", KEEP, True, W + "Expiry Dating (audio story): Mel gets the Sixth Doctor to fit voicemail to the TARDIS console, and he leaves River a message. His being aboard is inferred"),
 "BT-001788": ("Whitepoint, England", c("Whitepoint, England", 3), "low", (1974.5, "1972 to 1976 (midpoint)", 1972, 1976, "range", "low"), True, G + "Signal S-O-S (tardis.guide/story/signal-s-o-s/): Whitepoint, England is the only exact place listed for a three-page strip set in the present. That the Doctor is there is inferred, and the years are assumed two either side of its release in 1974"),
}
ASSUMED_PLACE = {t for t in P if ", not named" in P[t][0]} | {"BT-005089", "BT-001788"}   # the page describes the setting, but the world, country or presence is ours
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
h = B["BT-004247"]; split("BT-004247", 2, "The Nautilus, spaceship", c("The Nautilus, spaceship", 12), h["year"], h["yearLabel"], "medium", "low", G + "Lost Amongst the Stars (tardis.guide/story/lost-amongst-the-stars/)", "the Doctor and his friends come to the aid of the crew of the Nautilus", "the same year as the rest of the story, from TARDIS.wiki", "Charley Pollard", v2__datePrecision=h["v2"].get("datePrecision"))
for t, why in {"BT-003662": G + "The Necromancers (tardis.guide/story/the-necromancers/): New Starhome is listed, in the future; the Doctor is not shown there", "BT-002913": G + "Merry Christmas, Mr Chimbly (tardis.guide/story/merry-christmas-mr-chimbly/): Earth and Hollybeth are listed; the Doctor is not shown at either", "BT-005141": G + "The Christmas Blessing (tardis.guide/story/the-christmas-blessing/): Earth, Earth orbit and the Moon are listed; the Doctor is not shown at any", "BT-005112": G + "The Big Store (tardis.guide/story/the-big-store/): tagged as a space station in the future; no name", "BT-007185": G + "The End Is the Beginning Is the End (tardis.guide/story/the-end-is-the-beginning-is-the-end/): the Vrexel colony ship and a colony world are mentioned, perhaps from other stories in the set", "BT-004919": G + "Life in Oils: no place listed", "BT-005036": G + "Gifts from Afar: tagged as a human colony; no name", "BT-004946": G + "The Eternal Present: no place listed for the 2023 short story", "BT-005997": G + "In Search of Lost Time: no place listed for the 2015 short story", "BT-003086": G + "The Powers Behind the Throne: a recap, with no place listed"}.items():
    b = B[t]; rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + why])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); hit = 0
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(len(res), hit, collections.Counter(r[2] for r in R[1:]))
