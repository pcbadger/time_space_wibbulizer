"""The Dude's yes of 24 Dec 2026, 16:23, to six rules for the open PR 162 questions and to retiring true copies.
1 the story's own wiki page beats a stored place or year.  2 several settings: one beat each.  3 title and scene text disagree: the title wins, so the wrong scene text goes.  4 no page on either wiki: the low assumed value stays.
5 the media label follows the wiki.  6 parked beats are not questions.
Places: the band follows the planet rulings already in force (no clue = alien, flagged class-assumed-alien; a human clue = class-lean-human). Rating medium when the page names a place we can class, low when the class or the exact spot is inferred.
Copies: a beat goes only if its master row was added by us because a footnote row already listed the same Doctor in the same story, and it has the same place and date as that footnote's beat. Its cast is merged into the beat that stays.
A repeated footnote ("same Doctor and story, different scene") and two rows from different publications are kept. Run once from the repo root, last."""
import collections, csv, glob, hashlib, json, re, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Page rule (The Dude, 24 Dec 2026, 16:23)"
ALL = [dict(b, F=f) for f in sorted(glob.glob("data/*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"][3:]: b for b in ALL}
M, W, AL, HU = "medium", "low", "class-assumed-alien", "class-lean-human"
PLACE = {  # BT: place, band, rating, flag
 "000666": ("Unnamed planet (Shark Bait)", 12, W, AL), "001209": ("The Edge, Indigo Nebula", 12, W, AL), "001271": ("Svoda, Kraal Vassta", 12, W, AL), "001272": ("Satellite Five, Earth orbit", 7, W), "001410": ("Kreigskind Castle, West Germany", 5, M),
 "001503": ("Gallifrey", 13, W), "001650": ("Renaissance fair, Earth", 6, W), "001696": ("Longmoss House, England", 3, M), "002069": ("Island of St Itmas, Earth", 6, W), "002070": ("Island of St Itmas, Earth", 6, W), "002071": ("Island of St Itmas, Earth", 6, W),
 "002072": ("Island of St Itmas, Earth", 6, W), "003574": ("The Braxiatel Collection", 11, M), "003845": ("Vanguard (planet)", 12, W, AL), "004578": ("Unnamed planet (The Dalek Factor)", 12, W, AL), "004607": ("Oakview, Falk", 11, M), "004609": ("Oakview, Falk", 11, M),
 "004611": ("Oakview, Falk", 11, M), "004618": ("The Diamond Array (space station)", 12, W, AL), "004630": ("Onyx", 12, W, AL), "004649": ("Golgauth", 12, W), "004650": ("Golgauth", 12, W), "004736": ("The Space Museum", 12, W, AL),
 "004841": ("Egypt", 6, M), "005214": ("France", 5, M), "005270": ("The Fluxos Desert, Flexella", 12, W, AL), "005688": ("Paloma Centre", 11, W, HU), "006347": ("Desolate planet in a dying solar system", 12, W, AL), "006361": ("Seventh Transept, The Maldovarium", 12, W),
 "006764": ("Human Town, a test planet", 11, W, HU), "006818": ("Moreton Harwood, Gloucestershire, England", 3, M), "006822": ("A hotel in winter, England", 3, W), "006823": ("A train to London, England", 3, W), "006896": ("Atlantis, Earth", 6, W),
 "007003": ("The Vault, beneath the Angel of the North, Gateshead, England", 3, W), "007004": ("The Vault, beneath the Angel of the North, Gateshead, England", 3, W), "007005": ("Peru", 6, M), "007006": ("The Grey Archive, Earth", 6, W), "007007": ("Buckinghamshire, England", 2, M),
 "007023": ("Saxon Heights, England", 3, W), "007135": ("St Oscar's University, Dellah", 11, M), "007145": ("The Proximan Chain", 11, W, HU), "007153": ("London, England", 1, M), "007157": ("Rigelian ship", 12, W, AL), "007159": ("Gallifrey", 13, M),
 "007160": ("Tellus", 12, W, AL), "007165": ("Trion", 12, W, AL), "007179": ("Africa", 6, M), "007181": ("Amy and Rory's house, London", 1, M), "007283": ("Celestial Intervention Agency facility, Gallifrey", 13, W), "007285": ("Planet in the Warrior's universe", -1, W),
 "007302": ("The DEEP, Earth", 6, W), "000049": ("A christening, Earth", 6, W), "000051": ("A christening, Earth", 6, W), "000211": ("The Doctor's TARDIS", -3, M), "000226": ("Paris, France", 5, W), "001294": ("The Capitol, Gallifrey", 13, W), "001292": ("The Capitol, Gallifrey", 13, W),
 "001299": ("The Capitol, Gallifrey", 13, W), "001298": ("The Matrix", 13, W), "001296": ("Skaro", 12, W), "001843": ("Time Vortex, on the way to an unknown time and place", -3, W), "002477": ("Mother Ship, the asteroid belt", 9, M), "002539": ("The Matrix", 13, M),
 "003558": ("Rome, Italy", 5, M), "003587": ("An uninhabited moon", 12, W), "005646": ("Tomb of the Bear, South America", 6, M), "005721": ("Britzit-247, a British colony", 11, M), "005877": ("Moonbase Laika, the Moon", 8, M), "005965": ("London, England", 1, M),
 "005994": ("Soviet spacecraft in Earth orbit", 7, M), "006629": ("Hamp Town, near London, England", 3, W), "000934": ("Above Sheffield, England", 3, M), "001625": ("UNIT HQ, England", 2, W), "001722": ("Australia", 6, M), "003389": ("Latchford, an English public school", 3, M),
 "005052": ("London, England", 1, M), "005079": ("London, Sea Devil Earth", -1, W), "005224": ("Present-day Earth, several places", 6, W), "005444": ("New York City", 6, M), "005824": ("Burnusta", 12, M), "006049": ("Vale of Iptheus", 11, W), "006216": ("Domed human colony planet", 11, M),
 "006335": ("Wyoming, USA", 6, M), "006336": ("A school in England", 3, M), "006359": ("Seaton Bay, England", 3, M), "006457": ("Container ship Jeden, adrift in space", 12, W), "006521": ("Adamantine", 12, M), "006522": ("The Doctor's TARDIS", -3, M),
 "006691": ("The Dalek Dome", 12, M), "006874": ("Gerrard House, Buckinghamshire, England", 2, M)}
DATE = {  # BT: from, to, rating, basis, plotted year (optional), "A" = assumed
 "001272": (200003, 200003, W, "wiki story page"), "001696": (1896, 1896, M, "Christmas, wiki story page", 1896.98), "004841": (1881, 1881, M, "wiki story page"), "005214": (1064, 1064, M, "wiki story page"), "007302": (2039, 2039, M, "wiki story page"),
 "000226": (2000, 2000, W, "wiki story page"), "002477": (1978, 1982, W, "present day, release year 1980", None, "A"), "003558": (-47, -47, M, "17 December, wiki story page"), "005646": (1934, 1934, M, "wiki story page"),
 "005721": (2200, 2500, W, "human colony; 247 was the planet's number, not a year", None, "A"), "007549": (2200, 2500, W, "human colony; 247 was the planet's number, not a year", None, "A"), "006629": (1301, 1400, W, "the Black Death", None, "A"), "001625": (1971, 1973, W, "UNIT dating, Jo Grant", None, "A"),
 "001722": (1972, 1976, W, "present day, release year 1974", None, "A"), "003389": (2023, 2027, W, "present day, release year 2025", None, "A"), "005830": (2012, 2012, M, "summer, wiki story page", 2012.5), "006180": (2012, 2016, W, "present day, release year 2014", None, "A"),
 "006216": (2200, 2500, W, "human colony", None, "A"), "006691": (2323, 2323, M, "wiki story page"), "006738": (1242, 1242, M, "April, wiki story page", 1242.28), "006879": (2009, 2009, M, "November, wiki story page", 2009.85), "006881": (2009, 2009, M, "September, wiki story page", 2009.7)}
SPLIT = {  # host BT: (place, band, from, to or None for the host's date, what)
 "001696": [("Venice, Italy", 5, 1701, 1800, "Part two: Lupo the mask-maker in Venice"), ("York, England", 3, 1066, 1500, "Part three: medieval York")], "004841": [("London, England", 1, 1801, 1900, "The London scenes")],
 "005214": [("England", 3, 2009, 2009, "The 2009 strand"), ("Bayeux, France", 5, 2061, 2061, "The 2061 strand in Bayeux")], "006896": [("Mars", 9, None, None, "The Mars scenes")], "007005": [("Brazil", 6, None, None, "The Brazil scenes")],
 "007135": [("The Medusa, a spaceship", 11, None, None, "Aboard the Medusa")], "007153": [("Island in the Arctic Circle", 6, None, None, "The Arctic island scenes")],
 "007157": [("Omegon's time bubble", -2, None, None, "Inside Omegon's time bubble")], "007159": [("Zeta Cancri", 12, None, None, "The Zeta Cancri scenes")], "007160": [("Unnamed planet (K9 and the Missing Planet)", 12, None, None, "The unnamed planet")],
 "007165": [("Regal", 12, None, None, "The Regal scenes"), ("England", 3, None, None, "The scenes in England"), ("New Trion", 12, None, None, "The New Trion scenes")], "007179": [("Dorset, England", 3, None, None, "The Dorset scenes"), ("UNIT HQ, England", 2, None, None, "The UNIT HQ scenes")],
 "007181": [("UNIT HQ, London", 1, None, None, "The UNIT HQ scenes")], "007283": [("Unified Skaroan Alliance base", 12, None, None, "The Unified Skaroan Alliance base scenes")], "007302": [("The DEEP, Earth", 6, 2066, 2066, "The 2066 strand")],
 "002477": [("Blackcastle, England", 3, None, None, "Blackcastle, where the Doctor and Sharon are taken from")], "005646": [("London, England", 1, 2009, 2009, "The snowed-in station, December 2009")], "001722": [("Morrax", 12, None, None, "The Morrax scenes")],
 "005824": [("The Harvey family's street, England", 3, 2010, 2014, "The street put back on Earth")],
 "007055": [("Spacecraft in Earth orbit", 7, None, None, "Osgood's strand in space")]}   # the other nine pattern-B stories already have their split beats
TITLE = "001652 001666 002576 002580 002680 003062 003112 003116 003241 003310 003331 003341 003558 003817 005393 005763".split()   # scene text of another story removed
LABEL = {"001666": "~2615 CE (assumed)", "003062": "1070 CE (soon after Hastings, 1066)", "003112": "~3690 CE (assumed)", "003116": "~3640 CE (assumed)", "003341": "2009 CE (assumed: modern city, no year stated)"}
MEDIA = {"007157": ("Novel", "novel"), "007158": ("Novel", "novel"), "007159": ("Novel", "novel"), "007160": ("Novel", "novel"), "007278": ("Film", "tv"), "007281": ("Film", "tv"), "007306": ("Prose", "short"), "007310": ("Prose", "untelevised")}
SAME = {"003063": "003062", "003064": "003062", "003242": "003241", "003559": "003558"}   # copies once the title wins
CATS = {"untelevised", "tv", "audio", "comic", "novel", "short", "stage", "game", "mini"}
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
def coord(place, band):
    k = [b["y"] for b in ALL if b["location"].strip().lower() == place.lower() and (int(b["y"] // 1) == band or band < 0 and b["y"] < 0)]
    if k: return round(statistics.median(k), 3)
    if band == -3: return -2.1 if "tardis" in place.lower() else -3.5
    return {-2: -2.5, -1: -1.3}.get(band) or round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
def when(a):
    lo, hi, rate, why = a[:4]; one = lo == hi; t = yr(lo) if one else "%s to %s" % (yr(lo), yr(hi)); why = ("assumed: " if a[5:] else "") + why
    return {"year": a[4] if len(a) > 4 and a[4] else float(lo) if one else (lo + hi) / 2, "yearLabel": "%s (%s)" % (t, why), "dateConfidence": rate, "v2.yearFrom": None if one else lo, "v2.yearTo": None if one else hi, "v2.datePrecision": "year" if one else "range",
            "v2.dateRating": rate, "v2.dateRatingReview": "24 Dec 2026: %s, %s." % (t, why), "v2.dateStatus": "ruling", "v2.dateSource": TAG + ": " + why}
def where(p, band, rate): return {"location": p, "y": coord(p, band), "v2.locationStatus": "ruling", "v2.locationSource": TAG + ": the story's own wiki page", "v2.placeRating": rate, "v2.placeRatingReview": "24 Dec 2026: the story's own wiki page gives %s." % p}
rows, led, vals, drops = [], [], collections.defaultdict(dict), []
def flags(t): return vals[t].get("flags", B[t].get("flags") or [])
for t, a in DATE.items():
    b = B[t]; f = [x for x in flags(t) if x not in ("date-assumed", "year-placeholder", "year-inferred", "year-interpolated")] + (["date-assumed"] if a[5:] else [])
    vals[t].update(when(a)); vals[t].update({"flags": f, "v2.yearBeforeCorrection": b["yearLabel"]}); led.append([b["title"], b["id"], "date", b["yearLabel"], vals[t]["yearLabel"], TAG, "applied: page rule (rating %s)" % a[2]])
for t, a in PLACE.items():
    b = B[t]; p, band, rate = a[:3]; f = [x for x in flags(t) if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")] + list(a[3:])
    vals[t].update(where(p, band, rate)); vals[t].update({"flags": f, "v2.locationBeforeCorrection": b["location"]}); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: page rule (rating %s)" % rate])
splits = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); taken = {(s["host"], s["n"]) for s in splits}; new = 0
for t, g in SPLIT.items():
    b = B[t]; hv = vals[t]; assert (b["id"], 2) not in taken, t
    for n, (p, band, lo, hi, what) in enumerate(g, 2):
        i = "SPL-%s-%d" % (b["id"], n); v = where(p, band, W); year = hv.get("year", b["year"]); new += 1
        splits.append({"host": b["id"], "n": n, "title": b["title"], "location": p, "y": v["y"], "year": year, "yearLabel": "~%d (placeholder, not a story date)" % year, "band basis": "page rule, 24 Dec 2026", "setting": p, "source": "docs/research/page_rules_v1.py", "page": b["title"], "tier": "wiki story page",
                       "locationConfidence": "low", "dateConfidence": "low", "note": "One beat per setting (The Dude, 24 Dec 2026). %s. Cast copied from the first beat of the story, not scene-checked." % what})
        if lo: v.update(when((lo, hi, W, "wiki setting")))
        else:
            v.update({k: hv[k] if k in hv else b[k] if k in b else b["v2"].get(k[3:]) for k in ("year", "yearLabel", "v2.yearFrom", "v2.yearTo", "v2.datePrecision")}); v.update({"v2.dateRating": W, "v2.dateRatingReview": "24 Dec 2026: shares the date of the story's first beat (owner ruling)."})
        v["event"] = what; v["flags"] = [x for x in flags(t) if not x.startswith("class-") and x not in ("placeholder-location", "date-assumed" if lo else "")]
        if any(b.get(k) for k in ("friends", "companions", "monsters", "foes")): v.update({"v2.castRating": W, "v2.castSource": "INFERRED: the story's cast carried from %s (build guide 3.5); scene evidence overrides it" % b["id"]})
        rows += [[i, k, json.dumps(x, ensure_ascii=False), TAG + ": " + what] for k, x in v.items()]; led.append([b["title"], i, "setting", b["location"], p + ": " + what, TAG, "applied: page rule (new beat)"])
for t in TITLE:
    vals[t].update({"event": None, "note": "The earlier scene text described a different story and was removed: the title wins (The Dude, 24 Dec 2026)."}); led.append([B[t]["title"], B[t]["id"], "scene", B[t].get("event") or "", "scene text removed", TAG, "applied: the title wins"])
for t, x in LABEL.items(): vals[t]["yearLabel"] = x
for t, (m, c) in MEDIA.items():
    f = [x for x in flags(t) if x not in CATS]; vals[t].update({"v2.media": m, "category": c, "flags": [c] + f}); led.append([B[t]["title"], B[t]["id"], "media", B[t]["v2"].get("media") or "", m, TAG, "applied: label follows the wiki"])
# Summer Falls (16:23): "it's a fictional book in universe, but inspired by an actual 11th doctor adventure"
vals["005935"].update({"event": "The Eleventh Doctor adventure that inspired the book Summer Falls", "note": "A real adventure, never shown. The book Summer Falls (BT-005936) is fiction in the Doctor's universe, inspired by it (The Dude, 24 Dec 2026)."})
vals["005936"].update({"note": "A novel that exists as a book in the Doctor's universe, credited there to Amelia Williams. Its story is fiction, inspired by an actual Eleventh Doctor adventure (BT-005935) (The Dude, 24 Dec 2026).", "flags": (B["005936"].get("flags") or []) + ["in-universe-fiction"]})
# true copies
MR = {r["order_group"] + " #" + r["order_position"]: r for r in csv.DictReader(open(D + "master_story_list_v0.1.0.csv", encoding="utf-8-sig"))}
def kind(b):
    r = MR.get(b["v2"].get("masterRow") or ""); return "" if not r else "ours" if r["status"].startswith("mine only") else "footnote" if "footnote" in r["media"] else "listed"
G = collections.defaultdict(list)
for b in ALL: G[(b["storyId"], b["F"], b.get("doctor"), b["year"], b["y"], b["location"])].append(b)
pairs = []
for g in G.values():
    k = [kind(b) for b in g]
    if "ours" in k and "footnote" in k and any(re.search(r"/r\d+", b["id"]) for b in g): pairs += [(b, g[k.index("footnote")]) for b in g if kind(b) == "ours" and b["id"] != "303d-15/r2Fift"]   # The Giggle: the bi-generation and the Fifteenth Doctor's first story are placed separately in editor/chronology.py
split_cast = lambda s: [x.strip() for x in re.split(r"[;,]", s or "") if x.strip()]; order = {None: 0, "unknown": 0, "none": 0, "low": 1, "medium": 2, "high": 3}
for b, a in pairs:
    at = a["v2"]["btId"][3:]; drops.append([b["id"], b["title"], "Copy of %s: same Doctor, story, place and date; our row was added because the footnote row already lists it (The Dude, 24 Dec 2026, 16:23)" % a["v2"]["btId"]]); assert b["v2"]["btId"][3:] not in SPLIT
    for c in ("friends", "foes", "monsters", "companions"):
        if not isinstance(a.get(c) or "", str) or not isinstance(b.get(c) or "", str): continue
        x = split_cast(a.get(c)); add = [y for y in split_cast(b.get(c)) if y not in x and not any(y.startswith(z) for z in x)]
        if add: vals[at][c] = "; ".join(x + add); vals[at]["v2.castMergedFrom"] = b["v2"]["btId"]
    for f in ("dateRating", "placeRating"):
        if order[b["v2"].get(f)] > order[a["v2"].get(f)] and "graphical placeholder" not in b["yearLabel"] and not (f == "placeRating" and at in PLACE or f == "dateRating" and at in DATE): vals[at]["v2." + f] = b["v2"][f]; vals[at]["v2.%sReview" % f] = "24 Dec 2026: rating of the copy %s, now merged." % b["v2"]["btId"]
for t, k in SAME.items(): drops.append([B[t]["id"], B[t]["title"], "Its scene text described another story; with the title it is a copy of BT-%s (The Dude, 24 Dec 2026, 16:23: the title wins)" % k])
gone = {d[0] for d in drops}
for t, v in vals.items():
    if B[t]["id"] not in gone: rows += [[B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
json.dump(splits, open(D + "split_beats_v1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(D + "split_beats_v1.json", "a").write("\n")
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(drops)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(DATE), "dates,", len(PLACE), "places,", new, "new beats,", len(TITLE), "scene texts,", len(MEDIA), "media,", len(pairs), "copies +", len(SAME))
