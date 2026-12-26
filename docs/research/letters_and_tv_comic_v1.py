"""Three copies dropped, eleven more places from the second pass, and the real Second Doctor TV Comic strips given their own issues and settings (The Dude, 26 Dec 2026, 07:47).
TV Comic printed its strips without titles, so guides named them differently. Checked against the checklist in DWM 63, the Tardis Wiki and the strips themselves (private library, not committed). Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 26 Dec 2026, 07:47)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}; Y["London"] = 1.44
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W, T, L = "Tardis Wiki, the story's own page: ", "TARDIS.wiki, the story's own page: ", "Tardis Wiki, The Time Lord Letters: "
S = W[:-2] + ", and the DWM 63 checklist: "
X = [("BT-001315", "BT-001314", "the same strip, TV Comic 824-827"), ("BT-001321", "BT-001312", "the same strip, TV Comic 842-845"), ("BT-002205", "BT-001920", "the Fourth Doctor's episode of the game Infinity")]
YR = lambda y, r, why, lab=None: (y, lab or "%d CE" % y, None, None, "year", r, why)
RG = lambda lo, hi, r, why: ((lo + hi) / 2, "%d to %d (midpoint)" % (lo, hi), lo, hi, "range", r, why)
wide = lambda y: RG(y - 1000, y + 1000, "low", "assumed: no source gives a date; a wide range around the release year, %d" % y)
le = lambda s: "assumed: he writes from where the letter's story happens; " + L + s
F = {
 # second pass
 "BT-005528": ("Starship UK", 11, "medium", T + "a museum aboard Starship UK, then a Dalek saucer; reviews agree", RG(2801, 2900, "medium", "The Comet's review: a 29th century museum aboard Starship UK"), {}),
 "BT-006289": ("The Gallifrey Museum", 12, "medium", T + "a museum of Gallifrey, then Skaro, a forest and Totter's Lane; its distance is assumed", None, {}),
 "BT-001952": ("London and Kent, England", 2, "medium", T + "Kent and London", YR(1976, "medium", T + "1976; a review agrees"), {}),
 "BT-006749": ("Finetime (colony on an alien planet)", 11, "low", "assumed: the Mantraps are the creatures of Dot and Bubble, set on Finetime", None, {}),
 "BT-006743": ("The Time Hotel, London", 1, "low", "assumed from the title: the Time Hotel of Joy to the World", None, {}),
 "BT-004816": ("London", 1, "low", le("to Harriet Jones, 2006"), YR(2006, "medium", L + "2006"), {}),
 "BT-004814": ("Cardiff, Wales", 4, "low", le("A Great Fan, to Charles Dickens, about 1869"), YR(1869, "medium", L + "about 1869"), {}),
 "BT-004820": ("The Mitchells' home, England", 3, "low", le("to Geoff and Sandra Mitchell, 2012"), YR(2012, "medium", L + "2012"), {}),
 "BT-004818": ("Satellite Five, Earth orbit", 7, "low", le("I Want Some Answers, 200,100"), YR(200100, "medium", L + "200,100", "200,100 CE"), {}),
 "BT-004817": ("The Powell Estate, London", 1, "low", le("to Jackie Tyler, November 1987"), YR(1987.87, "medium", L + "November 1987", "November 1987 CE"), {}),
 "BT-004819": ("Raxacoricofallapatorius", 12, "low", le("to a family there, September 2006"), YR(2006.7, "medium", L + "September 2006", "September 2006 CE"), {}),
 # real strips that carried the wrong issue numbers and invented settings
 "BT-001312": ("London", 1, "medium", S + "a Cyber-Mole burrows under London", YR(1970, "medium", W + "1970"), {"era": "Comic • TV Comic #842–845"}),
 "BT-001289": ("South America", 6, "medium", S + "a South American tribe", RG(1965, 1969, "low", "assumed: Earth, around its release in 1967"), {"era": "Comic • TV Comic #812–815"}),
 "BT-001290": ("Verno", 12, "medium", S + "the planet Verno", None, {"era": "Comic • TV Comic #816–819"}),
 "BT-001310": ("Egypt", 6, "medium", S + "Egypt", None, {"era": "Comic • TV Comic #820–823"}),
 "BT-001324": ("CyberCity, on a planet not named", 12, "medium", S + "a planet where the Cybermen are building a city", wide(1968), {"era": "Comic • TV Comic #850–853", "title": "The Cyber Empire"}),
 "BT-001337": ("A jungle planet, not named", 12, "low", S + "an unnamed jungle planet in the Quarks' galaxy", wide(1968), {"era": "Comic • TV Comic #885–889"}),
 # a real strip filed under the wrong Doctor
 "BT-001335": ("A village in Britain", 4, "medium", "the DWM 64 checklist: Britain, TV Comic 992-999; " + W + "a village", None, {"era": "Comic • TV Comic #992–999", "doctor": "3rd Doctor", "v2.masterGroup": "Third Doctor", "v2.masterOrderBeforeCorrection": 356, "v2.masterOrder": 63.5, "companions": "", "note": "TV Comic strip featuring the 3rd Doctor, the last before the move to Countdown."}),
}
UNIT = "Big Finish news: Fractures is set in the year 2000, and Knightfall follows straight on"
for t in ("BT-006992", "BT-006993", "BT-006995", "BT-006996"): F[t] = (None, None, None, None, YR(2000, "medium", UNIT), {})
drops, rows, led = [], [], []
for t, k, why in X:
    assert k in B; w = "%s; held by %s" % (why, k); drops.append([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)]); led.append([B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w])
for t, (p, band, rate, why, dt, more) in F.items():
    b = B[t]; fl = list(b["flags"]) if "flags" in b else []; v = {}
    if p:
        fl = [x for x in fl if x not in ("placeholder-location", "transit-default-unverified", "place-assumed")] + (["place-assumed"] if rate == "low" else [])
        v.update({"location": p, "y": c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 26 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False}); led.append([b["title"], b["id"], "place", b["location"], p, TAG, "applied: " + why])
    if dt:
        y1, lab, lo, hi, prec, r, dw = dt; a = dw.startswith("assumed"); fl = [x for x in fl if x not in ("date-assumed", "year-placeholder")] + (["date-assumed"] if a else [])
        v.update({"year": y1, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": r, "dateConfidence": r, "v2.dateStatus": "interpolated" if a else "sourced", "v2.dateSource": dw, "v2.dateRatingReview": "26 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    if "doctor" in more: led.append([b["title"], b["id"], "doctor", b["doctor"], more["doctor"], TAG, "applied: " + why])
    if "title" in more: led.append([b["title"], b["id"], "title", b["title"], more["title"], TAG, "applied: " + (why or "")])
    v["flags"] = fl; v.update(more); rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
moves = [[B["BT-001335"]["id"], B["BT-001452"]["id"], "after", TAG + ": TV Comic 992-999 follows Trail of Fire, 985-991"]]
for p, x, nl in ((D + "dropped_new_beats_v1.csv", drops, "\n"), (D + "beat_corrections_v1.csv", rows, "\n"), (D + "beat_moves_v1.csv", moves, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in F and F[r[0]][0] and r[2] != "placed": r[2:] = ["placed", F[r[0]][0], F[r[0]][2], F[r[0]][3]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(F), n, len(rows))
