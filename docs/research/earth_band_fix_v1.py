"""Beats dated as present-day Earth whose own finding describes Earth, but which the named-world rule had put among human colonies or alien worlds (found after Chas's review of PR 175, 24 Dec 2026 10:05).
Place text is kept where it already names the place; the band follows it. All low. Run once from the repo root, last."""
import csv, glob, hashlib, json, statistics
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
FIX = {"V2-THIRDD-0468": (None, 4), "V2-FOURTH-0116": (None, 4), "CM03-0094": (None, 4), "row1554": ("Red River and St Saviour's Hospital, Earth", 6), "row1354": ("Lichyrwick (seaside town), England", 3), "P31-1740": (None, 5),
       "CM25-0037": ("A theatre staging a Cinderella pantomime, England", 3), "P31-0613": ("Suburban house, Earth", 6), "row1532": ("Hospital canteen, Earth", 6), "P31-0948": ("Las Vegas, USA", 6), "CM34-0025": ("London", 1),
       "CM25-0028": ("Clara's flat, London", 1), "V2-THIRDD-0021": ("Earth", 6), "CM03-0099": ("Earth", 6)}
WHY = "Earth band fix (24 Dec 2026, after Chas's review): the story's own finding describes present-day Earth"
rows = []
for i, (place, band) in FIX.items():
    b = B[i]; loc = place or b["location"]; k = [x["y"] for x in B.values() if (x.get("location") or "").strip().lower() == loc.lower() and int(x["y"] // 1) == band]
    y = round(statistics.median(k), 3) if k else round(band + 0.1 + int(hashlib.sha1(loc.encode()).hexdigest(), 16) % 80 / 100, 3)
    v = {"y": y, "flags": [x for x in b.get("flags") or [] if not x.startswith("class-") and x not in ("placeholder-location", "place-assumed")], "v2.placeRating": "low", "v2.locationStatus": "researched",
         "v2.placeRatingReview": "24 Dec 2026: the finding describes present-day Earth, so the beat belongs in an Earth band (corrected after review)."}
    if place: v["location"] = place; v["v2.locationBeforeCorrection"] = b["v2"].get("locationBeforeCorrection") or b["location"]
    rows += [[i, k, json.dumps(x, ensure_ascii=False), WHY] for k, x in v.items()]
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len(FIX), "beats moved to Earth bands")
