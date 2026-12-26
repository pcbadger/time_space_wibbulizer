"""Second and Third Doctor entries fitted to the Eyespider base chronology (The Dude, 26 Dec 2026, 10:04). Run once from the repo root. Nothing is retired."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Eyespider base (The Dude, 26 Dec 2026, 10:04)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
P = lambda d, n: "Eyespider, %s Doctor, line %d" % (d, n)
M = [  # entry, host, side, new order, reason
 ("BT-001081", "BT-001024", "after", 64.5, P("Second", 53) + ": The Way Forward, after The Great Space Elevator"),
 ("BT-001312", "BT-001319", "after", 339.5, P("Second", 254) + ": The Big Dig, TV Comic 842-845, after The Witches"),
 ("BT-001291", "BT-000995", "after", 35.5, P("Second", 29) + ": his part of Supremacy of the Cybermen falls during The Moonbase"),
 ("BT-001374", "BT-001022", "after", 62.5, P("Second", 50) + ": his part of Return to Telos falls during The Tomb of the Cybermen"),
 ("BT-001123", "BT-000834", "after", 220.5, P("Second", 168) + ": Prelude to First Frontier, after Tales from the Vault"),
 ("BT-001224", "BT-001234", "after", 273.5, P("Second", 208) + ": Humpty Dumpty opens The Potential Daleks, after The Vanishing Point"),
 ("BT-001602", "BT-001427", "before", 35.5, P("Third", 27) + ": The Rocks from Venus, before Binary"),
 ("BT-007651", "BT-000224", "before", 111.5, P("Third", 96) + ": The Man in the Ion Mask, after The Switching and before The Forgotten"),
 ("BT-001586", "BT-000111", "after", 369.5, P("Third", 274) + ": Faithful Friends, after All-Consuming Fire"),
 ("BT-001765", "BT-001783", "before", None, P("Third", 303) + ": Interference, book two, before Doomcloud"),
 ("BT-001764", "BT-001765", "before", 421.5, P("Third", 303) + ": Interference, book one, after The Monster of Peladon"),
 ("BT-001417", "BT-001463", "after", 73.5, P("Third", 60) + ": Prelude to White Darkness, after Terror of the Autons"),
 ("BT-001666", "BT-001965", "after", 121, "TV Comic 1251-1258: after The Space Ghost! and before Virus; it was still ordered among the Third Doctor's stories"),
]
rows, led = [], []
def put(t, k, x): rows.append([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG])
for t, h, side, o, why in M:
    if o is not None: put(t, "v2.masterOrderBeforeCorrection", B[t]["v2"].get("masterOrder")); put(t, "v2.masterOrder", o)
    led.append([B[t]["title"], B[t]["id"], "order", B[t]["v2"].get("masterOrder") or "", "%s %s" % (side, B[h]["title"]), TAG, "applied: " + why])
put("BT-001666", "v2.masterGroup", "Fourth Doctor"); put("BT-001067", "v2.masterGroup", "Third Doctor"); put("BT-001667", "v2.masterGroup", "Second Doctor"); put("BT-001448", "v2.masterOrder", 58); put("BT-001081", "era", "Audio • Short Trips 2")
with open(D + "beat_moves_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[h]["id"], side, "%s: %s" % (TAG, why)] for t, h, side, o, why in M)
# the Weave: Eyespider's note says he saved their world
w = "Eyespider, Third Doctor, line 278: he saved the Weave world; where it is is not said"; put("BT-001742", "location", "The Weave's home world (best guess)"); put("BT-001742", "y", c("The Weave's home world", 12)); put("BT-001742", "v2.bestGuess", w); put("BT-001742", "v2.locationSource", "best guess, no confidence: " + w)
led.append([B["BT-001742"]["title"], B["BT-001742"]["id"], "place", B["BT-001742"]["location"], "The Weave's home world (best guess)", TAG, "applied: " + w])
g = "docs/research/best_guesses_v1.csv"; Q = list(csv.reader(open(g, encoding="utf-8")))
for r in Q:
    if r[0] == "BT-001742": r[3], r[5] = "The Weave's home world", w
with open(g, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
# entries on the list we did not hold
def new(i, host, after, doc, grp, mo, era, title, p, band, comp, lo, hi, rate, psrc, dsrc, note, cat="comic", ex=()):
    a = dsrc.startswith("assumed"); pa = psrc.startswith("assumed"); lab = "%d to %d (midpoint)" % (lo, hi)
    return {"id": i, "doctor": doc, "era": era, "title": title, "location": p, "year": (lo + hi) / 2, "yearLabel": lab, "y": c(p, band), "transit": "vortex", "companions": comp, "friends": "", "event": note, "note": note, "category": cat, "flags": [cat] + (["place-assumed"] if pa else []) + (["date-assumed"] if a else []) + list(ex), "locationConfidence": rate, "dateConfidence": "low", "hostBeat": B[host]["id"], "after": after,
     "v2": {"masterRow": B[host]["v2"]["masterRow"], "masterGroup": grp, "masterOrder": mo, "media": "Comic" if cat == "comic" else "Other", "beatSource": "added from the Eyespider list, 26 Dec 2026, 10:04", "sourceIds": [i], "locationStatus": "sourced" if not pa else "interpolated", "locationSource": psrc, "placeRating": rate, "placeRatingReview": "26 Dec 2026: %s." % psrc, "datePrecision": "range", "dateStatus": "interpolated", "dateSource": dsrc, "dateRating": "low", "dateRatingReview": "26 Dec 2026: %s." % dsrc, "masterOrderReview": "26 Dec 2026: placed where the Eyespider list has it.", "castRating": "low", "castSource": "INFERRED from the stories on either side"}}
LIB = "assumed: the other Doctors' parts of the same comic are at the Library"; SAME = "assumed: the same range as the other Doctors' parts"
add = [new("TVC-2-CHA", "BT-001359", False, "2nd Doctor", "Second Doctor", 385.5, "Comic • TV Comic Holiday Special 1969", "The Champion", "A sports arena, not named", 12, "", 969, 2969, "low", "assumed: Tardis Wiki, the story's own page: an arena run by a gorilla-like race; no planet is named", "assumed: no source gives a date; a wide range around the release year, 1969", "He is made to wrestle in an alien arena, a Cyberman among his opponents."),
       new("EYE-2-STITCH", "BT-001049", True, "2nd Doctor", "Second Doctor", 85.5, "Comic", "A Stitch in Time", B["BT-000290"]["location"], 12, "", 1513, 2513, "low", LIB, SAME, "The Second Doctor's part of a comic with many Doctors; Eyespider has it during The Ice Warriors."),
       new("EYE-3-STITCH", "BT-001522", True, "3rd Doctor", "Third Doctor", 139.5, "Comic", "A Stitch in Time", B["BT-000290"]["location"], 12, "", 1513, 2513, "low", LIB, SAME, "The Third Doctor's part of a comic with many Doctors; Eyespider has it during The Sea Devils. Not the TV Action strip of the same name."),
       new("EYE-3-LAIKA", "BT-001776", True, "3rd Doctor", "Third Doctor", 416.5, "Untelevised • seen in Alien Bodies", "Untelevised: burying Laika", "Quiescia", 12, "Sarah Jane Smith", 1957, 1975, "medium", "the story text, Alien Bodies (private library, not committed): he and Sarah bury Laika on Quiescia", "assumed: after Laika's flight in 1957 and in Sarah's time", "He and Sarah bury Laika, as the opening of Alien Bodies tells.", "untelevised"),
       new("EYE-3-JASON", "BT-001813", True, "3rd Doctor", "Third Doctor", 454, "Untelevised • before The Ultimate Adventure", "Untelevised: rescue of Jason", "Paris, France", 5, "", 1789, 1799, "low", "assumed: Eyespider, Third Doctor, line 328: Revolutionary France; Paris is assumed", "assumed: the years of the Revolution", "He saves a young aristocrat, Jason, from execution; Jason then travels with him.", "untelevised")]
p = D + "added_beats_v1.json"; X = json.load(open(p, encoding="utf-8")) + add
json.dump(X, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(p, "a").write("\n")
for b in add: led.append([b["title"], b["id"], "story", "not held", "added", TAG, "applied: on the Eyespider list"])
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
print(len(M), len(add), len(rows))
