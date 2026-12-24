"""Places for beats that had none (The Dude, 24 Dec 2026, 09:57: keep guides, promos, games and untitled entries on the chart, "flag as 'place assumed' as well"; most of the not-stories belong in "untelevised adventures").
The 237 guides, promos, stage shows, games and untitled entries (The Dude, 10:06), then the 189 comic beats that said 'Outer solar system', which was only a stand-in (10:16). Rules in assumed_places_v1.csv, all rated low:
wiki  the wiki page names the place ("Wiki is better than placeholder"); not flagged.   same-story  place of another beat of the same story.   clue  the title or story page points to a place.
stand-in  nothing known: stays drawn in the vortex and says so.      All but wiki are flagged place-assumed.
reference_works_v1.csv: guides and other reference works, flagged reference (The Dude, 10:16: "they will need a closer look because sometimes they do contain narrative elements").
untelevised_category_v1.csv: guides, letters, poems and other printed reference items whose category becomes untelevised (their medium is unchanged).
Run once from the repo root, after misfiled_duplicates_v1.py and before assumed_dates_v1.py."""
import csv, glob, hashlib, json, statistics, collections
D = "docs/eyespider_combined_list/beat_corrections_v1.csv"; L = "docs/research/story_evidence_ledger_v1.csv"
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
known = collections.defaultdict(list)
for b in B.values(): known[(b.get("location") or "").strip().lower()].append(b["y"])
def coord(place, band):
    k = [y for y in known.get(place.lower(), []) if int(y // 1) == band or band < 0 and y < 0]
    if k: return round(statistics.median(k), 3)
    h = int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100
    if band == -3: return -2.1 if "tardis" in place.lower() else -3.5
    return -2.5 if band == -2 else round(-1.4 + h / 4, 3) if band == -1 else round(band + 0.1 + h, 3)
rows, led, flags = [], [], {}
for r in csv.DictReader(open("docs/research/assumed_places_v1.csv", encoding="utf-8")):
    i, b = r["beat id"], B[r["beat id"]]; why = "Assumed place (The Dude, 24 Dec 2026, 09:57), rule %s: %s" % (r["rule"], r["basis"])
    flags[i] = [x for x in b.get("flags") or [] if x not in ("placeholder-location", "location-unknown", "keyword-lead", "place-assumed")] + (["place-assumed"] if r["assumed flag"] else [])
    vals = [("location", r["place"]), ("y", float(r["y"]) if r["y"] else coord(r["place"], int(r["band"]))), ("v2.locationBeforeCorrection", b["v2"].get("locationBeforeCorrection") or r["value before"]),
            ("v2.locationStatus", "ruling" if r["assumed flag"] else "researched"), ("v2.locationSource", "24 Dec 2026: " + r["basis"]), ("v2.placeRating", "low"),
            ("v2.placeRatingReview", "24 Dec 2026: %s place (%s). %s." % ("reasoned" if r["assumed flag"] else "sourced", r["rule"], r["basis"][0].upper() + r["basis"][1:]))]
    rows += [[i, k, json.dumps(v, ensure_ascii=False), why] for k, v in vals]
    led.append([r["title"], i, "place", r["value before"], r["basis"], "owner ruling, 24 Dec 2026 (assumed place, %s)" % r["rule"], "applied: owner ruling of 24 Dec 2026, 09:57 (rating low)"])
cat = "Assumed place (The Dude, 24 Dec 2026, 09:57): printed guides, letters, poems and similar belong in untelevised adventures"
for r in csv.DictReader(open("docs/research/untelevised_category_v1.csv", encoding="utf-8")):
    i = r["beat id"]; f = flags.get(i, list(B[i].get("flags") or [])); flags[i] = f if "untelevised" in f else ["untelevised"] + f
    rows.append([i, "category", '"untelevised"', cat])
for r in csv.DictReader(open("docs/research/reference_works_v1.csv", encoding="utf-8")):
    i = r["beat id"]; f = flags.get(i, list(B[i].get("flags") or [])); flags[i] = f + ["reference"] * ("reference" not in f)
rows += [[i, "flags", json.dumps(f, ensure_ascii=False), "Assumed place (The Dude, 24 Dec 2026, 09:57)"] for i, f in flags.items() if f != (B[i].get("flags") or [])]
rows += [[i, "flags", json.dumps(b.get("flags") or [], ensure_ascii=False), "Assumed place (The Dude, 24 Dec 2026, 09:57): split beat with a place of its own; flags kept as they were"] for i, b in B.items() if b["v2"].get("splitFrom") in flags and i not in flags]
with open(D, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "correction rows,", len(led), "places")
