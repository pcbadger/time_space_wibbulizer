"""Places The Dude added to the sheet "Stories without places or dates" (25 Dec 2026, 10:06). Each was checked against the wiki page named. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Sheet places (The Dude, 25 Dec 2026, 10:06)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
P = {"BT-001941": ("Gathwyr", "TARDIS.wiki, Doctor Who and the Vortex Crystal (novel): the setting line names the planet Gathwyr"),
     "BT-000543": ("Robot City, on an unknown planet", "TARDIS.wiki, Dr Who Travels in Space Painting Book (novel): the setting line names Robot City; The Dude: alien worlds"),
     "BT-002507": ("An unnamed planet", "Tardis Wiki (local dump), Season 17 Launch Trailer (TV story): the setting line gives an unnamed planet, and the Doctor says it is August; no year is given, so the assumed range stays")}
FULL = "The Dude read the poem: the Twelfth Doctor talks in the first person about his past lives, and nothing says where. The Tardis Wiki pages Hybrid Incident and Twelfth Doctor/Biography place it during The Doctor's Meditation, which is the wiki's own link, not the poem's"
coord = lambda p: round(12.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
rows, led, res = [], [], {}
def put(t, v, out, why):
    b = B[t]; assert b["v2"]["placeRating"] == "none"; v = dict(v, **{"v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False, "v2.locationSource": why, "v2.placeRatingReview": "25 Dec 2026: %s." % why})
    rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()); led.append([b["title"], b["id"], "place", b["location"], v["location"], TAG, "applied: " + why]); res[t] = [out, v["location"], v["v2.placeRating"], why]
clean = lambda b: [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location", "location-unknown", "no-setting")]
for t, (p, why) in P.items(): put(t, {"location": p, "y": coord(p), "v2.placeRating": "medium", "locationConfidence": "medium", "v2.locationStatus": "researched: one wiki page", "flags": clean(B[t])}, "placed", why)
F = [t for t, b in B.items() if b["title"] == "Full Stop"]; assert len(F) == 12 or len(F) == 11, len(F)
for t in F:
    if B[t]["v2"]["placeRating"] == "none": put(t, {"location": "No setting (poem)", "v2.placeRating": "low", "locationConfidence": "low", "v2.locationStatus": "ruling", "flags": clean(B[t]) + ["no-setting"]}, "no setting", FULL)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\r\n").writerows(led)
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8")))
hit = set()
for r in R:
    if r[0] in res: r[2:] = res[r[0]]; hit.add(r[0])
with open(p, "w", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(R)
import collections; print(len(res), "changed; in the 311:", len(hit), collections.Counter(r[2] for r in R[1:])); print([(B[t]["title"], B[t].get("doctor"), B[t]["location"], B[t]["v2"]["placeRating"]) for t in F if t not in res])
