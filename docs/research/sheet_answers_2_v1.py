"""The Dude's second round of edits in the "Beats with unknown places" sheet (24 Dec 2026, 21:56): two places and the formats he filled in or corrected. The three A Good Man Goes to War pick-ups keep category untelevised (his 15:39 convention: untelevised regardless of media). Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Sheet answers 2 (The Dude, 24 Dec 2026, 21:56)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
vals, led = {}, []
swap = lambda b, new: [new if x in ("novel", "short", "game", "tv") else x for x in b["flags"]]
for t in ("005238", "004964", "005777", "005778", "006408", "006588", "006789"): vals[t] = {"v2.media": "TV"}
vals["001821"] = {"v2.media": "Live"}
vals["003150"] = {"v2.media": "Interactive", "category": "game", "flags": swap(B["003150"], "game")}
for t in ("003457", "003619", "003793"): vals[t] = {"v2.media": "Short story", "category": "short", "flags": swap(B[t], "short")}
for t, v in vals.items(): led.append([B[t]["title"], B[t]["id"], "format", str(B[t]["v2"].get("media")), v["v2.media"], TAG, "applied: owner answer"])
def place(t, p, y, why):
    b = B[t]; vals.setdefault(t, {}).update({"location": p, "y": y, "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: %s." % why, "v2.locationBeforeCorrection": b["location"]}); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: owner answer (rating medium)"])
place("003177", B["003177"]["location"], B["003177"]["y"], "an alien planet, as stored"); p = "Virginia, USA"
place("003206", p, round(6.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3), "Virginia, USA, in the American Civil War")
b = B["003206"]; lab = "1861 CE to 1865 CE (American Civil War)"
vals["003206"].update({"year": 1863.0, "yearLabel": lab, "dateConfidence": "medium", "v2.yearFrom": 1861, "v2.yearTo": 1865, "v2.datePrecision": "range", "v2.dateRating": "medium", "v2.dateStatus": "ruling", "v2.dateSource": TAG, "v2.dateRatingReview": "24 Dec 2026: owner: American Civil War era, 1861 to 1865.", "v2.yearBeforeCorrection": b["yearLabel"], "flags": [x for x in b["flags"] if x != "date-assumed"]})
led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: owner answer (rating medium)"])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in vals.items() for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(vals), "changed")
