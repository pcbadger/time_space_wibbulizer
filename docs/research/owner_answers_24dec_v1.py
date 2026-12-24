"""The Dude's answers to PR 162 questions, batches 1 to 5 (24 Dec 2026, relayed by Chas on PR 162, 11:31 to 13:58). One row per answered field. An answer is an owner ruling, not new evidence: single-source years are medium, AHistory
estimates, conventional ranges and inferred places are low. Earlier values stay in the before-correction fields. Answers that keep the stored value only settle its rating. Run once from the repo root, last."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Owner answer (The Dude, 24 Dec 2026, PR 162)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
M, W = "medium", "low"
DATE = {  # BT: from, to, rating, basis, exact plotted year (optional)
 "BT-000851": (10000000, 10000000, M, "wiki story page"), "BT-001414": (1969, 1969, M, "wiki story page"), "BT-001494": (1973, 1973, W, "UNIT dating"), "BT-001506": (1973, 1973, W, "UNIT dating, Jo Grant"), "BT-001507": (1973, 1973, W, "UNIT dating, Jo Grant"),
 "BT-001546": (1973, 1973, W, "UNIT dating"), "BT-001757": (2601, 2700, W, "27th century"), "BT-002080": (5000, 5999, W, "wiki"), "BT-002263": (2011, 2011, M, "wiki story page"), "BT-002338": (500, 1500, W, "Middle Ages"),
 "BT-002383": (8162, 8162, W, "circa, AHistory estimate"), "BT-002400": (1997, 1999, W, "release year"), "BT-002589": (3984, 3984, W, "circa, wiki"), "BT-002648": (1945, 1945, M, "wiki story page"), "BT-001820": (1988, 1988, M, "wiki"),
 "BT-003174": (8101, 8200, M, "wiki, 82nd century"), "BT-003208": (2140, 2160, W, "wiki, mid-22nd century"), "BT-003320": (5595, 5595, W, "circa, AHistory estimate"), "BT-003326": (2743, 2743, M, "wiki story page"),
 "BT-003354": (2008, 2008, M, "28 to 29 February, wiki story page", 2008.16), "BT-000059": (1963, 1963, M, "wiki story page"), "BT-000060": (1963, 1963, M, "wiki story page"), "BT-003299": (2008, 2008, M, "wiki story page"),
 "BT-003593": (8162, 8162, W, "circa, wiki"), "BT-003597": (2189, 2189, W, "AHistory estimate"), "BT-003607": (2190, 2190, W, "AHistory estimate"), "BT-003696": (4261, 4261, W, "circa, AHistory estimate"), "BT-003703": (2007, 2007, W, "circa, AHistory estimate"),
 "BT-003734": (2030, 2030, W, "owner ruling"), "BT-003759": (2501, 2600, W, "wiki, 26th century"), "BT-002394": (1979, 1979, M, "wiki"), "BT-002395": (1979, 1979, M, "wiki"), "BT-002397": (1979, 1979, M, "wiki"), "BT-004134": (2004, 2010, W, "AHistory estimate"),
 "BT-004278": (4703, 4703, W, "circa, AHistory estimate"), "BT-004438": (1961, 1961, M, "alternate timeline, wiki story page"), "BT-004492": (2016, 2016, M, "24 December, wiki story page", 2016.98), "BT-004759": (-2000, -2000, M, "wiki story page"),
 "BT-004885": (3906, 3906, W, "AHistory estimate"), "BT-005012": (2197, 2197, W, "AHistory estimate"), "BT-005021": (30506, 30506, M, "wiki story page"), "BT-005040": (5801, 5900, M, "wiki, 59th century"), "BT-005049": (1851, 1851, M, "the Great Exhibition"),
 "BT-005126": (2201, 2300, M, "wiki, 23rd century"), "BT-005252": (292009, 292009, M, "circa, wiki story page"), "BT-005331": (2010, 2010, M, "wiki story page"), "BT-005340": (1066, 1500, W, "later Middle Ages"), "BT-005441": (1916, 1916, M, "July, wiki story page", 1916.54),
 "BT-005482": (2010, 2010, M, "wiki story page"), "BT-005577": (2011, 2011, M, "wiki story page"), "BT-005608": (51007, 51007, M, "wiki"), "BT-005816": (10000675, 10000675, W, "AHistory estimate")}
KEEP = {"BT-001104": "date", "BT-003948": "date", "BT-004207": "date", "BT-005179": "date", "BT-005598": "place"}
PLACE = {  # BT: place, band, rating
 "BT-002012": ("Cathedral of Contemplation, outside time", -3, M), "BT-002013": ("Cathedral of Contemplation, outside time", -3, M), "BT-002019": ("Fetch Brothers Golf Spa Hotel, Arbroath, Scotland", 4, M), "BT-002487": ("Blackcastle, England", 3, M),
 "BT-002591": ("England", 3, W), "BT-002718": ("The Sultan's prison, unnamed planet", 12, W), "BT-002903": ("Lant Land, another dimension", -2, W), "BT-003028": ("Los Angeles, USA", 6, M), "BT-003326": ("Quantain", 12, M), "BT-003333": ("Axos, in Earth orbit", 7, M),
 "BT-000885": ("The Determinant, Siralos", 12, M), "BT-003576": ("Domusalba, moon of Vulpana", 12, M), "BT-003676": ("Space Vessel Vancouver and grain ship Lilliput", 11, M), "BT-003808": ("Betrushia", 12, M), "BT-003907": ("Pocket-universe version of northern England", -2, M),
 "BT-003909": ("The Board, Fenric's pocket universe", -2, M), "BT-004005": ("Reclaim Platform Juliet-November-Kilo", 11, M), "BT-004039": ("Southall, London, England", 1, M), "BT-004295": ("Unnamed lost Earth colony planet", 11, M), "BT-004297": ("Garden party, England", 3, M),
 "BT-004427": ("A doomed spaceship", 11, W), "BT-004432": ("Heron's World, Colony Ro 351", 11, M), "BT-004437": ("Eye of Orion", 12, M), "BT-004438": ("Moscow, alternate Earth", -1, M), "BT-004528": ("Skaro", 12, M), "BT-004623": ("Lull", 12, M),
 "BT-005021": ("The Prison Ship, an alien spaceship with an arena", 12, M), "BT-005049": ("The Great Exhibition, Hyde Park, London", 1, M), "BT-005126": ("Space station with a human crew", 11, M), "BT-005333": ("Karagula", 12, M),
 "BT-005337": ("Devastation Hall, the Silver Devastation", 12, W), "BT-005340": ("London, England", 1, M), "BT-005581": ("Large alien-built space station (disguised as Wembley Stadium)", 11, W), "BT-005610": ("Texas, USA", 6, M), "BT-005764": ("English village", 3, M),
 "BT-005797": ("Rowbarton Estate, London", 1, W), "BT-005803": ("Beach on Earth", 6, M), "BT-001700": ("UNIT HQ, England", 2, M)}
SPLIT = {  # host BT: (n, place, band, from, to or None for the host's date, what)
 "BT-005331": [(2, "Karagula", 12, 2901, 3000, "The 30th-century strand on the Darksmiths' planet")], "BT-005764": [(2, "Illuminata", 12, None, None, "The later stop on Illuminata")], "BT-005803": [(2, "Pirius Voon", 12, None, None, "The detour to Pirius Voon")],
 "BT-002718": [(2, "Norwood, London", 1, None, None, "The Norwood tale inside the framing story")],
 "BT-001700": [(2, "Electronicon Ltd. (Salamander's facility, a spaceship)", 3, None, None, "Salamander's facility, which briefly enters the vortex"), (3, "London (1868)", 1, 1868, 1868, "The Victorian London strand")]}
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
def coord(place, band):
    k = [b["y"] for b in B.values() if b["location"].strip().lower() == place.lower() and (int(b["y"] // 1) == band or band < 0 and b["y"] < 0)]
    if k: return round(statistics.median(k), 3)
    h = int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100
    return {-3: -3.0, -2: -2.5, -1: -1.3}.get(band) or round(band + 0.1 + h, 3)
def when(a):
    lo, hi, rate, why = a[:4]; one = lo == hi
    return {"year": a[4] if len(a) > 4 else float(lo) if one else (lo + hi) / 2, "yearLabel": "%s (%s)" % (yr(lo) if one else "%s to %s" % (yr(lo), yr(hi)), why), "dateConfidence": rate, "v2.yearFrom": None if one else lo, "v2.yearTo": None if one else hi,
            "v2.datePrecision": "year" if one else "range", "v2.dateRating": rate, "v2.dateRatingReview": "24 Dec 2026: owner answer. %s, %s." % (yr(lo) if one else "%s to %s" % (yr(lo), yr(hi)), why), "v2.dateStatus": "ruling", "v2.dateSource": TAG + ": " + why}
def where(p, band, rate): return {"location": p, "y": coord(p, band), "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": rate, "v2.placeRatingReview": "24 Dec 2026: owner answer. %s." % p}
WEAK = {"date-assumed", "year-placeholder", "year-inferred", "year-interpolated"}
rows, led, vals = [], [], {}
for t, a in DATE.items():
    b = B[t]; v = vals.setdefault(t, {}); v.update(when(a)); v["v2.yearBeforeCorrection"] = b["yearLabel"]; v["flags"] = [x for x in b.get("flags") or [] if x not in WEAK]; led.append([b["title"], b["id"], "date", b["yearLabel"], v["yearLabel"], TAG, "applied: owner answer (rating %s)" % a[2]])
for t, (p, band, rate) in PLACE.items():
    b = B[t]; v = vals.setdefault(t, {}); v.update(where(p, band, rate)); v["v2.locationBeforeCorrection"] = b["location"]
    v["flags"] = [x for x in v.get("flags", b.get("flags") or []) if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]; led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: owner answer (rating %s)" % rate])
for t, f in KEEP.items():
    b = B[t]; v = vals.setdefault(t, {}); r = b["v2"].get(f + "Rating")
    v["v2.%sRating" % f] = r if r in ("low", "medium", "high") else "low"; v["v2.%sRatingReview" % f] = "24 Dec 2026: owner answer: keep the stored %s." % f; led.append([b["title"], b["id"], f, b["yearLabel"] if f == "date" else b["location"], "kept", TAG, "kept: owner answer"])
splits = json.load(open(D + "split_beats_v1.json", encoding="utf-8"))
for t, g in SPLIT.items():
    b = B[t]; hv = vals.get(t, {})
    for n, p, band, lo, hi, what in g:
        i = "SPL-%s-%d" % (b["id"], n); v = where(p, band, "low"); year = hv.get("year", b["year"]); splits.append({"host": b["id"], "n": n, "title": b["title"], "location": p, "y": v["y"], "year": year, "yearLabel": "~%d (placeholder, not a story date)" % year, "band basis": "owner answer, 24 Dec 2026",
            "setting": p, "source": "docs/research/owner_answers_24dec_v1.py", "page": b["title"], "tier": "owner answer", "locationConfidence": "low", "dateConfidence": "low", "note": "One beat per setting (The Dude, 24 Dec 2026). %s. Cast copied from the first beat of the story, not scene-checked." % what})
        if lo: v.update(when((lo, hi, "low", "wiki setting")))
        else:
            v.update({k: hv[k] if k in hv else b[k] if k in b else b["v2"].get(k[3:]) for k in ("year", "yearLabel", "v2.yearFrom", "v2.yearTo", "v2.datePrecision")}); v.update({"v2.dateRating": "low", "v2.dateRatingReview": "24 Dec 2026: shares the date of the story's first beat (owner ruling)."})
        v["event"] = what; v["flags"] = [x for x in hv.get("flags", b.get("flags") or []) if not x.startswith("class-") and x != "placeholder-location"]
        if any(b.get(k) for k in ("friends", "companions", "monsters", "foes")): v.update({"v2.castRating": "low", "v2.castSource": "INFERRED: the story's cast carried from %s (build guide 3.5); scene evidence overrides it" % b["id"]})
        rows += [[i, k, json.dumps(x, ensure_ascii=False), TAG + ": " + what] for k, x in v.items()]; led.append([b["title"], i, "setting", b["location"], p + ": " + what, TAG, "applied: owner answer (new beat)"])
for t, v in vals.items(): rows += [[B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
json.dump(splits, open(D + "split_beats_v1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(D + "split_beats_v1.json", "a").write("\n")
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow(["row1309", "Lant Land", "Audio reading of the short story, already there as BT-002903 (The Dude, 24 Dec 2026: if the audio is an adaptation, remove as duplicate)"])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(DATE), "dates,", len(PLACE), "places,", len(KEEP), "kept,", sum(map(len, SPLIT.values())), "new beats, 1 retired")
