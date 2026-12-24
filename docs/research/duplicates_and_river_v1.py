"""The Dude, 24 Dec 2026, 21:43 "Yes please": his duplicates list (Faithful Friends, Breadcrumbs, Davarrk's Experiment, A Yuletide Tale, The Last Resort, The Feast of the Stone) and four River Song stories he raised.
Sources: Tardis Wiki; tardis.guide for Dead Rising (his link); the anthologies themselves (private text, contents and counts only). Expiry Dating is not a duplicate: the wiki has the Fifth and Sixth Doctors in it. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Duplicates and River Song (The Dude, 24 Dec 2026, 21:43)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
DROP = {"001737": ("001586", "The same story as Faithful Friends: Part One"), "001740": ("001586", "The same story as Faithful Friends: Part One"), "001738": ("004304", "The same story as Faithful Friends: Part Three"), "004260": ("004304", "The same story as Faithful Friends: Part Three"),
        "002429": ("002428", "An audio reading of the short story"), "003465": ("003118", "Davarrk's Experiment misspelled"), "003753": ("003572", "The same story as A Yuletide Tale"), "003967": ("003572", "Part one of A Yuletide Tale"), "003968": ("003572", "Part two of A Yuletide Tale"),
        "004125": (None, "Decalog 5 has no story called The Last Resort"), "004126": (None, "Short Trips and Sidesteps has no story called The Last Resort"), "007253": ("007254", "The Alternative ninth Doctor is the Shalka Doctor; same story")}
vals, led = {}, []
def put(t, **k): vals.setdefault(t, {}).update(k)
def flags(t, drop, add=()): vals.setdefault(t, {})["flags"] = [x for x in vals.get(t, {}).get("flags", B[t]["flags"]) if x not in drop] + [a for a in add if a not in B[t]["flags"]]
def place(t, p, y, rate, why):
    b = B[t]; put(t, **{"location": p, "y": y, "v2.locationStatus": "researched", "v2.locationSource": TAG, "v2.placeRating": rate, "v2.placeRatingReview": "24 Dec 2026: %s." % why, "v2.locationBeforeCorrection": b["location"]}); flags(t, ("placeholder-location", "location-unknown", "place-assumed")); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: rating %s; %s" % (rate, why)])
def date(t, lo, hi, rate, why, assumed=False):
    b = B[t]; one = lo == hi; txt = "%d CE" % lo if one else "%d CE to %d CE" % (lo, hi); lab = "%s (%s%s)" % (txt, "assumed: " if assumed else "", why)
    put(t, **{"year": float(lo) if one else (lo + hi) / 2, "yearLabel": lab, "dateConfidence": rate, "v2.yearFrom": None if one else lo, "v2.yearTo": None if one else hi, "v2.datePrecision": "year" if one else "range", "v2.dateRating": rate, "v2.dateStatus": "ruling", "v2.dateSource": TAG, "v2.dateRatingReview": "24 Dec 2026: %s, %s." % (txt, why), "v2.yearBeforeCorrection": b["yearLabel"]})
    flags(t, ("date-assumed", "year-placeholder", "year-inferred", "year-interpolated"), ("date-assumed",) if assumed else ()); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: rating %s" % rate])
y = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
place("003572", "Dickensworld", B["003753"]["y"], "low", "Tardis Wiki setting"); flags("003572", (), ("class-lean-human",)); date("003572", 2574, 2874, "low", "undated human space", True)
place("003031", "Vrexel colony", y("Vrexel colony", 11), "medium", "tardis.guide: a human mining colony in the future"); date("003031", 2200, 2500, "low", "the future, no year stated", True)
date("006981", 1970, 1970, "medium", "UNIT era with Liz Shaw")
place("006162", "Madame Tussauds, London", 1.6, "medium", "Tardis Wiki setting"); date("006162", 2004, 2006, "medium", "mid-2000s, Tardis Wiki")
place("001841", "Planet Inter Minor", 12.62, "medium", "Tardis Wiki setting")
for t in ("003031", "006981", "006162"): put(t, **{"v2.parked": None, "v2.parkedReason": None})
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in vals.items() for k, x in v.items())
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, (_, w) in DROP.items())
live = {b["storyId"] for t, b in B.items() if t not in DROP}; seen = {}
for t, (k, w) in DROP.items():
    if k and B[t]["storyId"] not in live: seen.setdefault(B[t]["storyId"], [])
    if k and B[t]["storyId"] in seen: seen[B[t]["storyId"]].append((B[k]["storyId"], w))
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["24 Dec 2026", "merge", o, "; ".join(dict.fromkeys(n for n, _ in v)), "; ".join(dict.fromkeys(w for _, w in v)), "The Dude"] for o, v in seen.items())
p = D + "parked_spinoffs_v1.csv"; R = list(csv.DictReader(open(p, encoding="utf-8")))
for r in R:
    if r["beat id"] in {B[t]["id"] for t in ("003031", "006981", "006162")}: r["decision"] = "unparked"; r["reason"] += "; dated by The Dude, 24 Dec 2026 21:43"
with open(p, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, fieldnames=list(R[0]), lineterminator="\n"); w.writeheader(); w.writerows(R)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led + [[B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, (_, w) in DROP.items()])
print(len(vals), "changed,", len(DROP), "retired")
