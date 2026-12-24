"""Line-by-line check of the 175 title-guess places and the 60 hand-set Earth dates (asked for by Chas, approved by The Dude, 24 Dec 2026 10:35). Each row was read against its own finding and the owner rules;
only rows that contradict them are changed here, everything else stands. All low, except Aquitaine, which keeps its medium. Two arguable rows went to PR 162; The Dude has since settled Aquitaine. Run once from the repo root, last."""
import csv, glob, json
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WHY = "Line check (24 Dec 2026): "
P = {"row883": ("HMS Aquitaine, a spaceship near a black hole", 11.6, "The Dude, 24 Dec 10:45: HMS Aquitaine is a spaceship, so the wiki's black hole is right; this replaces his 12 Dec wording, ship at sea"),
     "P31-0811": ("The Uluru, a human warship", 11.5, "Uluru in this story is a human warship, not the Australian rock"),
     "SPIN-SJAAUD-09": ("Holcote House and the Eden factory, England", 3.4, "a Sarah Jane story around Ealing and an inventor's house, so England rather than Earth at large"),
     "CM01-0335": ("Western Front trenches", 5.5, "its 1914 date is the Ninth Doctor's trenches scene, not Menkaure's tomb"),
     "CM01-0335/r78Nint": ("Western Front trenches", 5.5, "its 1914 date is the Ninth Doctor's trenches scene, not Menkaure's tomb"),
     "CM01-0363": ("Vortex & Dimensions — Memory Museum", -3.2, "the Tenth Doctor stays in the museum; the tomb is the First Doctor's flashback, and a flashback does not move the frame story")}
D = {"CM01-0363": (1008, 3008, "same as the other Memory Museum beats"), "P31-1226": (1970, 1975, "UNIT dating")}
rows = []
for i, (loc, y, why) in P.items():
    b = B[i]
    v = {"location": loc, "y": y, "v2.locationBeforeCorrection": b["v2"].get("locationBeforeCorrection") or b["location"], "v2.placeRating": "medium" if i == "row883" else "low", "v2.placeRatingReview": "24 Dec 2026: line check; %s." % why,
         "flags": [x for x in b.get("flags") or [] if x != "placeholder-location"]}
    rows += [[i, k, json.dumps(x, ensure_ascii=False), WHY + why] for k, x in v.items()]
for i, (lo, hi, why) in D.items():
    v = {"year": (lo + hi) / 2, "yearLabel": "%d CE to %d CE (assumed: %s)" % (lo, hi, why), "dateConfidence": "low", "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": "range", "v2.dateRating": "low",
         "v2.dateRatingReview": "24 Dec 2026: no source gives a date; reasoned date, line check: %s." % why}
    rows += [[i, k, json.dumps(x, ensure_ascii=False), WHY + why] for k, x in v.items()]
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len(P), "places and", len(D), "dates corrected")
