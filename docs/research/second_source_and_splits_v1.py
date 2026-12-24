"""Two follow-ups to The Dude's rulings of 24 Dec 2026.
1. second_source_v1.csv: rows where one source had disagreed with a real stored value, checked against the story's full text and AHistory. The story's own text counts by itself (09:05, medium);
   otherwise two sources must agree (low). A gap too small to matter at that distance counts as agreement (09:08): exact from 1945 to 2035, else about 2% of the distance from 2000, 5% beyond 10,000 years.
2. setting_splits_v1.csv: a story with several settings becomes one beat per setting (form, 24 Dec). If the story gives one date, all its settings share it. The existing beat keeps its ID and takes one
   setting (a real stored place or date on it is kept); the others are new beats after it, cast copied, added through split_beats_v1.json. New beats with no date keep a placeholder, rated none.
Run once from the repo root after torchwood_2008_v1.py and a build."""
import csv, glob, hashlib, json, statistics, collections
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Second source (24 Dec 2026)"; TS = "Setting split (24 Dec 2026)"
WEAK = {"year-placeholder", "year-inferred", "year-interpolated"}
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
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
def when(lo, hi, note):
    lo, hi = int(lo), int(hi); vast = hi - lo > 1000; plot = float(hi) if vast or lo == hi else (lo + hi) / 2
    v = [("year", plot), ("yearLabel", "%s (%s%s)" % (yr(lo) if lo == hi else "%s to %s" % (yr(lo), yr(hi)), note, "; end of the range plotted" if vast else "")), ("dateConfidence", "low")]
    return v + ([("v2.yearFrom", lo), ("v2.yearTo", hi), ("v2.datePrecision", "range")] if lo != hi and not vast else [])
rows, led = [], []
def put(i, vals, why): rows.extend([i, k, json.dumps(v, ensure_ascii=False), why] for k, v in vals)
for r in csv.DictReader(open("docs/research/second_source_v1.csv", encoding="utf-8")):
    i, b, f = r["id"], B[r["id"]], r["field"]; key = "dateRating" if f == "date" else "placeRating"; why = "%s, %s: %s" % (TAG, r["basis"], r["finding"]); vals = []
    if r["action"] == "apply" and f == "date":
        vals = when(r["lo"], r["hi"], r["basis"].replace("the story's own text", "stated in the story")) + [("v2.yearBeforeCorrection", r["before"]), ("v2.dateStatus", "researched: second source"), ("v2.dateSource", why[:300])]
        if r["lo"] == r["hi"] and b["v2"].get("yearFrom") is not None: vals += [("v2.yearFrom", int(r["lo"])), ("v2.yearTo", int(r["hi"]))]
    elif r["action"] == "apply": vals = [("location", r["place"]), ("y", coord(r["place"], int(r["band"]))), ("v2.locationBeforeCorrection", r["before"]), ("v2.locationStatus", "researched: second source"), ("v2.locationSource", why[:300])]
    vals += [("v2." + key, r["rating"]), ("v2.%sReview" % key, "24 Dec 2026: %s. %s %s" % (r["basis"], r["finding"], "The earlier value is in the before-correction field." if r["action"] == "apply" else "The stored value was not changed."))]
    put(i, vals, why); led.append([r["title"], i, f, r["before"], r["finding"], r["basis"], "%s: second source, 24 Dec 2026 (rating %s)" % (r["action"], r["rating"])])
splits = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); groups = collections.OrderedDict()
for r in csv.DictReader(open("docs/research/setting_splits_v1.csv", encoding="utf-8")): groups.setdefault(r["host"], []).append(r)
for host, g in groups.items():
    b = B[host]; n = 1
    for r in g:
        page = r["page"] or r["title"]; why = "%s: %s [%s]" % (TS, r["what"], page); band = int(r["band"]); y = coord(r["place"], band); new = r["role"] == "new"; vals = []
        if new:
            n += 1; i = "SPL-%s-%d" % (host, n)
            splits.append({"host": host, "n": n, "title": b["title"], "location": r["place"], "y": y, "year": b["year"], "yearLabel": "~%d (placeholder, not a story date)" % b["year"], "band basis": "setting split, 24 Dec 2026",
                           "setting": r["place"], "source": "docs/research/setting_splits_v1.csv", "page": page, "tier": "read from the story's evidence sheet", "locationConfidence": "low", "dateConfidence": "low",
                           "note": "One beat per setting (The Dude, 24 Dec 2026). %s. Cast copied from the first beat of the story, not scene-checked." % r["what"]})
            vals.append(("event", r["what"]))
        else: i = host
        note = "24 Dec 2026: one beat per setting (owner ruling); %s." % r["what"]
        if not r["keepplace"]:
            vals += [("location", r["place"]), ("y", y), ("v2.placeRating", "low"), ("v2.placeRatingReview", note), ("v2.locationStatus", "researched: setting split"), ("v2.locationSource", why[:300])] + ([] if new else [("v2.locationBeforeCorrection", b["v2"].get("locationBeforeCorrection") or b["location"])])
        fl = [x for x in (b.get("flags") or []) if x != "placeholder-location" and not x.startswith("class-")] + ([r["flag"]] if r["flag"] and not r["keepplace"] else [])
        if r["lo"] and not r["keepdate"]:
            vals += ([("year", b["year"]), ("yearLabel", b["yearLabel"])] if r["datebasis"].startswith("date of the first beat") else when(r["lo"], r["hi"], r["datebasis"] or "setting date")) + [("v2.dateRating", "low"), ("v2.dateRatingReview", note), ("v2.dateStatus", "researched: setting split"), ("v2.dateSource", why[:300])] + ([] if new else [("v2.yearBeforeCorrection", b["v2"].get("yearBeforeCorrection") or b["yearLabel"])]); fl = [x for x in fl if x not in WEAK]
        elif new: vals += [("v2.dateRating", "none"), ("v2.dateRatingReview", note + " No date for this setting in any source read.")]
        if new or fl != (b.get("flags") or []): vals.append(("flags", fl))
        put(i, vals, why); led.append([b["title"], i, "setting", b["location"] + " / " + (b["yearLabel"] or ""), "%s: %s" % (r["place"], r["what"]), page, "setting split, 24 Dec 2026 (%s beat)" % r["role"]])
json.dump(splits, open(D + "split_beats_v1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(D + "split_beats_v1.json", "a").write("\n")
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "correction rows,", sum(len(g) - 1 for g in groups.values()), "new beats")
