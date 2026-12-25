"""The Dude, 25 Dec 2026, 11:58: retire A Genius of War (a mistyped second copy of A Genius For War) and 50 Years (a trailer that adds nothing new), and look at the other stories in the charity anthology Perfect Timing. Sources, read 25 Dec: Fanlore, Perfect Timing (a plot line for each story); Tardis Wiki, Perfect Timing (contents and back-cover text). Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Perfect Timing (The Dude, 25 Dec 2026, 11:58)"; F = "Fanlore, Perfect Timing"; W = "Tardis Wiki, Perfect Timing"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
coord = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
P = {
 "BT-002514": ("A council estate, Britain", coord("A council estate, Britain", 4), (2010.5, 2001, 2020), False, F + ": a council estate in the early 21st century; Britain is inferred from the words council estate"),
 "BT-002837": ("The Doctor's TARDIS", -2.12, None, False, F + ": set in the heart of the TARDIS"),
 "BT-003132": ("Melkos 3", coord("Melkos 3", 11), (2904, 2754, 3054), True, F + ": the planet Melkos 3, whose colony has vanished; no date, so the owner's default range for undated human colonies. That the colony is human is assumed"),
 "BT-003245": ("Santaland amusement centre, Earth", coord("Santaland amusement centre, Earth", 6), None, False, F + ": the Santaland amusement centre on Earth, on Christmas Day; no year is given. " + W + ": the back cover has the Sixth Doctor and Grant with a theme park Santa Claus"),
 "BT-003860": ("Temple of In'sav'aar", coord("Temple of In'sav'aar", 12), None, False, F + ": the temple of In'sav'aar, on a world not named. " + W + ": the back cover has the Seventh Doctor and Chris at In'sav'aar"),
 "BT-004063": ("Dellah", 11.65, (2595, 2593, 2596), True, F + ": the Doctor meets Bernice in the Witch and Whirlwind. The wiki has that bar by Bernice's rooms at St Oscar's University, which is on Dellah, and Dellah is mentioned in the story. Year assumed from her other Dellah stories (2593 to 2596)")}
N = {"BT-003246": F + ": travels with Grant; Thoros Beta and the Bi-Al Foundation are mentioned, but no main place is given", "BT-004008": F + ": an auction where the Doctor buys the last surviving human; no place or date is given", "BT-001349": F + " and " + W + ": in the 1999 reprint only; no place or date is given"}
rows, led, res = [], [], {}
for t, (p, y, d, ad, why) in P.items():
    b = B[t]; assert b["v2"]["placeRating"] == "none", t
    v = {"location": p, "y": y, "locationConfidence": "low", "v2.placeRating": "low", "v2.placeRatingReview": "25 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "researched: one outside page", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    if d:
        lab = "%d to %d (midpoint)" % d[1:]; v.update({"year": d[0], "yearLabel": lab, "v2.yearFrom": d[1], "v2.yearTo": d[2], "v2.datePrecision": "range", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateStatus": "interpolated" if ad else "researched: one outside page", "v2.dateSource": why, "v2.dateRatingReview": "25 Dec 2026: %s%s." % ("assumed. " if ad else "", why), "flags": [x for x in b["flags"] if x != "date-assumed"] + (["date-assumed"] if ad else [])}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + why])
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]; led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why]); res[t] = ["placed", p, "low", why]
for t, why in N.items(): rows.append([B[t]["id"], "v2.placeRatingReview", json.dumps((B[t]["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % why, ensure_ascii=False), TAG]); led.append([B[t]["title"], B[t]["id"], "place", B[t]["location"], B[t]["location"], TAG, "still unknown: " + why])
G = {"BT-004018": "the same audio as A Genius For War, title mistyped; held by BT-004610 (War Doctor), like the rest of Once and Future", "BT-001619": "a trailer made of earlier moments with stand-ins; it adds nothing new"}
drop = [[B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, w in G.items()]; led += [[B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, w in G.items()]
def add(p, r, e="\n"):
    with open(p, "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator=e).writerows(r)
add(D + "beat_corrections_v1.csv", rows); add(D + "dropped_new_beats_v1.csv", drop); add("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")
add("docs/migration/identity_changes_v1.csv", [["25 Dec 2026", "merge", B["BT-004018"]["storyId"], B["BT-004610"]["storyId"], "A Genius of War is A Genius For War with the title mistyped, held by BT-004610", "The Dude"]], "\r\n")
p = "docs/research/stand_in_places_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8")))
for r in R:
    if r[0] in res: r[2:] = res[r[0]]
with open(p, "w", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(R)
import collections; print(collections.Counter(r[2] for r in R[1:]), sum(r[0] in res for r in R))
