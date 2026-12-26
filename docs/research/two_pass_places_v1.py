"""The remaining entries with no place, two passes each (The Dude, 25 Dec 2026, 21:57). Pass one: every wiki page that cites the story, and the private library. Pass two: the web.
Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 25 Dec 2026, 21:57)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}; Y["The Doctor's TARDIS"] = -2.12; Y["London"] = 1.44; Y["Gallifrey"] = 13.15
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, T, M = "Tardis Wiki, local dump: ", "TARDIS.wiki, the story's own page: ", "Doctor Who Magazine (private library, not committed): "
F = {
 "BT-001825": ("Ollendorf 2", 12, "medium", T + "the Doctor finds the remains on Ollendorf 2; Ameron is only in the tale he is told", (973, 2973, "low", "assumed: no source gives a date; the old 1987 belonged to the Seventh Doctor audio of the same title")),
 "BT-002462": ("Iping, Sussex, England", 3, "medium", T + "Iping and Port Stowe; the Doctor tells the tale, and where he tells it from is not given", (1890, 1900, "low", "assumed: the decade of the H. G. Wells novel it adapts")),
 "BT-004778": ("The Doctor's TARDIS", -2, "medium", T + "the Doctor questions both Roses together in the TARDIS", None),
 "BT-005628": ("Vorgenson's live show, venue not named", 4, "low", T + "an auditorium the showman has filled with monsters; no planet or city is named, Britain is assumed from the tour", (2008, 2012, "low", "assumed: around the 2010 tour")),
 "BT-007312": ("London", 1, "medium", M + "issues 286, 289 and 341 set it in Victorian London", (1837, 1901, "medium", M + "Victorian")),
 "BT-007313": ("A black-ops space station, orbiting a black hole", 11, "medium", M + "issues 306 and 341 set it on a space station near a black hole", (2901, 3000, "medium", M + "issue 341, thirtieth century")),
 "BT-005719": ("Golgauth", 12, "medium", W + "Fast Asleep has the Eleventh Doctor and is set on Golgauth, and the Golgauth page lists him as a visitor", None),
 "BT-007300": ("The Museum of the Bizarre", 12, "medium", T + "he takes his TARDIS back from the museum, then visits three points in human history; its distance is assumed", None),
 "BT-000625": ("Gallifrey", 13, "low", "assumed: first listed as The Cyber Files, whose other Doctors' entries are on Gallifrey", None),
 "BT-002463": ("London", 1, "low", "assumed: first listed as Dr. Jekyll and Mr. Hyde, a comic of the novel, which is set in London", (1880, 1890, "low", "assumed: the decade of the novel it adapts")),
 "BT-002652": ("A planet in the Latot system", 12, "medium", W + "the story's own page: a planet, the Latot system", None),
}
rows, led = [], []
for t, (p, band, rate, why, dt) in F.items():
    b = B[t]; fl = [x for x in b["flags"] if x not in ("placeholder-location", "transit-default-unverified", "place-assumed")] + (["place-assumed"] if rate == "low" else [])
    v = {"location": p, "y": c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026, two passes: %s." % why, "v2.locationSource": why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}
    led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why])
    if dt:
        lo, hi, r, dw = dt; a = dw.startswith("assumed"); lab = "%d to %d (midpoint)" % (lo, hi); fl = [x for x in fl if x not in ("date-assumed", "year-placeholder")] + (["date-assumed"] if a else [])
        v.update({"year": (lo + hi) / 2, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": "range", "v2.dateRating": r, "dateConfidence": r, "v2.dateStatus": "interpolated" if a else "sourced", "v2.dateSource": dw, "v2.dateRatingReview": "25 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    v["flags"] = fl; rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in F: r[2:] = ["placed", F[r[0]][0], F[r[0]][2], F[r[0]][3]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(F), n, len(rows))
