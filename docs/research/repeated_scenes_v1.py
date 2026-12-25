"""The Dude, 25 Dec 2026, 08:56 "Sure": retire the 52 second copies in repeated_scenes_v1.csv, and add the Fifth and Sixth Doctors to Waiting for Gadot.
Each pair is one appearance that came in twice: as a "scene in another story" row from one source list and as a normal row from the other. The normal row is kept. Three scene rows have a second scene split from them (Four Doctors on Marinus, twice, and The Three Companions), so there the scene row is kept, to keep the split's ID, and takes the normal row's details. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Repeated scenes (The Dude, 25 Dec 2026, 08:56)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
SP = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); hosts = {s["host"] for s in SP}
R = list(csv.DictReader(open("docs/research/repeated_scenes_v1.csv", encoding="utf-8"))); P = [r for r in R if r["view"] == "repeat"]; assert len(P) == 52
TOP = ("era", "title", "friends", "companions", "monsters", "foes", "year", "yearLabel", "dateConfidence", "location", "y", "locationConfidence", "flags")
SUB = ("media", "dateRating", "dateRatingReview", "dateStatus", "dateSource", "yearFrom", "yearTo", "datePrecision", "placeRating", "placeRatingReview", "locationStatus", "locationSource", "multiDoctorStory")
rows, drop, led = [], [], []
for r in P:
    f, m = B[r["beat id"]], B[r["other entry"]]; keep, gone = (f, m) if f["id"] in hosts else (m, f); assert gone["id"] not in hosts and f["doctor"] == m["doctor"]
    if keep is f:
        for k in TOP:
            if m.get(k) not in (None, "") and m.get(k) != f.get(k): rows.append([f["id"], k, json.dumps(m[k], ensure_ascii=False), TAG])
        for k in SUB:
            if k in m["v2"] and m["v2"][k] != f["v2"].get(k): rows.append([f["id"], "v2." + k, json.dumps(m["v2"][k], ensure_ascii=False), TAG])
        for sp in SP:
            if sp["host"] == f["id"]: i = "SPL-%s-%d" % (f["id"], sp["n"]); rows.extend([[i, "v2.castRating", '"low"', TAG], [i, "v2.castSource", json.dumps("INFERRED: the story's cast carried from %s (build guide 3.5); scene evidence overrides it" % f["id"]), TAG]])
    if gone["v2"].get("sceneRole") and not keep["v2"].get("sceneRole"): rows.append([keep["id"], "v2.sceneRole", json.dumps(gone["v2"]["sceneRole"]), TAG])   # his narrative or flashback ruling stays with the entry
    w = "The same appearance, held by " + keep["v2"]["btId"]; drop.append([gone["id"], gone["title"], "%s (%s)" % (w, TAG)]); led.append([gone["title"], gone["id"], "story", "separate entry", "retired", TAG, "applied: " + w]); r["view"] = "retired"; r["beat id"], r["other entry"] = gone["v2"]["btId"], keep["v2"]["btId"]; r["why"] = "the same appearance, from the second source list"
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(rows)
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(drop)
with open("docs/research/repeated_scenes_v1.csv", "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, R[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(R)
g = next(b for b in B.values() if b["id"] == "row1321"); A = json.load(open(D + "added_beats_v1.json", encoding="utf-8")); src = "Tardis Wiki (local dump), Waiting for Gadot (audio story): characters and worldbuilding"
for n, name, host, seen in ((5, "Fifth", "row744/r470Fift", "in cricket whites"), (6, "Sixth", "V2-SIXTHD-0476", "in loud, clashing clothes")):
    hb = next(b for b in B.values() if b["id"] == host); i = "GADOT-%d" % n
    A.append({"id": i, "doctor": hb["doctor"], "era": g["era"], "title": g["title"], "location": g["location"], "year": g["year"], "yearLabel": g["yearLabel"], "y": g["y"], "transit": "vortex", "companions": "", "friends": "", "event": "[🎧] Seen by Marsh the cameraman while he waits on Erindra", "note": "Marsh sees a visitor with a box, %s. A brief sighting; no companion is mentioned. Where it falls in the %s Doctor's life is not known, so its position here is a guess." % (seen, name), "category": "audio", "flags": ["audio", "date-assumed", "transit-default-unverified"], "locationConfidence": "sourced", "dateConfidence": "low", "hostBeat": host, "after": True,
              "v2": {"masterRow": hb["v2"]["masterRow"], "masterGroup": name + " Doctor", "masterOrder": hb["v2"].get("masterOrder"), "media": "Audio", "beatSource": "added on The Dude's word, 25 Dec 2026, 08:56", "sourceIds": [i], "multiDoctorStory": True, "locationStatus": "sourced", "locationSource": src, "placeRating": "low", "placeRatingReview": "25 Dec 2026: Tardis Wiki (local dump), Waiting for Gadot (audio story): the setting line names Erindra, and the worldbuilding section says Marsh saw this Doctor while waiting. That the sighting was on Erindra is inferred from where he waits.", "yearFrom": g["v2"]["yearFrom"], "yearTo": g["v2"]["yearTo"], "datePrecision": "range", "dateStatus": "interpolated", "dateSource": "the same assumed range as the rest of the story", "dateRating": "low", "dateRatingReview": "25 Dec 2026: no source gives a date; the story's assumed range is used."}})
    led.append([g["title"], i, "story", "no entry for the %s Doctor" % name, "added", TAG, "applied: " + src])
raw = open(D + "added_beats_v1.json", encoding="utf-8").read(); open(D + "added_beats_v1.json", "w", encoding="utf-8").write(json.dumps(A, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\r\n").writerows(led)
print(len(drop), "retired;", len(rows), "details carried over; 2 added")
