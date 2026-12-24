"""The Dude's answers typed into the "Beats with unknown places" sheet and in chat (24 Dec 2026, 18:34 to 18:38), applied at his "Yes please". Places only; no date changes. Run once from the repo root."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Sheet answers (The Dude, 24 Dec 2026, 18:34)"
B = {b["v2"]["btId"][3:]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
def coord(place, band):
    k = [b["y"] for b in B.values() if b["location"].strip().lower() == place.lower() and int(b["y"] // 1) == band]
    return round(statistics.median(k), 3) if k else round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
# id: (new place or None to keep, band for a new y or None, what he said)
ANS = {"000594": ("The Alps, Europe", 5, "the Alps, it is about Hannibal"), "005495": (None, None, "Earth"),
       "005497": (None, None, "correct: Midshipman Frame is here, so there has been no time travel"), "004964": (None, None, "correct"), "004508": (None, None, "correct"),
       "005776": ("Deep Space — Avery's spaceship", 12, "the Doctor picks up the pirates from The Curse of the Black Spot"),
       "005777": ("Earth — Subterranean Silurian Enclave (21st Century)", None, "the Silurians are collected in the 21st century: only Vastra is awake in 1888"),
       "005778": ("Deep Space — Shadow Proclamation", None, "the Judoon are picked up from the Shadow Proclamation"),
       "005765": ("Spaceport One (alien planet)", 12, "Spaceport One, an alien planet"),
       "001850": ("Naia VII, Star Trek universe (parallel universe)", -1, "set in the Star Trek universe, so parallel")}
rows, led = [], []
for t, (place, band, why) in ANS.items():
    b = B[t]; v = {"v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: %s." % why,
                   "flags": [x for x in b.get("flags") or [] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]}
    if place:
        v["location"] = place; v["v2.locationBeforeCorrection"] = b["location"]
        if band is not None: v["y"] = coord(place, band)
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
    led.append([b["title"], b["id"], "place", b["location"], place or b["location"], TAG, "applied: owner answer (rating medium)"])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(ANS), "places")
