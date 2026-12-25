"""Entries that carried the place or date of a different story with the same title (The Dude, 25 Dec 2026, 21:27: "Check out the 20 dates please").
Sources: each story's own wiki page, and the story text where it is in the private library (never committed or quoted). Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 21:27)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, X = "Tardis Wiki, the story's own page: ", "the story text (private library, not committed): "
R = lambda lo, hi, why: ((lo + hi) / 2, "%d to %d (midpoint)" % (lo, hi), lo, hi, "range", "low", "assumed: " + why)
wide = lambda y: R(y - 1000, y + 1000, "no source gives a date; a wide range around the release year, %d" % y)
yr = lambda y, src, rate="medium", lab=None, prec="year": (y, lab or "%d CE" % y, None, None, prec, rate, src)
# id: (place, band, rating, why) or None; date or None
F = {
 "BT-004174": (("The Braxiatel Collection", 11, "medium", W + "Braxiatel Collection"), None),
 "BT-002965": (("Proofrock-Mills Intelligence Museum, San Diego, USA", 6, "high", X + "the museum, in San Diego"), yr(3010.6, X + "8 August 3010", "high", "8 August 3010 CE", "day")),
 "BT-005485": (("Delphi, a mini-moon", 12, "medium", W + "the mini-moon of Delphi"), wide(2010)),
 "BT-005061": (("Isqar, an icy planet", 12, "medium", W + "Isqar, with scenes on Earth"), yr(2007, W + "the Earth scenes are in 2007")),
 "BT-003791": (None, R(2292, 2592, "a human colony at war with Earth Reptiles; the default range for human colonies")),
 "BT-002531": (("The Doctor's TARDIS", -2.12, "high", X + "the whole story is aboard the TARDIS, in Moebian space"), None),
 "BT-007106": (("Gallifrey, in an alternate timeline", 13, "medium", W + "Alternative Gallifrey"), (2367.5, "~2367.5 (PLACED: Gallifrey series 5, between Emancipation and Arbitration; plotting proxy, not a story date)", None, None, "approximate", "low", "assumed: placed between its neighbours in Gallifrey series 5")),
 "BT-001338": (("The Time Temple", 12, "medium", W + "Time Temple; its distance is assumed"), wide(1969)),
 "BT-006796": (("The Museum of the Natural World, London", 1, "medium", "TARDIS.wiki and TARDIS Guide: a museum in London"), R(2023, 2027, "TARDIS Guide lists the present day; release year 2025")),
 "BT-005397": (("London", 1, "low", W + "listed only by category, Stories set in London"), R(2007, 2011, "no source gives a date; present-day London, release year 2009")),
 "BT-003621": (("The trenches, France", 5, "medium", W + "the trenches in France, First World War"), (1916.0, "1914 to 1918 (midpoint)", 1914, 1918, "range", "medium", W + "the First World War")),
 "BT-005889": (("A derelict spaceship", 11, "medium", W + "the TARDIS has crashed on a derelict spaceship"), wide(2022)),
 "BT-001630": (("The Doctor's TARDIS", -2.12, "low", "assumed: the game moves through many times and places in the TARDIS; " + W + "no one setting"), R(1013, 3013, "the game moves through many eras; a wide range around the release year, 2013")),
 "BT-001631": (("The Doctor's TARDIS", -2.12, "low", "assumed: the game moves through many times and places in the TARDIS; " + W + "no one setting"), R(1013, 3013, "the game moves through many eras; a wide range around the release year, 2013")),
 "BT-002097": (("A polluted planet, not named", 12, "low", W + "an unnamed planet"), wide(1977)),
 "BT-004143": (("Varney's island, South Pacific", 6, "medium", W + "an island in the South Pacific"), None),
 "BT-005566": (("Smyslov 3", 12, "medium", W + "Smyslov 3"), None),
 "BT-003327": (("The Golden Futures offices", 7, "medium", W + "the Golden Futures company; its distance is assumed"), None),
 "BT-006044": (("A spaceship bound for Earth", 11, "medium", W + "a spaceship, 57th century"), None),
 "BT-003800": (("Morgan Sturgess's office, Earth", 6, "high", X + "the whole story is in and around his office"), R(2050, 2100, "gene therapy was tried early in the same century, so late in the 21st")),
 "BT-000596": (("New Venice (planet)", 11, "medium", W + "New Venice"), R(2470, 2770, "the same planet and range as Hour One, which starts this story")),
 "BT-004948": (("Inside Chloe Webber's drawing, London", 1, "medium", "TARDIS.wiki, the game's own page: he is trapped in Chloe Webber's drawing, during Fear Her"), None),
 "BT-001988": (("A planet in the Sigimund Galaxy", 12, "medium", W + "Sigimund Galaxy"), wide(1977)),
 "BT-001989": (("A planet in the Sigimund Galaxy", 12, "medium", W + "Sigimund Galaxy"), wide(1977)),
 "BT-002516": (("Gateway Nine Zero Zero One, a space station", 11, "high", X + "the Doctor appears at Gateway Nine Zero Zero One"), None),
 "BT-007134": (("Malanoor", 12, "high", X + "Bernice is on Malanoor when it starts; later parts are on Zarjax and Earth"), None),
 "BT-002403": (None, yr(2595.5, X + "opens on 21 June 2595; the scene with this Doctor is not checked", "medium", "June 2595 CE", "month")),
 "BT-004264": (None, R(2006, 2010, "years after a couple queued to see E.T. (1982); release year 2008")),
 "BT-004519": (None, R(2873, 3873, "Time War, next after In the Garden of Death")),
 "BT-001808": (None, R(-3100, -30, "Ancient Egypt; no source gives a year")),
 "BT-004471": (None, wide(2022)), "BT-004473": (None, wide(2022)), "BT-004474": (None, wide(2022)),
 "BT-001977": (None, R(1974, 1978, "his double is an ordinary man of the day; release year 1976")),
 "BT-007376": (None, R(1974, 1978, "his double is an ordinary man of the day; release year 1976")),
 "BT-007377": (None, R(1974, 1978, "his double is an ordinary man of the day; release year 1976")),
 "BT-003823": (("Farringham, Norfolk, England", 3, "high", X + "Hulton College and the town of Farringham, Norfolk"), yr(1914.3, X + "spring 1914; the wiki gives April", "high", "April 1914 CE", "month")),
 "BT-002435": (None, yr(10000000000, X + "the Doctor puts it at about ten billion", "high", "about 10 billion CE", "approximate")),
 "BT-002436": (None, yr(10000000000, W + "about 10,000,000,000; the novel says the same", "high", "about 10 billion CE", "approximate")),
}
rows, led = [], []
for t, (pl, dt) in F.items():
    b = B[t]; fl = list(b["flags"]); v = {}
    if pl:
        p, band, rate, why = pl; fl = [x for x in fl if x not in ("place-assumed", "placeholder-location", "transit-default-unverified", "class-assumed-alien")] + (["place-assumed"] if rate == "low" else [])
        v.update({"location": p, "y": band if band == -2.12 else c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s. The earlier place belonged to another story of the same title." % why, "v2.locationSource": why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False})
        led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why])
    if dt:
        y1, lab, lo, hi, prec, dr, why = dt; fl = [x for x in fl if x not in ("date-assumed", "year-placeholder")] + (["date-assumed"] if why.startswith("assumed") else [])
        v.update({"year": y1, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": dr, "dateConfidence": dr, "v2.dateStatus": "interpolated" if why.startswith("assumed") else "sourced", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s." % why})
        led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + why])
    v["flags"] = fl; rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
h = B["BT-003621"]; i = "SPL-%s-2" % h["id"]; p = D + "split_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw); why = X + "the Doctor meets him in the same pub every Christmas Eve, the last time nearly a century after the war"; note = "Own beat for a separate setting. Source: %s." % why
J.append({"host": h["id"], "n": 2, "title": h["title"], "location": "A pub, London", "y": c("A pub, London", 1), "year": 2010.98, "yearLabel": "2004 to 2018 (midpoint)", "band basis": "setting split, 25 Dec 2026", "setting": "A pub, London", "source": TAG, "page": "Last Christmas (ST short story)", "tier": "title+media", "locationConfidence": "medium", "dateConfidence": "low", "note": note})
v = {"v2.placeRating": "medium", "v2.dateRating": "low", "v2.placeRatingReview": "25 Dec 2026: " + why + ".", "v2.dateRatingReview": "25 Dec 2026: assumed: nearly a century after the war.", "v2.locationSource": why, "v2.dateSource": "assumed: nearly a century after the war", "v2.dateStatus": "interpolated", "v2.dateOffsetDerived": False, "v2.yearFrom": 2004, "v2.yearTo": 2018, "v2.datePrecision": "range", "v2.notes": note, "flags": ["short", "date-assumed"]}
rows.extend([i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([h["title"], i, "setting", "", "A pub, London", TAG, "applied: " + why])
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
print(len(F), sum(1 for x in F.values() if x[0]), sum(1 for x in F.values() if x[1]), len(rows))
