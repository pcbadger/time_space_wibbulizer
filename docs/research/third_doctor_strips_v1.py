"""Third and Fourth Doctor strips from TV Comic, Countdown and TV Action given their own issues, settings and companions; two strips we lacked added (The Dude, 26 Dec 2026, 08:25). Also Chas's leads and date queries of 08:26 and 08:36.
Checked against the checklists in DWM 64, 65 and 66 (private library, not committed) and the Tardis Wiki. Later Doctors' reprints are kept. Nothing is retired here. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Guide places (The Dude, 26 Dec 2026, 08:25)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
B = {b["v2"]["btId"]: b for b in A}; Y = {b["location"]: b["y"] for b in A}; Y["London"] = 1.44
c = lambda p, band: Y.get(p) or round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W = "Tardis Wiki, the story's own page: "
yr = lambda y, r, why, lab=None: (y, lab or "%d CE" % y, None, None, "year", r, why)
rg = lambda lo, hi, r, why: ((lo + hi) / 2, "%d to %d (midpoint)" % (lo, hi), lo, hi, "range", r, why)
S70 = rg(1970, 1979, "medium", W + "the 1970s")
wide = lambda y: rg(y - 1000, y + 1000, "low", "assumed: no source gives a date; a wide range around the release year, %d" % y)
LIZ = lambda: yr(1970, "low", "the UNIT era of the early strips; " + W + "the 1970s")
BRIG = "Brigadier Lethbridge-Stewart"
P = lambda place, band, rate, s: (place, band, rate, W + s)
F = {  # id: (place or None, date or None, issues or None, companions or None, other fields)
 "BT-001397": (P("England", 3, "medium", "a zoo and a school"), LIZ(), "TV Comic #944–949", BRIG, {}),
 "BT-001403": (P("England", 3, "medium", "England"), LIZ(), "TV Comic #950–954", BRIG, {}),
 "BT-001404": (P("Cragwell, West Country, England", 3, "medium", "Cragwell"), LIZ(), "TV Comic #955–959", BRIG, {}),
 "BT-001424": (None, None, None, "Liz Shaw, " + BRIG, {"note": "Also called The Metal Eaters. A different strip, The Metal-Eaters, ran in TV Comic 1184-1190."}),
 "BT-001803": (P("Yorkshire Dales, England", 3, "medium", "the Yorkshire Dales, then Blackpool"), S70, "TV Comic #1184–1190", "", {"title": "The Metal-Eaters", "note": "3rd Doctor TV Comic strip, reprinted with the 4th Doctor in TV Comic 1409-1415. The earlier strip in 960-964 is The Mysterious Meteorite."}),
 "BT-001804": (P("Yorkshire Dales, England", 3, "medium", "the Yorkshire Dales, then Blackpool; a reprint of the 3rd Doctor strip"), S70, None, "", {}),
 "BT-001602": (None, LIZ(), "TV Comic #970–976", None, {}),
 "BT-001497": (None, S70, "Countdown #1–5", "", {"event": "[💬] First Countdown Comic Strip (Polystyle)", "note": "First 3rd Doctor strip in Countdown."}),
 "BT-001498": (None, S70, "Countdown #6–13", "", {"note": "3rd Doctor strip in Countdown."}),
 "BT-007344": (None, None, "Countdown #6–13", "", {}),
 "BT-001662": (P("Vogan spaceship", 12, "medium", "a Vogan ship, then the Vogan planet"), wide(1971), "Countdown #15–22", "", {}),
 "BT-001665": (P("Puddlesfield, England", 3, "medium", "the village of Puddlesfield"), S70, "Countdown #23–32", "", {}),
 "BT-001671": (None, S70, "Countdown #47–54", "", {"event": "[💬] Countdown Comic Strip (Polystyle)", "note": "3rd Doctor strip in Countdown."}),
 "BT-007358": (None, None, "Countdown #47–54", "", {}),
 "BT-001675": (P("The Ugrakks' planet, not named", 12, "low", "a planet with no name"), wide(1972), "TV Action #79–88", "", {}),
 "BT-001688": (None, rg(1947, 1991, "low", W + "some time in the Cold War"), "TV Action #112", "", {"note": "3rd Doctor strip in TV Action, reprinted with the 4th Doctor as Invasion."}),
 "BT-007359": (None, None, "TV Action #112", "", {}),
 "BT-001703": (P("A dying planet, not named", 12, "low", "a planet with no name"), wide(1973), "TV Action #120", "", {}),
 "BT-001704": (P("A dying planet, not named", 12, "low", "a planet with no name; a reprint of the 3rd Doctor strip"), wide(1973), None, None, {}),
 "BT-001707": (P("England", 3, "medium", "England, then inside a living computer in space"), S70, "TV Action #125–129", "", {"note": "3rd Doctor strip in TV Action."}),
 "BT-001448": (P("A desert island, Caribbean", 6, "medium", "an island in the Caribbean"), S70, "TV Comic Annual 1971", BRIG, {"note": "3rd Doctor strip in the TV Comic Annual 1971."}),
 "BT-001666": (P("Ercos", 12, "medium", "the planet Ercos"), wide(1976), "TV Comic #1251–1258", None, {}),
 "BT-001552": (None, S70, "Doctor Who Annual 1974", "Jo Grant, %s, Mike Yates" % BRIG, {"event": "[💬] Doctor Who Annual Comic Strip", "note": "3rd Doctor strip in the Doctor Who Annual 1974."}),
 "BT-007348": (None, None, "Doctor Who Annual 1974", "Jo Grant, %s, Mike Yates" % BRIG, {}),
 "BT-001692": (None, S70, "Doctor Who Holiday Special 1973", None, {"event": "[💬] Holiday Special Comic Strip (Polystyle)", "note": "3rd Doctor strip in the Doctor Who Holiday Special 1973."}),
 "BT-001694": (None, S70, "Doctor Who Holiday Special 1973", BRIG, {"event": "[💬] Holiday Special Comic Strip (Polystyle)", "note": "3rd Doctor strip in the Doctor Who Holiday Special 1973."}),
 "BT-001847": (None, S70, "TV Comic #1204–1214", None, {}),
 "BT-002569": (P("Dalek space station", 12, "medium", "Earth, the Time Lords' planet and a Dalek space station; its distance is assumed"), wide(1975), "TV Comic #1215–1222", None, {}),
 "BT-001958": (None, wide(1975), "TV Comic #1223–1231", None, {}),
 "BT-001959": (None, None, "TV Comic #1232–1238", None, {}),
 "BT-000289": (("The ruins of London", 1, "medium", W + "the ruins of the British Library"), yr(5000, "medium", W + "the year 5000"), None, None, {}),
 # labels that still quoted the old issue numbers; the dates stand (Chas, 08:26)
 "BT-001335": (None, yr(2971, "medium", W + "he finds himself in 2971"), None, None, {}),
 "BT-001310": (None, yr(1880, "high", "the strip's own captions give 1880 (private library, not committed); the Tardis Wiki agrees"), None, None, {}),
 "BT-001290": (None, rg(2900, 2999, "medium", "the strip's own caption gives the 30th century (private library, not committed); the Tardis Wiki agrees"), None, None, {}),
 "BT-004814": (None, yr(1869, "medium", "Tardis Wiki, The Time Lord Letters: about 1869", "about 1869 CE"), None, None, {}),
 # Chas's leads, 08:36
 "BT-003662": (("New Starhome", 11, "medium", "Chas, 26 Dec 2026, 08:36: Time Lord (Virgin, 1991), chapter 1, has the Seventh Doctor and Ace outside in the square there; the page was not reread; its distance is assumed"), None, None, None, {}),
 "BT-007158": (("Space near Vega", 11, "low", "assumed: the picture book opens with an evacuation near Vega (Chas, 26 Dec 2026, 08:36); ship, orbit or surface is not settled"), None, None, None, {}),
 "BT-006496": (("The Jurassic Coast, England", 3, "medium", "Chas, 26 Dec 2026, 08:36: Big Finish's own page has the second story at a dig on the Jurassic Coast"), None, None, None, {}),
 "BT-007143": (None, (1970.78, "12 October 1970 CE", None, None, "day", "medium", "Chas, 26 Dec 2026, 08:36: the publisher's description has the world end on 12 October 1970"), None, None, {}),
}
rows, led = [], []
def place(b, v, fl, p, band, rate, why):
    if rate == "low": fl.append("place-assumed")
    v.update({"location": p, "y": c(p, band), "locationConfidence": rate, "v2.placeRating": rate, "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 26 Dec 2026: %s." % why, "v2.locationSource": why, "v2.locationStatus": "sourced", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False})
for t, (pl, dt, iss, comp, more) in F.items():
    b = B[t]; fl = list(b["flags"]); v = {}
    if pl:
        fl = [x for x in fl if x not in ("placeholder-location", "transit-default-unverified", "place-assumed", "no-setting")]; place(b, v, fl, *pl); led.append([b["title"], b["id"], "place", b["location"], pl[0], TAG, "applied: " + pl[3]])
    if dt:
        y1, lab, lo, hi, prec, r, dw = dt; a = dw.startswith("assumed"); fl = [x for x in fl if x not in ("date-assumed", "year-placeholder")] + (["date-assumed"] if a else [])
        v.update({"year": y1, "yearLabel": lab, "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": prec, "v2.dateRating": r, "dateConfidence": r, "v2.dateStatus": "interpolated" if a else "sourced", "v2.dateSource": dw, "v2.dateRatingReview": "26 Dec 2026: %s." % dw}); led.append([b["title"], b["id"], "date", b["yearLabel"], lab, TAG, "applied: " + dw])
    if iss: v["era"] = "Comic • " + iss; led.append([b["title"], b["id"], "issues", b["era"], v["era"], TAG, "applied: the DWM 64 to 66 checklists and the Tardis Wiki"])
    if comp is not None and comp != (b.get("companions") or ""): v["companions"] = comp; led.append([b["title"], b["id"], "companions", b.get("companions") or "", comp, TAG, "applied: " + W + "its cast list"])
    if "title" in more: led.append([b["title"], b["id"], "title", b["title"], more["title"], TAG, "applied: " + W + "the title"])
    if fl != b["flags"]: v["flags"] = fl
    v.update(more); rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items())
# two strips we did not hold
def new(i, host, doc, grp, iss, title, p, band, comp, dt, why):
    h = B[host]; y1, lab, lo, hi, prec, r, dw = dt; a = dw.startswith("assumed"); mo = h["v2"]["masterOrder"]
    return {"id": i, "doctor": doc, "era": "Comic • " + iss, "title": title, "location": p, "year": y1, "yearLabel": lab, "y": c(p, band), "transit": "vortex", "companions": comp, "friends": "", "event": "TV strip (Polystyle)", "note": why, "category": "comic", "flags": ["comic"] + (["date-assumed"] if a else []), "locationConfidence": "medium", "dateConfidence": r, "hostBeat": h["id"], "after": True,
     "v2": {"masterRow": "%s #%s" % (grp, mo), "masterGroup": grp, "masterOrder": mo, "media": "Comic", "beatSource": "added from the Tardis Wiki and the DWM checklists, 26 Dec 2026, 08:25", "sourceIds": [i], "locationStatus": "sourced", "locationSource": W + p, "placeRating": "medium", "placeRatingReview": "26 Dec 2026: %s%s; its distance is assumed." % (W, p), "datePrecision": prec, "dateStatus": "interpolated" if a else "sourced", "dateSource": dw, "dateRating": r, "dateRatingReview": "26 Dec 2026: %s." % dw, "masterOrderReview": "26 Dec 2026: placed in order of issue.", "castRating": "medium", "castSource": W + "its cast list"}}
p = D + "added_beats_v1.json"; add = json.load(open(p, encoding="utf-8"))
add += [new("TVA-3-POD", "BT-001671", "3rd Doctor", "Third Doctor", "Countdown and TV Action #55–62", "The Planet of the Daleks", "Skaro", 12, "", wide(1972), "3rd Doctor strip in Countdown, which became TV Action in issue 58. Not the television story of 1973."),
        new("TVC-4-ORB", "BT-002038", "4th Doctor", "Fourth Doctor", "TV Comic #1334–1340", "The Orb", "Stracton spaceship", 12, "Leela", yr(1977, "medium", W + "1977"), "4th Doctor TV Comic strip, the first with Leela.")]
json.dump(add, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(p, "a").write("\n")
p = D + "split_beats_v1.json"; sp = json.load(open(p, encoding="utf-8"))
sp.append({"host": B["BT-000289"]["id"], "n": 1, "title": "A Stitch in Time", "location": "New York", "y": c("New York", 6), "year": 1872.0, "yearLabel": "1872 CE", "band basis": "setting split, 26 Dec 2026", "setting": "New York", "source": TAG, "page": "A Stitch in Time (TVA comic story)", "tier": "title+media", "locationConfidence": "medium", "dateConfidence": "medium", "note": "Own beat for a separate setting. Source: the Tardis Wiki: he goes back to stop the experiments that caused the disaster."})
json.dump(sp, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(p, "a").write("\n")
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in F and F[r[0]][0] and r[2] != "placed": r[2:] = ["placed", F[r[0]][0][0], F[r[0]][0][2], F[r[0]][0][3]]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(F), n, len(rows))
