"""Best guesses for the stories nothing places (The Dude, 26 Dec 2026, 09:38 and 09:43). Run once from the repo root.
Method, in order: 1. the story or book itself, where we hold it (real evidence, rated low); 2. who is in it, and where and when they usually are; 3. what the Doctor is doing or feeling, and when he was like that;
4. where that Doctor was just before and after; 5. nothing at all: in the TARDIS between those two stops.
A guess has NO confidence: its place stays rated 'none', the place name ends in '(best guess)', the entry carries the flag 'best-guess' and v2.bestGuess gives the reason."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 26 Dec 2026, 09:43)"; TAIL = " (best guess)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}; Y.update({"London": 1.4, "The Doctor's TARDIS": -2.12})
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
bad = lambda b: b["v2"].get("placeRating") in ("none", "unknown") or (b.get("location") or "").startswith("Unknown location")
yr = lambda y, lab=None: (y, lab or "%d CE" % y, None, None, "year")
rg = lambda lo, hi: ((lo + hi) / 2, "%d to %d (midpoint)" % (lo, hi), lo, hi, "range")
WAR = rg(3363, 4063); T = "The Doctor's TARDIS"
def between(t):
    b = B[t]; g = b["v2"]["masterGroup"]; o = b["v2"]["masterOrder"]
    G = sorted((x for x in A if x["v2"].get("masterGroup") == g and x["v2"].get("masterOrder") is not None and not bad(x)), key=lambda x: x["v2"]["masterOrder"])
    p = [x["title"] for x in G if x["v2"]["masterOrder"] < o][-1:]; n = [x["title"] for x in G if x["v2"]["masterOrder"] > o][:1]
    return "in the running order it falls " + " and ".join((["after " + p[0]] if p else []) + (["before " + n[0]] if n else []))
END = next(b for b in A if b["title"] == "The End" and b["doctor"] == "1st Doctor")
# step 1: the text or a full summary says something real
REAL = {
 "BT-002406": ("A factory, England", 3, rg(1970, 1989), "Tardis Wiki, Telling Tales: Laurence first met the Fourth Doctor when his old factory was attacked; his friend's fiance is a UNIT corporal, so probably England in the UNIT years"),
 "BT-002408": ("Laurence's home, England", 3, rg(1970, 1989), "Tardis Wiki, Telling Tales: the promise is made to Laurence at home; that page has the Sixth Doctor making it, so the Doctor on this entry may be wrong"),
 "BT-001056": ("Antarctica", 6, yr(2040), "the story text, Short Trips: 2040 (private library, not committed): Ace and Benny meet Stuart in Antarctica in 2040, sent by the Doctor; where the Doctor is is not said"),
}
G = {  # id: (place, band, date or None to keep, reason)
 "BT-003268": ("Near the Gonds' planet", 12, rg(3150, 3250), "the Krotons: the Second Doctor met them with the Gonds about 3200, and the Sixth Doctor's next stop, I.D., is in the 32nd century"),
 "BT-000623": ("Antarctica", 6, yr(1986), "mood: he is looking back on his past lives. He did that in his first season and again just before he regenerated, when he met his first self at the South Pole in 1986 (The Dude, 09:43); our running order already has it there"),
 "BT-000726": ("Deep space, near the end of the universe", 12, (END["year"], "Near the end of the universe", None, None, "year"), "the speaker is a mind as old as the universe and near its own end; the First Doctor's next stop, The End, is at the end of the universe"),
 "BT-001426": ("UNIT HQ, England", 3, rg(1970, 1979), "the Third Doctor early in his exile, when he was usually with UNIT"),
 "BT-001742": ("A Weave spaceship", 12, None, "the Weave live as one with their ships and were on the run in space"),
 "BT-003619": ("Skaro", 12, None, "Davros: Skaro is his home, and where the Seventh Doctor sent the Hand of Omega against him"),
 "BT-003793": ("The Cheetah People's planet", 12, yr(1989), "the Cheetah People and the Master, as in Survival"),
 "BT-003642": ("Earth", 6, None, "the author they meet is from Earth"),
 "BT-004325": ("A world overrun by the Cybermen, not named", 12, None, "the Cybermen of Supremacy of the Cybermen, who overran many worlds at once"),
 "BT-004601": ("Near Gallifrey", 13, WAR, "a Time War scene that mentions Daleks in Kasterborous, where Gallifrey is"),
 "BT-004602": ("Near Gallifrey", 13, WAR, "set in the Time War, which was fought hardest there"),
 "BT-004653": ("Golgauth", 12, None, "the War Doctor's three issues before this one are on Golgauth"),
 "BT-004811": ("The Ruins of Reek, Undertone", 12, None, "Big Finish's page advertises a tour of the place (Chas, 26 Dec 2026, 08:36); whether the Doctor gets there is not said"),
 "BT-005319": ("New New York, New Earth", 12, (B["BT-007669"]["year"], B["BT-007669"]["yearLabel"], None, None, "year"), "New New York is one of the places in the game, the Tenth Doctor knew it well, and his next stop is New Earth"),
 "BT-005189": ("London", 1, rg(2008, 2010), "Donna: when not travelling she is at home in London"),
 "BT-000667": ("A pirate ship, the Caribbean", 6, rg(1650, 1730), "sharks and a pirate ship (Chas, 26 Dec 2026, 08:36): the great age of piracy"),
 "BT-004951": ("Lake Windermere, England", 3, rg(2015, 2019), "eleven strips share this entry; the one with a place is by Lake Windermere"),
 "BT-005758": ("A gathering of his enemies, not named", 12, None, "Daleks, Cybermen, Ood and a Weeping Angel in one spot: nowhere on Earth fits"),
 "BT-005937": ("A jungle, Earth", 6, None, "snakes, a rope bridge, and Silurians and Zygons, who are usually met on Earth"),
 "BT-005898": ("A park, England", 3, rg(2010, 2013), "the Silence were hiding on Earth in his time; the game has a park, a village, a town and a city"),
 "BT-005832": ("London", 1, None, "a letter written in 1843; Victorian London is where he usually is in that century"),
 "BT-005997": ("England", 3, rg(2013, 2017), "a young mother called Tilly, with nothing to suggest another time"),
 "BT-005950": ("The Ponds' home, London", 1, rg(2010, 2012), "he, River, Amy and Rory are watching television together"),
 "BT-005714": ("The Ponds' home, London", 1, rg(2010, 2012), "a photograph of Amy and Rory is on the wall; the same series as No Win, No Fez"),
 "BT-006344": (T, -2.12, None, "the drawing with the poem shows the TARDIS doors"),
 "BT-002608": ("Los Angeles, USA", 6, yr(2017), "Los Angeles is listed for the story, it was made for a Californian convention in 2017, and his next stop is California"),
 "BT-006628": ("Sheffield, England", 3, yr(2020), "Graham looks back on people he has met, so probably at home"),
 "BT-006678": (T, -2.12, yr(2022), "she is cut off and trying to reach Earth; the next episode is in 2022"),
 "BT-006490": ("UNIT Black Archive, London", 1, yr(2026), "the episodes around it in the same game are in the Black Archive"),
 "BT-006713": ("London", 1, yr(2023), "the Fourteenth Doctor spent almost all his short life in London in 2023"),
 "BT-006714": ("221B Baker Street, London", 1, rg(1881, 1903), "the title is a play on Sherlock Holmes"),
 "BT-006752": ("London", 1, yr(2023), "Ruby lives in London and met him in 2023"),
 "BT-006754": ("Rogue's ship, Bath, England", 3, yr(1813), "Rogue's own log, and we only know him in Bath in 1813"),
 "BT-006784": ("The Remembered TARDIS", -2.12, yr(2024), "it happens during Empire of Death, when he was travelling the dead universe in that TARDIS"),
 "BT-006744": ("Madame Tussauds, London", 1, yr(2024), "it was made for Madame Tussauds in 2024"),
 "BT-007305": ("Musee d'Orsay, Paris", 5, rg(2010, 2020), "Dr Black works at the museum; whether the Curator is there is not said"),
 "BT-007310": ("The Matrix, Gallifrey", 13, None, "the Valeyard: the Matrix is where he hid"),
 "BT-000593": ("National Gallery", 1, rg(2013, 2017), "the Curator: that is where he works"),
 "BT-004858": (T, -2.12, yr(2006), "regeneration: the Tenth Doctor's own was in the TARDIS, and it falls beside Born Again"),
 "BT-004859": (T, -2.12, yr(2022), "regeneration: it falls just after the Fourteenth Doctor's own"),
}
WHY = {"BT-000865": "the TARDIS tells the story", "BT-002470": "the Fourth Doctor only introduces the tales", "BT-003086": "a recap of what has happened so far", "BT-004453": "the TARDIS is helpless with them aboard", "BT-004802": "a teaser about the TARDIS", "BT-006526": "a joke about trips in the TARDIS", "BT-004686": "she writes up a diary between trips"}
for b in A:
    t = b["v2"]["btId"]
    if bad(b) and t not in G and t not in REAL: G[t] = (T, -2.12, None, (WHY.get(t) or "no clue to a place, a time or a mood") + "; " + between(t))
assert all(bad(B[t]) or t == "BT-000623" for t in list(G) + list(REAL)), [t for t in list(G) + list(REAL) if not bad(B[t])]
rows, led = [], []
for t, (p, band, dt, why) in list(G.items()) + list(REAL.items()):
    b = B[t]; guess = t in G; v = {}; rate = "none" if guess else "low"; src = ("best guess, no confidence: " if guess else "assumed: ") + why
    fl = [x for x in b.get("flags", []) if x not in ("placeholder-location", "transit-default-unverified", "location-unknown", "place-assumed", "no-setting", "best-guess")] + (["best-guess"] if guess else ["place-assumed"])
    v.update({"location": p + (TAIL if guess else ""), "y": c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 26 Dec 2026: %s." % src, "v2.locationSource": src, "v2.locationStatus": "best guess" if guess else "interpolated", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False})
    if guess: v["v2.bestGuess"] = why
    led.append([b["title"], b["id"], "place", b["location"], v["location"], TAG, "applied: " + src])
    if dt:
        y, lab, lo, hi, prec = dt; fl = [x for x in fl if x not in ("date-assumed", "year-placeholder", "year-unknown")] + ["date-assumed"]
        v.update({"year": y, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": "low", "dateConfidence": "low", "v2.dateStatus": "interpolated", "v2.dateSource": "assumed, with the place: " + why, "v2.dateRatingReview": "26 Dec 2026: assumed, with the place: %s." % why}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: assumed with the place"])
    v["flags"] = fl; rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
with open("docs/research/best_guesses_v1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["beat id", "title", "doctor", "best guess", "date", "why", "kind"])
    for t, (p, band, dt, why) in list(G.items()) + list(REAL.items()): w.writerow([t, B[t]["title"], B[t]["doctor"], p, dt[1] if dt else B[t]["yearLabel"], why, "best guess" if t in G else "assumed, some evidence"])
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8")))
for r in Q:
    if r[0] in REAL: r[2:] = ["placed", REAL[r[0]][0], "low", "assumed: " + REAL[r[0]][3]]
    elif r[0] in G: r[2:] = ["still unknown", "", "none", "best guess on file: docs/research/best_guesses_v1.csv"]
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(G), len(REAL), sum(g[0] == T for g in G.values()))
