"""Unseen events that a story only mentions (The Dude, 24 Dec 2026, 15:05 and 15:20): recorded without showing the Doctor as being in that story. The beat is named after the event, gets a story ID of its own,
and v2.mentionedIn holds the story that mentions it (storyId, title, doctor). Place and date are the event's own where the source gives them; otherwise assumed, low and flagged.
The 262 beats marked "footnote (scene in another story)" were checked against the wiki page and the Doctor's biography page. Only those where the Doctor is not in the cast and the event is only referred to are converted;
real appearances (flashbacks, prologues, cameos) stay with their story. Also retires five copies filed under the wrong Doctor (15:20). Run once from the repo root, last; then the build and story_register, twice."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Mentioned in (The Dude, 24 Dec 2026)"
F = {f: json.load(open(f, encoding="utf-8"))["beats"] for f in sorted(glob.glob("data/*.json")) if "manifest" not in f}
B = {b["v2"]["btId"]: (b, f) for f, l in F.items() for b in l}
WHO = {1: "First", 2: "Second", 3: "Third", 4: "Fourth", 5: "Fifth", 6: "Sixth", 7: "Seventh", 8: "Eighth", 10: "Tenth", 11: "Eleventh", 12: "Twelfth", 13: "Thirteenth"}
# BT ID: (event, host Doctor number, keep place, keep date, what the source says)
E = {"BT-003268": ("defeat of the Krotons", 8, 0, 0, "the Sixth Doctor's biography page has him defeating the Krotons; the story only recalls it"),
     "BT-003439": ("defeat of the bonepuppets", 7, 1, 1, "the bonepuppets were stopped thirty years before the story; it does not say which Doctor"),
     "BT-001742": ("rescue of the Weave", 11, 0, 0, "the Doctor once saved the Weave; it does not say which Doctor"),
     "BT-001642": ("first visit to Karfel, with Jo", 6, 1, 1, "the Third Doctor and Jo visited Karfel before this story"),
     "BT-002406": ("first meeting with Laurence", 6, 0, 0, "Laurence first met the Doctor in his fourth incarnation"),
     "BT-002408": ("promise to Laurence", 8, 0, 0, "the Doctor makes good an earlier promise to Laurence; probably the same event as BT-002406"),
     "BT-002855": ("joining the Hexen Bridge school board", 7, 2, 0, "after returning Will home, the Fifth Doctor took a seat on the board of governors with Jane's help"),
     "BT-001056": ("sending Ace and Benny to Antarctica", 2, 0, 1, "the Seventh Doctor had Ace and Benny deliver Stuart Mallory; he is not in the story"),
     "BT-002997": ("sending Ace and Hex to Monte Carlo", 5, 1, 1, "the Seventh Doctor sent Ace and Hex after the Veiled Leopard; he is not in the cast"),
     "BT-001200": ("swapped out of time by the Sixth Doctor", 6, 1, 1, "the Second Doctor vanishes and the Sixth takes his place"),
     "BT-000416": ("swapped out of time by the Fifth Doctor", 5, 1, 1, "the First Doctor's place is taken by the Fifth"),
     "BT-001569": ("swapped out of time by the Seventh Doctor", 7, 1, 1, "the Third Doctor's place is taken by the Seventh"),
     "BT-000531": (None, 3, 0, 0, "no detail in either wiki page"), "BT-006274": (None, 13, 0, 0, "no detail in either wiki page"), "BT-000575": (None, 13, 0, 0, "no detail in either wiki page"), "BT-000589": (None, 11, 0, 0, "no detail in either wiki page"),
     "BT-000701": (None, 2, 0, 0, "no detail in either wiki page"), "BT-000703": (None, 2, 0, 0, "no detail in either wiki page"), "BT-000758": (None, 1, 0, 0, "no detail in either wiki page")}
rows, led = [], []
def put(b, v, why): rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), why] for k, x in v.items())
for t, (what, hd, kp, kd, src) in E.items():
    b, f = B[t]; host, hdoc = b["title"], WHO[hd] + " Doctor"; title = "Untelevised: " + what if what else "Untelevised adventure mentioned in " + host
    fl = [x for x in b.get("flags") or [] if x not in ("placeholder-location", "date-assumed", "place-assumed", "comic", "novel", "audio", "untelevised")]
    v = {"title": title, "category": "untelevised", "era": "Untelevised • mentioned in " + host, "event": "[📜] Mentioned in %s (%s story), not seen there" % (host, hdoc), "v2.media": "Other", "v2.mentionedIn": {"storyId": b["storyId"], "title": host, "doctor": hdoc}, "v2.originalTitle": host}
    if kp == 2: v.update({"location": "Hexen Bridge, England", "y": 3.5, "v2.placeRating": "low", "v2.placeRatingReview": "24 Dec 2026: the school whose board he joins."})
    elif not kp:
        v.update({"location": "Unknown location (assumed: drawn in the Vortex)", "y": -3.5, "v2.placeRating": "low", "v2.placeRatingReview": "24 Dec 2026: the earlier place belonged to the story that mentions this event; its own place is not known."}); fl.append("place-assumed")
    yr = {"BT-002855": (1984, 2000, "after The Awakening, 1984"), "BT-003439": (1480, 1480, "thirty years before the story's 1510 scene")}.get(t)
    if yr:
        lo, hi, w = yr; v.update({"year": (lo + hi) / 2, "yearLabel": "%s (assumed: %s)" % ("%d CE" % lo if lo == hi else "%d CE to %d CE" % (lo, hi), w), "v2.yearFrom": None if lo == hi else lo, "v2.yearTo": None if lo == hi else hi, "v2.datePrecision": "year" if lo == hi else "range",
                  "dateConfidence": "low", "v2.dateRating": "low", "v2.dateRatingReview": "24 Dec 2026: assumed, %s." % w}); fl.append("date-assumed")
    elif not kd:
        l = F[f]; i = l.index(b); prev = next((x for x in reversed(l[:i]) if x["v2"]["btId"] not in E and abs(x["year"] - 2000) <= 10000), None); c = round(prev["year"]) if prev else 2000
        v.update({"year": float(c), "yearLabel": "%d CE to %d CE (assumed: after %s)" % (c - 1000, c + 1000, prev["title"] if prev else "start of the run"), "v2.yearFrom": c - 1000, "v2.yearTo": c + 1000, "v2.datePrecision": "range", "dateConfidence": "low",
                  "v2.dateRating": "low", "v2.dateRatingReview": "24 Dec 2026: the earlier date belonged to the story that mentions this event; assumed from the story before it in this Doctor's run."}); fl.append("date-assumed")
    elif "date-assumed" in (b.get("flags") or []): fl.append("date-assumed")
    v["flags"] = ["untelevised"] + fl; put(b, v, TAG + ": " + src); led.append([title, b["id"], "identity", host, "mentioned in %s; %s" % (host, src), "Tardis Wiki story and biography pages", "applied: owner ruling of 24 Dec 2026, 15:20"])
b = B["BT-000015"][0]; g = next(x for x, _ in B.values() if x["title"].startswith("Time & Time Again") and x["location"].startswith("Gallifrey") and x["doctor"].startswith("1st"))
put(b, {"location": "Gallifrey — departure (Nightshade prologue)", "y": g["y"], "year": g["year"], "yearLabel": "%s" % g["yearLabel"], "v2.placeRating": "low", "v2.dateRating": "low", "v2.placeRatingReview": "24 Dec 2026: the prologue shows the First Doctor leaving Gallifrey; he is not in the 1960s village.",
        "v2.dateRatingReview": "24 Dec 2026: same date as the other departure from Gallifrey (%s)." % g["v2"]["btId"], "v2.locationBeforeCorrection": b["location"], "v2.yearBeforeCorrection": b["yearLabel"]}, TAG + ": the prologue is his departure from Gallifrey")
DROP = [("V2-THIRDD-0197", "Trading Futures", "Eighth", "BT-001574"), ("V2-THIRDD-0286", "Deep Blue", "Fifth", "BT-001659"), ("V2-FOURTH-0523", "Goth Opera", "Fifth", "BT-002329"), ("V2-FIFTHD-0031", "The Deadstone Memorial", "Eighth", "BT-002597"), ("V2-SIXTHD-0510", "The Fall of Yquatine", "Eighth", "BT-003482")]
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, t, "Filed under the wrong Doctor: the %s Doctor's story, already there as %s (master list ruling 'doctor change'; The Dude, 24 Dec 2026, 15:20: retire)" % (d, k)] for i, t, d, k in DROP)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(E), "converted,", len(DROP), "retired")
