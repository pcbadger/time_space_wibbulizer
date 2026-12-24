"""The Dude, 24 Dec 2026, 21:04: move the Shadow Proclamation to alien space; The Message of Mystery is on Skaro and is a solo Susan story (no Doctor; kept beside the First Doctor for placement only). Run once from the repo root."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Judoon and Susan (The Dude, 24 Dec 2026, 21:04)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
j, m = B["BT-005778"], B["BT-000568"]
def coord(place, band):
    k = [b["y"] for b in B.values() if place in b["location"] and int(b["y"] // 1) == band]
    return round(statistics.median(k), 3) if k else round(band + 0.1 + int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100, 3)
vals = {j["id"]: {"y": coord("Shadow Proclamation — alien", 12), "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRatingReview": "24 Dec 2026: owner: the Judoon are picked up from the Shadow Proclamation, in alien space."},
        m["id"]: {"location": "Skaro", "y": coord("Skaro", 12), "v2.locationStatus": "ruling", "v2.locationSource": TAG, "v2.placeRating": "medium", "v2.placeRatingReview": "24 Dec 2026: owner: on Skaro; a solo story for Susan.",
                  "v2.locationBeforeCorrection": m["location"], "v2.doctorsPresent": [], "v2.cls_companionOnly": "true", "note": "A solo Susan story with no Doctor in it (The Dude, 24 Dec 2026). Filed beside the First Doctor for placement only.",
                  "flags": [x for x in m["flags"] if x not in ("placeholder-location", "location-unknown", "place-assumed") and not x.startswith("class-")]}}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, k, json.dumps(x, ensure_ascii=False), TAG] for i, v in vals.items() for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([[j["title"], j["id"], "place", "human space band", "alien space band", TAG, "applied: owner ruling"], [m["title"], m["id"], "place", m["location"], "Skaro", TAG, "applied: owner ruling (rating medium); solo Susan story"]])
