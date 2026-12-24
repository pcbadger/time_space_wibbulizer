"""The Dude, 24 Dec 2026, 18:22: Destination: Daleks, 15 Years of the War Master! and the Asylum of the Daleks prequel are mini-episodes, and the prequel is set in an English cafe.
The other two are already category mini. The prequel is stored twice (SHORT-11-AOTDP and V2-ELEVEN-0436), so both take the place. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Minis and cafe (The Dude, 24 Dec 2026, 18:22)"
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
place = "Café, England"; y = round(3.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
vals, led = {}, []
b = B["V2-FIFTHD-0334"]
vals[b["id"]] = {"category": "mini", "flags": ["mini" if x == "tv" else x for x in b["flags"]]}
led.append([b["title"], b["id"], "category", b["category"], "mini", TAG, "applied: owner ruling"])
for i in ("V2-ELEVEN-0436", "SHORT-11-AOTDP"):
    b = B[i]
    vals[i] = {"location": place, "y": y, "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: set in an English cafe.",
               "v2.locationBeforeCorrection": b["location"], "flags": [x for x in b["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]}
    led.append([b["title"], i, "place", b["location"], place, TAG, "applied: owner ruling (rating medium)"])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, k, json.dumps(x, ensure_ascii=False), TAG] for i, v in vals.items() for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
