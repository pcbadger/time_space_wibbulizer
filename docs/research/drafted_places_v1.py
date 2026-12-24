"""Places for cameos and real stories that had none (The Dude, 24 Dec 2026, 11:05: "Yes please"). Rows in drafted_places_v1.csv, all low.
same-story  place of another beat of the same story.   clue  the title or story page points to a place.   series  a series about 70% on Earth where the place is known.
ruled  Tales of the TARDIS stories, already ruled outside time and space (not flagged; the others carry place-assumed).
A date that was only assumed follows the new place: the other beat's date, else release year plus or minus 2 on present-day Earth, 2050 to 2200 in the solar system, the human-space range, or previous story 500 years either side.
A sourced or ruled date is never touched. Stories with no clue stay unrated. Run once from the repo root, last."""
import csv, glob, hashlib, json, statistics
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
L = "docs/research/story_evidence_ledger_v1.csv"
def coord(place, band):
    k = [b["y"] for b in B.values() if b["location"].strip().lower() == place.lower() and (int(b["y"] // 1) == band or band < 0 and b["y"] < 0)]
    if k: return round(statistics.median(k), 3)
    if band == -3: return -2.1 if "tardis" in place.lower() else -3.5
    return -2.5 if band == -2 else round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
rows, led, nd = [], [], 0
for r in csv.DictReader(open("docs/research/drafted_places_v1.csv", encoding="utf-8")):
    i, b = r["beat id"], B[r["beat id"]]; why = "Assumed place (The Dude, 24 Dec 2026, 11:05), rule %s: %s" % (r["rule"], r["basis"])
    fl = [x for x in b.get("flags") or [] if x not in ("placeholder-location", "location-unknown", "place-assumed")] + (["place-assumed"] if r["rule"] != "ruled" else [])
    v = {"location": r["place"], "y": float(r["y"]) if r["y"] else coord(r["place"], int(r["band"])), "v2.locationBeforeCorrection": b["v2"].get("locationBeforeCorrection") or r["value before"], "v2.locationStatus": "ruling",
         "v2.locationSource": "24 Dec 2026: " + r["basis"], "v2.placeRating": "low", "v2.placeRatingReview": "24 Dec 2026: reasoned place (%s). %s." % (r["rule"], r["basis"][0].upper() + r["basis"][1:])}
    led.append([r["title"], i, "place", r["value before"], r["basis"], "owner ruling, 24 Dec 2026 (assumed place, %s)" % r["rule"], "applied: owner ruling of 24 Dec 2026, 11:05 (rating low)"])
    if r["year from"]:
        nd += 1; lo, hi = float(r["year from"]), float(r["year to"]); one = lo == hi; txt = yr(int(lo)) if one else "%s to %s" % (yr(int(lo)), yr(int(hi)))
        v.update({"year": lo if one else hi if hi - lo > 100000 else (lo + hi) / 2, "yearLabel": "%s (assumed: %s)" % (txt, r["date basis"]), "dateConfidence": "low", "v2.dateStatus": "ruling", "v2.dateSource": "The Dude, 24 Dec 2026: assumed, " + r["date basis"],
                  "v2.dateRating": "low", "v2.dateRatingReview": "24 Dec 2026: no source gives a date; reasoned date that follows the place. %s, %s." % (txt, r["date basis"])})
        if hi - lo <= 100000 and not one: v.update({"v2.yearFrom": int(lo), "v2.yearTo": int(hi), "v2.datePrecision": "range"})
        else: v.update({"v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": "approximate"})
        led.append([r["title"], i, "date", b["yearLabel"], "%s, %s" % (txt, r["date basis"]), "owner ruling, 24 Dec 2026 (assumed date follows place)", "applied: owner ruling of 24 Dec 2026, 11:05 (rating low)"])
    v["flags"] = fl; rows += [[i, k, json.dumps(x, ensure_ascii=False), why] for k, x in v.items()]
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "rows,", nd, "dates followed")
