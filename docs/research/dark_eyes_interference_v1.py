"""The Dude, 24 Dec 2026, 21:21 "Sure": Dark Eyes 1 and Interference each stored more than once, and the Eleventh Doctor comic A Tangled Web given the audio's setting.
Dark Eyes 1: the prefixed copy stays, moves to the place in the running order the other copy held, in story order, and takes the Fugitives scenes only the other copy had. Sources: Tardis Wiki story pages; the audio's evidence sheet (setting_splits_v1.csv).
Interference: one Third Doctor arrival on Dust and one death there; dates and Earth scenes from the two books (private text, counts and findings only) and the wiki. Run once from the repo root."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; M = "docs/migration/"; TAG = "Dark Eyes and Interference (The Dude, 24 Dec 2026, 21:21)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
ONE, TWO = "Interference – Book One: Shock Tactic", "Interference – Book Two: The Hour of the Geek"
def coord(place, band):
    k = [b["y"] for b in B.values() if b["location"].strip().lower() == place.lower() and int(b["y"] // 1) == band]
    return round(statistics.median(k), 3) if k else round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
DROP = {"004342": "The same audio as Dark Eyes 1: The Great War", "004343": "The same audio as Dark Eyes 1: Fugitives", "007320": "Scene now held by Dark Eyes 1: Fugitives", "007321": "Scene now held by Dark Eyes 1: Fugitives", "007322": "Scene now held by Dark Eyes 1: Fugitives", "007323": "The same scene as BT-004416, Dark Eyes 1: Fugitives",
        "004344": "The same audio as Dark Eyes 1: Tangled Web", "004345": "The same audio as Dark Eyes 1: X and the Daleks", "001778": "The same arrival on Dust as BT-001764", "001779": "The same arrival on Dust as BT-001764", "001782": "The same arrival on Dust as BT-001764"}
MERGE = {"DW-03260": "004418", "DW-03261": "004416", "DW-03262": "004417", "DW-03263": "004420", "DW-01056": "001780"}
vals, led = {}, []
def flags(b, drop, add=()): return [x for x in vals.get(b, {}).get("flags", B[b]["flags"]) if x not in drop and not (drop is PF and x.startswith("class-"))] + list(add)
PF = ("placeholder-location", "location-unknown", "place-assumed"); DF = ("date-assumed", "year-placeholder", "year-inferred", "year-interpolated")
def place(t, p, band, rate, why):
    b = B[t]; vals.setdefault(t, {}).update({"location": p, "y": coord(p, band), "v2.locationStatus": "researched", "v2.locationSource": TAG, "v2.placeRating": rate, "v2.placeRatingReview": "24 Dec 2026: " + why, "v2.locationBeforeCorrection": b["location"], "flags": flags(t, PF)}); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: rating %s; %s" % (rate, why)])
def date(t, lo, hi, rate, why, assumed=False):
    b = B[t]; one = lo == hi; txt = "%d CE" % lo if one else "%d CE to %d CE" % (lo, hi); lab = "%s (%s%s)" % (txt, "assumed: " if assumed else "", why)
    vals.setdefault(t, {}).update({"year": float(lo) if one else (lo + hi) / 2, "yearLabel": lab, "dateConfidence": rate, "v2.yearFrom": None if one else lo, "v2.yearTo": None if one else hi, "v2.datePrecision": "year" if one else "range", "v2.dateRating": rate, "v2.dateStatus": "researched", "v2.dateSource": TAG,
        "v2.dateRatingReview": "24 Dec 2026: %s, %s." % (txt, why), "v2.yearBeforeCorrection": b["yearLabel"], "flags": flags(t, DF, ("date-assumed",) if assumed else ())}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: rating %s" % rate])
place("004417", "The Mezcoranis' world", 12, "low", "the wiki plot: the Doctor is held in a dream machine there; Srangor has only Kotris and the Daleks.")
date("004417", 1893, 1893, "low", "the only date the story gives", True)
for t in ("004417", "004418"): vals.setdefault(t, {})["monsters"] = "Daleks; Time Lords"
place("006134", "A windswept moor, Earth", 6, "medium", "Tardis Wiki setting of the comic; the old place was copied from the audio Tangled Web.")
date("006134", 2012, 2016, "low", "present day, release year 2014", True)
for t in ("001764", "001765", "001780", "004071", "006835"): date(t, 3701, 3800, "medium", "38th century: the novel and the Tardis Wiki")
vals["001764"].update({"title": ONE, "location": "Planet Dust — Colony World", "v2.media": "Novel"}); vals["001765"].update({"title": TWO, "location": "Parallel / Divergent Timeline — Planet Dust"})
vals["006835"].update({"title": ONE, "location": "Planet Dust — Colony World (with 3rd Doctor)"}); vals["001780"].update({"location": "Planet Dust — Colony World (with 3rd Doctor)", "event": "[⑂] EDA #25 Part 1 (Lawrence Miles — Planet Dust)"})
vals["004071"].update({"location": "Planet Dust — Foreman's World", "event": "[⑂] EDA #26 Part 1 (Lawrence Miles — Foreman's World)", "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: the novel and the Tardis Wiki: Foreman's World is Dust; Fitz becomes Kode on Anathema, not here."})
for t, ev in (("001781", "[⑂] EDA #25 Part 2 (Earth, 1996)"), ("004072", "[-] Sam Jones leaves to stay with Sarah Jane Smith, 1996")):
    place(t, "London, England", 1, "medium", "the novel and the Tardis Wiki: the Earth scenes are in 1996, mainly London; San Francisco is only recalled."); date(t, 1996, 1996, "medium", "the novel and the Tardis Wiki"); vals[t]["event"] = ev
for t in ("001764", "001765", "006835", "001780", "004071"): led.append([B[t]["title"], B[t]["id"], "title and place wording", B[t]["location"], vals[t]["location"], TAG, "applied"])
for t in ("004071", "004072", "001764", "001765"): vals[t]["v2.multiDoctorStory"] = B["001780"]["v2"]["multiDoctorStory"]   # both books have the Third and Eighth Doctors
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in vals.items() for k, x in v.items())
sp = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); old = {s["n"]: s for s in sp if s["host"] == "row312"}
for n, k in ((2, 23), (3, 20), (4, 24), (5, 25)):
    s = dict(old[k], host="BF-DE1-2", n=n, title="Dark Eyes 1: Fugitives"); s["note"] = "Taken over from SPL-row312-%d (%s). " % (k, TAG) + s.get("note", "")
    if k == 20: s.update(setting=old[23]["setting"], source=old[23]["source"], page="Fugitives (audio story)", tier="doctor+title+media", locationConfidence="medium", dateConfidence="medium", note="France in World War I is in the wiki setting of Fugitives. Taken over from SPL-row312-20 (%s)." % TAG)
    sp.append(s)
raw = open(D + "split_beats_v1.json", encoding="utf-8").read(); open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(sp, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, w in DROP.items())
why = "The Dude, 24 Dec 2026, 21:21: Dark Eyes 1 in story order, where the duplicate copy sat"
with open(D + "beat_moves_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([a, b, "before", why] for a, b in (("BF-DE1-4", "CM09-0005"), ("BF-DE1-3", "BF-DE1-4"), ("BF-DE1-2", "BF-DE1-3"), ("BF-DE1-1", "BF-DE1-2")))
rows = [["24 Dec 2026", "merge", o, B[t]["storyId"], "Stored twice; one copy kept (BT-%s)" % t, "The Dude"] for o, t in MERGE.items()]
move = {B["001764"]["id"]: B["001780"]["storyId"], B["001765"]["id"]: B["004071"]["storyId"]}
rows += [["24 Dec 2026", "move", B[t]["storyId"], move[B[t]["id"]], "BT-%s is the Third Doctor's part of that book" % t, "The Dude"] for t in ("001764", "001765")]
with open(M + "identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(rows)
with open(M + "beat_ids_v1.csv", encoding="utf-8-sig", newline="") as f: rd = csv.DictReader(f); reg = list(rd); names = rd.fieldnames
for r in reg: r["story id"] = move.get(r["legacy beat id"], r["story id"])
with open(M + "beat_ids_v1.csv", "w", encoding="utf-8-sig", newline="") as f: w = csv.DictWriter(f, fieldnames=names, lineterminator="\n"); w.writeheader(); w.writerows(reg)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led + [[B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, w in DROP.items()])
print(len(vals), "changed,", len(DROP), "retired")
