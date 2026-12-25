"""Ten Days of Christmas one fairy tale and one audio (The Dude, 25 Dec 2026, 19:00: carry on with the short stories). Sources: Clive Banks's story guide (clivebanks.co.uk), Doctor Who Verdict reviews, TARDIS Guide and TV Tropes. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 19:00)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
K = "Clive Banks's story guide, Ten Days of Christmas: "
P = [("BT-005437", "An Earth colony outpost, not named", 11, "low", K + "a ship full of vampires lands on an Earth outpost on Christmas Eve; a second review calls it a human space colony", None),
 ("BT-004919", "A hydrocarbon rig on an alien world, not named", 12, "low", K + "the Doctor and Rose arrive on a mining rig on an alien world", None),
 ("BT-005141", "UNIT Moonbase, the Moon", 8, "medium", K + "UNIT's Moonbase in 2183; the Doctor Who Verdict review also has UNIT in 2183 and the Moon", (2183.96, "December 2183 CE", K + "2183; the Doctor Who Verdict review agrees and puts it a week before Christmas")),
 ("BT-004946", "A hidden city in the Brazilian jungle", 6, "medium", K + "the Brazilian jungle and a hidden city there in 1937; TARDIS Guide lists Brazil", (1937.5, "1937 CE", K + "1937, with a short ending in 2045")),
 ("BT-005036", "A planet of flying dinosaurs, not named", 12, "low", K + "a planet of flying dinosaurs; TARDIS Guide has a human colony in the future", None),
 ("BT-005112", "Space Station Ex-Mas 1", 11, "medium", K + "Space Station Ex-Mas 1, a toy factory in space; the Doctor Who Verdict review also has a toy factory in space", None),
 ("BT-005116", "The Grief Collector's mansion", 12, "low", "TV Tropes, Time Lord Fairy Tales: the Grief Collector keeps his jars in his mansion; its world is not given, and that the Doctor goes there is assumed", None),
 ("BT-006382", "The Shadow Proclamation", 11.88, "low", "The Doctor Who Companion review of Run Fast, Be Kind: the Doctor goes to the Shadow Proclamation in this episode; the other settings are not given", None)]
rows, led, out = [], [], {}
for t, place, band, rate, why, date in P:
    b = B[t]; fl = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location")] + (["place-assumed"] if rate == "low" else [])
    v = {"location": place, "y": band if isinstance(band, float) else c(place, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    led.append([b["title"], b["id"], "place", b["location"], place, TAG, "applied: " + why])
    if date:
        y, lab, dw = date; fl = [x for x in fl if x != "date-assumed"]
        v.update({"year": y, "yearLabel": lab, "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "year", "v2.dateRating": "medium", "dateConfidence": "medium", "v2.dateStatus": "sourced", "v2.dateSource": dw, "v2.dateRatingReview": "25 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    v["flags"] = fl; rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; out[t] = ["placed", place, rate, why]
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in out: r[2:] = out[r[0]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(n, len(rows))
