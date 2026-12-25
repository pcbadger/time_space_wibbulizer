"""Review of PR 180 (Chas, 25 Dec 2026, 08:05): the 121 entries marked "no setting" by type are judged one title at a time. Evidence is each title's Tardis Wiki page or the pages that cite it. No evidence means back to unknown.
Also: evidence for the four low-rated places, and what the retired copies held. Run once from the repo root, after false_guardian_v1.py. The Dude, 25 Dec 2026, 08:23: "start on the other stuff please"."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Stand-in places (The Dude, 25 Dec 2026, 07:46): no-setting review"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
P = "its wiki page: "
KEEP = {"Whotopia: The Ultimate Guide to the Whoniverse": ("reference work", "cited across the wiki as a guidebook to its subjects"), "The Time Lord Letters": ("letters", P + "a collection of over 100 letters and notes"), "The Secret Lives of Monsters": ("reference work", P + "an expose of alien activity, not a scene"), "The Guide to the Dark Times": ("reference work", P + "a newspaper reporting on the Dark Times"),
        "The Dangerous Book of Monsters": ("reference work", P + "a spotter's guide written by the Doctor"), "The Complete History of the Doctor": ("reference work", P + "the Doctor recalls his whole life"), "How to be a Time Lord": ("reference work", P + "a guidebook with the Doctor's notes"), "The Official Doctionary": ("reference work", P + "a dictionary"), "The Gold Archive: Invasions of Earth: A Secret History": ("reference work", "cited on the wiki as a history of past invasions"),
        "Meet the Fam": ("reference work", P + "profiles introducing the Annual"), "Who is Dr Who?": ("character notes", P + "a character piece with no scene"), "I'm The Doctor!": ("notes", P + "notes taped into a book"), "Hamlet's Soliloquy": ("notes", P + "an annotated manuscript"), "The Tempest – A Work in Progress": ("notes", P + "working notes in two hands"),
        "Friend Ship": ("poem", P + "a list of companions"), "Retiring": ("poem", P + "the Doctor's thoughts, no scene"), "The Eight Doctors of Christmas": ("poem", P + "one verse on each Doctor"), "Have You Seen...?": ("poem", P + "missing-person posters, no scene"), "Worlds Apart": ("game", P + "a trading card game"), "The Game of Time & Space": ("game", P + "a board game across seventy planets"),
        "The Interactive Electronic Board Game": ("game", "cited on the wiki as a board game"), "The Time Travelling Action Game": ("game", "listed on the wiki as a board game"), "Coding with the Thirteenth Doctor": ("game", P + "a coding tool"), "Introducing Doctor Who: Redacted": ("promo", P + "the Doctor's voice in a transmission, no place given"), "Secrets of Regeneration": ("feature", "cited on the wiki as a feature about regeneration"), "Super Sonic": ("feature", "cited on the wiki as a feature about the sonic screwdriver"),
        "The TARDIS Inside Out": ("feature", "cited on the wiki as a feature"), "TARDIS Data File: Ruby Sunday": ("feature", "one of the Data File series, which the wiki lists as features"), "TARDIS Data File: The Doctor": ("feature", "one of the Data File series, which the wiki lists as features")}
PLACE = {"A Simple Truth": ("The Tower of Rassilon, Gallifrey", 13.5, "medium", P + "the Doctor makes his way through the Tower"), "Which is the Thirteenth Doctor's sonic screwdriver?": ("Skaro", 12.337, "medium", "the Thirteenth Doctor's biography page: she asks the question while on Skaro"), "United we stand, 2m apart": ("A green room", 6.5, "low", P + "the setting line says green room"), "Radio Times": ("The Doctor's TARDIS", -2.12, "low", P + "the setting line says outside the TARDIS"),
         "A Message from the Doctor": ("The Doctor's TARDIS", -2.12, "medium", "the Thirteenth Doctor's biography page: she replies from the TARDIS while outmanoeuvring a warfleet"),
         "Festive Thirteenth Doctor Yule Log": ("A cabin", 6.5, "low", "the Thirteenth Doctor's biography page: she is staying in a cabin")}
S = {t: b for t, b in B.items() if "no-setting" in (b.get("flags") or [])}; assert len(S) == 121; assert set(KEEP) | set(PLACE) <= {b["title"] for b in S.values()}, (set(KEEP) | set(PLACE)) - {b["title"] for b in S.values()}
rows, led, res = [], [], []
def put(t, v): rows.extend([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
for t, b in S.items():
    n = b["title"]; base = [x for x in b["flags"] if x != "no-setting"]
    if n in KEEP: k, why = KEEP[n]; v = {"location": "No setting (%s)" % k, "v2.placeRatingReview": "25 Dec 2026: no setting; %s." % why}; out = "no setting"
    elif n in PLACE: p, y, r, why = PLACE[n]; v = {"location": p, "y": y, "locationConfidence": r, "v2.placeRating": r, "v2.locationStatus": "researched", "v2.unknownLocationProxy": False, "v2.placeRatingReview": "25 Dec 2026: %s." % why, "flags": base}; out = "placed"
    else: why = "nothing found says whether it has a setting"; v = {"location": b["v2"]["locationBeforeCorrection"], "v2.placeRating": "none", "v2.locationStatus": "inferred", "v2.placeRatingReview": "25 Dec 2026: %s; back to unknown." % why, "flags": base}; out = "still unknown"
    v["v2.locationSource"] = TAG + ": " + why; put(t, v); res.append((b["v2"]["btId"], out, v["location"] if out != "still unknown" else "", v.get("v2.placeRating", "low"), why)); led.append([n, b["id"], "place", b["location"], v["location"], TAG, "applied: %s; %s" % (out, why)])
# the four low-rated places
def ev(t, why, rate=None, out="placed"):
    v = {"v2.locationSource": TAG + ": " + why, "v2.placeRatingReview": "25 Dec 2026: %s." % why}
    if rate: v.update({"v2.placeRating": rate, "locationConfidence": rate})
    put(t, v); res.append((B[t]["v2"]["btId"], out, B[t]["location"], rate or B[t]["v2"]["placeRating"], why))
ev("004568", "Tardis Wiki, War Doctor biography, Veklin and Tamasan pages, all citing this story: the generator, the Daleks and the escape are on Tharius", "medium")
ev("004261", "its Tardis Wiki summary: Ari and the Doctor are taken by the Kubthukians and put on trial, which is the story's frame; no source found names where the court sits")
ev("005782", "Tardis Wiki, Analysis Lessons page: the Elysium was the most prominent location within this stage experience; whether it lies on Earth is not stated")
t = "005783"; why = "the evidence is for the stage experience, not for this entry"; o = B[t]; put(t, {"location": o["v2"]["locationBeforeCorrection"], "y": B["005782"]["y"], "v2.placeRating": "none", "v2.locationStatus": "inferred", "v2.unknownLocationProxy": False, "v2.locationSource": TAG + ": " + why, "v2.placeRatingReview": "25 Dec 2026: %s; back to unknown." % why}); res.append((o["v2"]["btId"], "still unknown", "", "none", why))
# cast source carried from the retired copy
put("005157", {"v2.pass2Cast": "carried from the retired copy BT-005197: Tardis Wiki, Appendix - The Last Will (short story), infobox cast"}); put("002289", {"flags": [x for x in B["002289"]["flags"] if x != "placeholder-location"]})
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8"))); X = {r[0]: r for r in res}
for r in R:
    if r[0] in X: r[2:] = list(X[r[0]][1:])
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
import collections; print(collections.Counter(r[2] for r in R[1:]), "| unknown again:", sorted({b["title"] for b in S.values()} - set(KEEP) - set(PLACE)))
