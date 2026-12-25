"""Ghost Town, Paper Moon and At Childhood's End, read from the books (The Dude sent them, 25 Dec 2026, 20:58). The texts stay in the private library and are not committed or quoted. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 20:58)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
T = "the book itself (private library, not committed): "
rows, led = [], []
def put(t, place, y, why, year, lab, prec, dwhy, lo=None, hi=None, drop=(), extra=None):
    b = B[t]; fl = [x for x in b["flags"] if x not in ("place-assumed", "date-assumed", "placeholder-location", "year-placeholder", "keyword-lead", "class-assumed-alien", "transit-default-unverified")]
    v = {"location": place, "y": y, "locationConfidence": "high", "v2.placeRating": "high", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s%s." % (T, why), "v2.locationSource": T + why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
         "year": year, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": "high", "dateConfidence": "high", "v2.dateStatus": "sourced", "v2.dateSource": T + dwhy, "v2.dateRatingReview": "25 Dec 2026: %s%s." % (T, dwhy), "flags": fl}
    v.update(extra or {}); rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
    led.append([b["title"], b["id"], "place", b["location"], place, TAG, "applied: " + T + why]); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + T + dwhy])
put("BT-006573", "Greensville, Texas, USA", c("Greensville, Texas, USA", 6), "the TARDIS lands in Greensville, an old oil town in Texas; the earlier place came from the Sarah Jane audio of the same title", 2019.83, "31 October 2019 CE", "day", "the diary is dated 31 October 2019 throughout")
put("BT-006572", "The TARDIS, parked on Earth", c("The TARDIS, parked on Earth", 6), "the story starts in the TARDIS on Earth; the moon in the title is the forest moon of Boda, not ours", 2019.83, "30 October 2019 CE", "day", "the diary entry is dated 30 October 2019")
put("BT-007602", "The forest moon of Boda", B["BT-007602"]["y"], "the forest moon of Boda, in the Plim Galaxy", 5350.5, "5301 to 5400 (midpoint)", "range", "the invitation gives the 54th century", 5301, 5400)
put("BT-003705", "London and Perivale, England", c("London and Perivale, England", 1), "central London and Perivale; no planet of the earlier name is in the book", 2020.04, "January 2020 CE", "month", "Part One is headed 2020 and opens in January")
put("BT-003704", "A ruined Astingir city, on a planet not named", c("A ruined Astingir city, on a planet not named", 12), "both interludes are in the ruins of the Astingir city; the planet is not named", 1990.5, "1990 CE", "year", "both interludes are headed 1990", extra={"friends": "Ace"})
h = B["BT-003705"]; p = D + "split_beats_v1.json"; raw = open(p, encoding="utf-8").read(); J = json.loads(raw)
for n, place, band, rate, why, dr, dwhy in ((2, "An alien space station, orbiting the Moon", 8, "high", "the Doctor and Ace board an alien station in orbit round the Moon", "high", T + "the same days in 2020"), (3, "Halogi-Kari's desert world, not named", 12, "low", "the last part is on a desert world with Halogi-Kari's palace; its name is not given", "low", "assumed: Part Three is headed 2020 and beyond")):
    i = "SPL-%s-%d" % (h["id"], n); note = "Own beat for a separate setting. Source: %s%s." % (T, why)
    J.append({"host": h["id"], "n": n, "title": h["title"], "location": place, "y": c(place, band), "year": 2020.05, "yearLabel": "2020 CE" if dr == "high" else "2020 CE (assumed: Part Three is headed 2020 and beyond)", "band basis": "setting split, 25 Dec 2026", "setting": place, "source": TAG, "page": "At Childhood's End", "tier": "title+media", "locationConfidence": rate, "dateConfidence": dr, "note": note})
    cast = "Ace; Graham O'Brien; Ryan Sinclair; Yasmin Khan" if n == 3 else "Ace"
    v = {"friends": cast, "v2.castRating": "high", "v2.castSource": T + "named in these chapters", "v2.placeRating": rate, "v2.dateRating": dr, "v2.placeRatingReview": "25 Dec 2026: %s%s." % (T, why), "v2.dateRatingReview": "25 Dec 2026: %s." % dwhy, "v2.locationSource": T + why, "v2.dateSource": dwhy, "v2.datePrecision": "year" if dr == "high" else "approximate", "v2.notes": note, "flags": ["novel"] + (["date-assumed", "place-assumed"] if dr == "low" else [])}
    rows.extend([i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([h["title"], i, "setting", "", place, TAG, "applied: " + T + why])
open(p, "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
print(len(rows))
