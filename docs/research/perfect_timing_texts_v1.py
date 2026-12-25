"""Perfect Timing, read in full (The Dude sent both books, 25 Dec 2026, 20:48). The texts stay in the private library and are not committed or quoted.
Nine of our ten Perfect Timing stories are in book one; Time Ruins is in neither book. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 20:48)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
T = "the story text, Perfect Timing (private library, not committed): "
rows, led, out = [], [], {}
def put(t, place, y, rate, why, date=None, extra=None):
    b = B[t]; new = place != b["location"]; fl = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location")]
    v = {"location": place, "y": y, "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s%s." % (T, why), "v2.locationSource": T + why, "v2.locationStatus": "sourced", "v2.unknownLocationProxy": False}
    if new: v["v2.locationBeforeCorrection"] = b["location"]
    led.append([b["title"], b["id"], "place", b["location"], place, TAG, ("applied: " if new else "confirmed: ") + T + why])
    if date:
        y1, lab, lo, hi, prec, dr, dw = date; fl = [x for x in fl if x != "date-assumed"] + (["date-assumed"] if dr == "low" else [])
        v.update({"year": y1, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": dr, "dateConfidence": dr, "v2.dateStatus": "sourced" if dr == "high" else "interpolated", "v2.dateSource": dw, "v2.dateRatingReview": "25 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    v["flags"] = fl; v.update(extra or {}); rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); out[t] = ["placed", place, rate, T + why]
put("BT-004008", "New Sotheby's, an auction house", c("New Sotheby's, an auction house", 12), "high", "the whole story is one sale at New Sotheby's; its world is not given, so the distance is assumed", (5000000000, "about 5 billion CE (assumed: just after the end of the Earth)", None, None, "approximate", "low", "assumed: the Doctor has just watched the Earth die, and The End of the World puts that at 5 billion"))
put("BT-003246", "The Bi-Al Foundation, asteroid K4067", 10.19, "high", "the Doctor takes Grant there near the start and leaves him there at the end; other settings are separate beats", (5000.0, "4900 to 5100 (midpoint)", 4900, 5100, "range", "low", "assumed: around The Invisible Enemy (5000), where the Foundation is first seen; the story gives no date"), {"friends": "Grant Markham"})
put("BT-000963", "Venus", B["BT-000963"]["y"], "high", "Pole Island on Venus, among living Venusians", (-3000000000, "about 3 billion BC (assumed: the age of the Venusians)", None, None, "approximate", "low", "assumed: the native Venusians are alive, as in Venusian Lullaby by the same author, which our data has at 3 billion BC; the old 2050 to 2200 took the planet for a human colony"))
put("BT-003132", "Melkos 3", B["BT-003132"]["y"], "high", "Melkos III, where a colony has vanished")
put("BT-003245", "Santaland, Norwegian Lapland", c("Santaland, Norwegian Lapland", 5), "high", "the Santaland centre is in Norwegian Lapland", (2044.0, "2034 to 2054 (midpoint)", 2034, 2054, "range", "low", "assumed: people arrive by T-Mat, so near The Seeds of Death (2044); three days before Christmas Eve, no year given"))
put("BT-003860", "Temple of In'sav'aar", B["BT-003860"]["y"], "high", "the temple city of In'sav'aar")
put("BT-004063", "Dellah", B["BT-004063"]["y"], "high", "Bernice's rooms and the university on Dellah")
put("BT-002837", "The Doctor's TARDIS", B["BT-002837"]["y"], "high", "every scene is aboard the TARDIS; other places are only shown")
put("BT-002514", "A council estate, Britain", B["BT-002514"]["y"], "medium", "a hypermarket, a block of flats and a church on an estate; Britain is inferred", (2003.2, "March 2003 CE", None, None, "month", "high", T + "a calendar on the wall shows March 2003"))
h = B["BT-003246"]; p = D + "split_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw)
for n, place, y, rate, why in ((2, "A Chelonian cruiser, in space", c("A Chelonian cruiser, in space", 11), "medium", "the TARDIS lands on a Chelonian cruiser"), (3, "The Matrix", 13.28, "high", "the Doctor goes into the Matrix to look for his lost memories"),
    (4, "Kapteyn City", c("Kapteyn City", 12), "high", "the Doctor and Grant visit the marketplace of Kapteyn City; the distance is assumed"), (5, "Obsidian, a Silurian city, Earth", c("Obsidian, a Silurian city, Earth", 6), "low", "the Doctor visits a Silurian leader; that this is in Obsidian, and on Earth, is assumed")):
    i = "SPL-%s-%d" % (h["id"], n); note = "Own beat for a separate setting. Source: %s%s." % (T, why)
    J.append({"host": h["id"], "n": n, "title": h["title"], "location": place, "y": y, "year": h["year"], "yearLabel": h["yearLabel"], "band basis": "setting split, 25 Dec 2026", "setting": place, "source": TAG, "page": "Perfect Timing, Schrodinger's Botanist", "tier": "title+media", "locationConfidence": rate, "dateConfidence": "low", "note": note})
    v = {"friends": "Grant Markham", "v2.castRating": "high", "v2.castSource": T + "Grant is there", "v2.placeRating": rate, "v2.dateRating": "low", "v2.placeRatingReview": "25 Dec 2026: %s%s." % (T, why), "v2.dateRatingReview": "25 Dec 2026: the story gives no date for this scene; the entry's earlier assumed range is kept.", "v2.locationSource": T + why, "v2.dateSource": "assumed", "v2.yearFrom": h["v2"]["yearFrom"], "v2.yearTo": h["v2"]["yearTo"], "v2.notes": note, "flags": ["short", "date-assumed"] + (["place-assumed"] if rate == "low" else [])}
    rows.extend([i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([h["title"], i, "setting", "", place, TAG, "applied: " + T + why])
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
s, host = B["BT-002514"], B["BT-003523"]; W = T + "the Seventh Doctor and Mel are in the Central European Zone in March 2083"
p = D + "added_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw)
J.append({"id": "PT1-7-COD", "doctor": "7th Doctor", "era": s["era"], "title": s["title"], "location": "The Central European Zone, Earth", "year": 2083.2, "yearLabel": "March 2083 CE", "y": c("The Central European Zone, Earth", 5), "transit": "vortex", "companions": "", "friends": "Melanie Bush",
  "event": "With Mel after the fall of a dictator", "note": "With Mel after the fall of a dictator. The Fourth Doctor's part of the story is a separate beat.", "category": s["category"], "flags": [s["category"]], "locationConfidence": "high", "dateConfidence": "high", "hostBeat": host["id"], "after": True,
  "v2": {"masterRow": host["v2"]["masterRow"], "masterGroup": "Seventh Doctor", "masterOrder": int(host["v2"]["masterRow"].split("#")[1]), "media": s["v2"]["media"], "beatSource": "added from the story text, 25 Dec 2026, 20:48", "sourceIds": ["PT1-7-COD"], "multiDoctorStory": True, "locationStatus": "sourced", "locationSource": W, "placeRating": "high", "placeRatingReview": "25 Dec 2026: %s." % W,
    "datePrecision": "month", "dateStatus": "sourced", "dateSource": W, "dateRating": "high", "dateRatingReview": "25 Dec 2026: %s." % W, "masterOrderReview": "25 Dec 2026: assumed; placed early in Mel's time with him, after Paradise Towers.", "castRating": "high", "castSource": W}})
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=(len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip())) or 1) + ("\n" if raw.endswith("\n") else "")); led.append([s["title"], "PT1-7-COD", "setting", "", "The Central European Zone, Earth, March 2083", TAG, "applied: " + W])
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in out: r[2:] = out[r[0]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(n, len(rows))
