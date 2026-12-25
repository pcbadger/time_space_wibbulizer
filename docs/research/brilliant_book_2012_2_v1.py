"""More of The Brilliant Book 2012, read on the pages The Dude sent from the Internet Archive copy (25 Dec 2026, 16:13), and his rulings on it. Facts only; no text is copied.
Dropped: Tricky Dicky and Apply Within add nothing. Kept: Three Months, Three Companions., pages 44 and 45, fills in the gap between The Impossible Astronaut and Day of the Moon. Waving Through Time, pages 28 and 29, is placed from the page. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Brilliant Book 2012 (The Dude, 25 Dec 2026, 16:13)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
S = "The Brilliant Book 2012, pages %s (screen from The Dude): "
rows, led, drops = [], [], []
def put(t, p, y, year, lab, prec, why, dwhy, **more):
    b = B[t]
    v = {"location": p, "y": y, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: the story itself", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False,
         "year": year, "yearLabel": lab, "v2.yearFrom": None, "v2.yearTo": None, "v2.datePrecision": prec, "v2.dateRating": "medium", "dateConfidence": "medium", "v2.dateStatus": "researched: the story itself", "v2.dateSource": dwhy, "v2.dateRatingReview": "25 Dec 2026: %s." % dwhy, "flags": [x for x in b["flags"] if x not in ("placeholder-location", "date-assumed", "place-assumed")], **{k.replace("__", "."): x for k, x in more.items()}}
    rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
    led.extend([[v.get("title", b["title"]), b["id"], "place", b["location"], p, TAG, "applied: " + why], [v.get("title", b["title"]), b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dwhy]])
w = S % "44 and 45" + "the Doctor's account of being held for three months at a secret base in Nevada, which Day of the Moon shows as Area 51. The diaries of Amy, Rory and River cover their travels round America without him"
put("BT-005924", "Area 51, Nevada", B["BT-005736"]["y"], 1969.4, "April to July 1969 CE", "approximate", w, S % "44 and 45" + "the three months between The Impossible Astronaut (April 1969) and Day of the Moon (July 1969)", title="Three Months, Three Companions.", v2__media="Short story", category="short", v2__masterOrderBeforeCorrection=409, v2__masterOrder=235.5, v2__masterOrderReview="25 Dec 2026: The Dude, it fills in a little for Day of the Moon; placed just before Day of the Moon.")
rows.append([B["BT-005924"]["id"], "flags", json.dumps(["short"]), TAG])
led.append(["Three Months, Three Companions.", B["BT-005924"]["id"], "title", "Untitled 0031", "Three Months, Three Companions.", TAG, "applied: the title printed on page 44"])
w = S % "28 and 29"
put("BT-005741", "Pinewood Studios, Buckinghamshire, England", c("Pinewood Studios, Buckinghamshire, England", 2), 1968.19, "11 March 1968 CE", "day", w + "the Doctor, as John Smith, is fitted for a costume for a Carry On film and is met at Pinewood", w + "a diary entry of 12 March 1968 says he was met the day before")
J = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); raw = open(D + "split_beats_v1.json", encoding="utf-8").read(); h = B["BT-005741"]
for n, p, band, year, lab, pr, pa, why in ((2, "A theatre, London", 1, 1601.5, "1601 CE", "low", 1, "the Doctor walks into a 1601 production of Hamlet. No theatre or town is named; London is assumed"), (3, "England, as Halley's Comet passes", 3, 1066.3, "1066 CE", "low", 1, "the Bayeux Tapestry shows the Doctor waving under Halley's Comet beside King Harold. That he was there, not only drawn, is inferred")):
    i = "SPL-%s-%d" % (h["id"], n); note = "One beat per setting (The Dude, 24 Dec 2026). %s%s. No cast is recorded for this scene." % (w, why)
    J.append({"host": h["id"], "n": n, "title": h["title"], "location": p, "y": c(p, band), "year": year, "yearLabel": lab, "band basis": "setting split, 25 Dec 2026", "setting": p, "source": TAG, "page": "The Brilliant Book 2012, pages 28 and 29", "tier": "title+media", "locationConfidence": pr, "dateConfidence": "medium", "note": note})
    f = {"v2.placeRating": pr, "v2.dateRating": "medium", "v2.placeRatingReview": "25 Dec 2026: %s%s." % (w, why), "v2.dateRatingReview": "25 Dec 2026: %s%s." % (w, "the page gives 1601" if n == 2 else "the year of the comet and the Norman Conquest"), "v2.locationSource": w.strip(" :"), "v2.dateSource": w + ("the page gives 1601" if n == 2 else "the year of the comet and the Norman Conquest"), "v2.datePrecision": "year", "v2.notes": note, "flags": [h["category"], "place-assumed"]}
    rows += [[i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in f.items()]; led.append([h["title"], i, "setting", "", "%s, %s" % (p, lab), TAG, "applied: " + w + why])
for t, x in (("BT-005926", "an article about Nixon in The Brilliant Book 2012; it adds nothing"), ("BT-005921", "a job form in The Brilliant Book 2012; it adds nothing to Closing Time, held by BT-005907")):
    b = B[t]; drops.append([b["id"], b["title"], "%s (%s)" % (x, TAG)]); led.append([b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + x])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), (D + "dropped_new_beats_v1.csv", drops, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] == "BT-005924": r[2:] = ["placed", "Area 51, Nevada", "medium", "The Brilliant Book 2012, pages 44 and 45"]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
with open(D + "beat_moves_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([B["BT-005924"]["id"], B["BT-005736"]["id"], "before", TAG + ": the three months before Day of the Moon"])
print(n, len(rows))
