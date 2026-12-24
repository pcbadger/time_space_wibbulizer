"""The Dude's rulings of 24 Dec 2026 (question form, 08:13 to 08:40), applied after private_text_pass_v1.py. One row per field in owner_rulings_24dec_v1.csv.
tenth  Tenth Doctor present day is release year plus one ("Rose Tyler's timeline jumped forward a year"); it returns to the release year with the Eleventh.
sja2   The Sarah Jane Adventures series 2 is 2009.        vast   enormous spans plot at the end of the range.
two    a real stored date changes only if two sources agree.   strip  TV Comic, Countdown and TV Action: undated strips are dated from the strips either side in issue order.
colony undated human-space beats: 2200 to 2500, moved two years later for each beat.
title-guess  non-TV places worded "Planet - ...", "Deep Space - ..." and similar were guessed from titles: treated as placeholders, so any source replaces them.
class  named worlds: clues lean human = human space, lean alien = alien space, no clue = alien space; flags class-lean-human, class-lean-alien and class-assumed-alien make them easy to find.
unbound  every Unbound Universe setting is parallel (band -1).        All low. Beats under earlier owner rulings and parked beats are untouched.
Run once from the repo root after a build."""
import csv, glob, hashlib, json, statistics, collections
D = "docs/eyespider_combined_list/beat_corrections_v1.csv"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Owner rulings (The Dude, 24 Dec 2026)"
WEAK = {"year-placeholder", "year-inferred", "year-interpolated"}
B = {}
for f in glob.glob("data/*.json"):
    if "manifest" not in f:
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
known = collections.defaultdict(list)
for b in B.values():
    if b.get("y") is not None: known[(b.get("location") or "").strip().lower()].append(b["y"])
def coord(place, band):
    k = [y for y in known.get(place.strip().lower(), []) if band < 0 or int(y // 1) == band]
    if k: return round(statistics.median(k), 3)
    h = int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100
    if band == -3: return -2.1 if "tardis" in place.lower() else round(-3.0 - h / 2.7, 3)
    return -2.5 if band == -2 else round(-1.4 + h / 4, 3) if band == -1 else round(band + 0.1 + h, 3)
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
rows, led, flags = [], [], {}
for r in csv.DictReader(open("docs/research/owner_rulings_24dec_v1.csv", encoding="utf-8")):
    i, b = r["beat id"], B[r["beat id"]]; why = "%s, rule %s: %s" % (TAG, r["rule"], r["finding"]); fl = flags.setdefault(i, list(b.get("flags") or []))
    if r["field"] == "date":
        lo, hi = int(r["year from"]), int(r["year to"]); plot = float(r["plotted year"]) if r["plotted year"] else (lo + hi) / 2; label = "%s (%s)" % (yr(lo) if lo == hi else "%s to %s" % (yr(lo), yr(hi)), r["label note"]); old = str(int(b["year"] // 1))
        if r["rule"] in ("tenth", "sja2") and lo == hi and abs(lo - int(old)) == 1 and old in r["value before"]: plot = round(lo + b["year"] % 1, 4); label = r["value before"].replace(old, str(lo))   # keep the season
        vals = [("year", plot), ("yearLabel", label), ("dateConfidence", "low"), ("v2.yearBeforeCorrection", b["v2"].get("yearBeforeCorrection") or r["value before"]),
                ("v2.dateStatus", "ruling"), ("v2.dateSource", "The Dude, 24 Dec 2026: " + r["label note"])]
        if lo != hi and not r["plotted year"]: vals += [("v2.yearFrom", lo), ("v2.yearTo", hi), ("v2.datePrecision", "range")]
        elif b["v2"].get("yearFrom") is not None: vals += [("v2.yearFrom", lo), ("v2.yearTo", hi)]
        key = "dateRating"; new = [x for x in fl if x not in WEAK]
    else:
        vals = [("location", r["place"]), ("y", coord(r["place"], int(r["band"]))), ("v2.locationBeforeCorrection", b["v2"].get("locationBeforeCorrection") or r["value before"]), ("v2.locationStatus", "ruling"), ("v2.locationSource", why[:300])]
        key = "placeRating"; new = [x for x in fl if x != "placeholder-location"] + ([r["flag"]] if r["flag"] and r["flag"] not in fl else [])
    if new != fl: flags[i] = new; vals.append(("flags", new))
    vals += [("v2." + key, "low"), ("v2.%sReview" % key, "24 Dec 2026: owner ruling (%s). %s The earlier value is kept in the before-correction field." % (r["rule"], r["finding"]))]
    for k, v in vals: rows.append([i, k, json.dumps(v, ensure_ascii=False), why])
    led.append([r["title"], i, r["field"], r["value before"], r["finding"], "owner ruling, 24 Dec 2026 (%s)" % r["rule"], "applied: owner rulings of 24 Dec 2026 (rating low)"])
with open(D, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "correction rows,", len(led), "fields")
