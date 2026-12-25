"""Chas, 25 Dec 2026, 12:02 (PR 185): one beat per setting for An Unlikely Heist, whose plot shows the Doctor and Yaz on Regnidorch II and in New New York as real scenes; and clearer marks for places that rest on The Dude's reading. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Sheet places 2, review (Chas, 25 Dec 2026, 12:02)"; pg = "TARDIS.wiki, An Unlikely Heist (HM story)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
h = B["BT-006547"]; ne = next(b for b in B.values() if b["title"] == "New Earth" and b["year"] > 4e9)
S = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); raw = open(D + "split_beats_v1.json", encoding="utf-8").read(); rows, led = [], []
def put(i, **k): rows.extend([i, a.replace("__", "."), json.dumps(x, ensure_ascii=False), TAG] for a, x in k.items())
cast = dict(friends="Yasmin Khan", v2__castRating="low", v2__castSource="INFERRED from the plot section of %s, which has the Doctor and Yaz in this scene; not checked against the game" % pg)
y = round(12.1 + int(hashlib.sha1(b"Regnidorch II").hexdigest(), 16) % 80 / 100, 3)
for n, loc, yy, year, lab, why, dn, extra in (
    (4, "Regnidorch II", y, 2025, "1525 to 2525 (midpoint)", "episodes 8 to 11 are set on Regnidorch II", "no date is given; 1525 to 2525 is assumed, 500 years either side of the London scenes, by the owner's rule for undated worlds", dict(v2__yearFrom=1525, v2__yearTo=2525, v2__datePrecision="range")),
    (5, "New New York, New Earth", ne["y"], ne["year"], ne["yearLabel"] + " (assumed: the time of New Earth)", "episodes 16 to 19 are set in the hospital in New New York", "no date is given; the year of New Earth is assumed, because the Duke of Manhattan from that story is there", dict(v2__datePrecision="approximate"))):
    note = "One beat per setting (The Dude, 24 Dec 2026). %s: %s, as a real scene with the Doctor and Yaz. Cast is for this scene, from the wiki plot." % (pg, why); i = "SPL-%s-%d" % (h["id"], n)
    S.append({"host": h["id"], "n": n, "title": h["title"], "location": loc, "y": yy, "year": year, "yearLabel": lab, "band basis": "setting split, 25 Dec 2026", "setting": loc, "source": TAG, "page": pg, "tier": "title+media", "locationConfidence": "medium", "dateConfidence": "low", "note": note})
    put(i, v2__placeRating="medium", v2__dateRating="low", v2__placeRatingReview="25 Dec 2026: %s: %s." % (pg, why), v2__dateRatingReview="25 Dec 2026: assumed. %s: %s." % (pg, dn), v2__locationSource=pg, v2__dateSource=pg + ": " + dn, v2__notes=note, flags=["game", "date-assumed"], **extra, **cast); led.append([h["title"], i, "setting", "", "%s, %s" % (loc, lab), TAG, "applied: %s; %s" % (why, dn)])
for t, w in (("BT-007666", "episodes 4 to 7"), ("BT-007667", "episodes 11 to 15; the date is on a film ticket")):
    b = B[t]; put(b["id"], v2__notes="One beat per setting (The Dude, 24 Dec 2026). %s: %s, a real scene with the Doctor and Yaz. Cast is for this scene, from the wiki plot." % (pg, w), **cast)
who = "ruling (The Dude's reading, 25 Dec 2026)"
put(B["BT-006541"]["id"], v2__locationStatus=who, v2__dateStatus=who); put(B["BT-006622"]["id"], v2__locationStatus=who + "; the source says United Kingdom", flags=B["BT-006622"]["flags"] + ["place-assumed"]); put(B["BT-005536"]["id"], v2__locationStatus="researched: one wiki page gives the lodgings; London is assumed", flags=B["BT-005536"]["flags"] + ["place-assumed"])
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), ne["yearLabel"])
