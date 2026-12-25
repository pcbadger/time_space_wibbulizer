"""The two Tim Quinn and Dicky Howett strips in the Doctor Who Yearbook 1994 (The Dude, 25 Dec 2026, 14:38 to 14:52). He sent the Tardis Wiki page for Doctor Who's Infamous Moments in History and screens of both strips from the Internet Archive copy (pages 43 and 61).
1. Page 61 is one panel, captioned Grim Realisation of a Time Lord: a Dalek and all seven Doctors on a blank ground. It has no setting. Our seven Untitled entries (0001, 0004, 0005, 0006, 0007, 0010, 0013) are this one strip, so they become one story under that caption.
2. Page 43, Infamous Moments, had no entry. Each Doctor has a scene of his own in Earth's history, the Second Doctor two. Eight entries are added. The events are in the strip; the years are from general history.
Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "Yearbook 1994 (The Dude, 25 Dec 2026, 14:52)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
c = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
GRIM = ["BT-000363", "BT-001365", "BT-001458", "BT-002172", "BT-002921", "BT-003197", "BT-003591"]; NAME = "Grim Realisation of a Time Lord"
LOC = "No setting (a one-panel gag)"; why = "the strip itself, Doctor Who Yearbook 1994, page 61 (screen from The Dude): one panel with a blank ground"
rows, led, ids = [], [], []
for t in GRIM:
    b = B[t]
    v = {"title": NAME, "v2.titleBeforeCorrection": b["title"], "location": LOC, "y": -3.97, "v2.placeRating": "low", "v2.placeRatingReview": (b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: no setting; %s." % why, "v2.locationSource": why, "v2.locationStatus": "ruling", "v2.locationBeforeCorrection": b["location"], "v2.unknownLocationProxy": False, "flags": b["flags"] + ["no-setting"]}
    rows += [[b["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
    led += [[NAME, b["id"], "title", b["title"], NAME, TAG, "applied: the caption of the strip; the Tardis Wiki calls it untitled"], [NAME, b["id"], "place", b["location"], LOC, TAG, "applied: " + why]]
KEEP = B[GRIM[0]]["storyId"]
for t in GRIM[1:]: ids.append(["25 Dec 2026", "merge", B[t]["storyId"], KEEP, "%s (%s) is the same one-panel strip as %s: Grim Realisation of a Time Lord, Doctor Who Yearbook 1994, page 61" % (B[t]["title"], t, GRIM[0]), "The Dude"])
p = "docs/migration/beat_ids_v1.csv"; raw = open(p, encoding="utf-8-sig", newline="").read(); R = list(csv.reader(raw.splitlines())); h = R[0]
for r in R[1:]:
    if r[h.index("beat id")] in GRIM: r[h.index("story id")] = KEEP
with open(p, "w", newline="", encoding="utf-8-sig") as f: csv.writer(f, lineterminator="\r\n" if "\r\n" in raw else "\n").writerows(R)
SRC = "the strip itself, Doctor Who Yearbook 1994, page 43 (screen from The Dude), and the Tardis Wiki page Doctor Who's Infamous Moments in History (comic story)"
T = "Doctor Who's Infamous Moments in History"
# host, n, Doctor, place, band, place rating, place assumed, date, friends, what happens, why the place, why the date
A = [
 ("BT-000363", 1, "1st Doctor", "The court of Elizabeth I, England", 3, "medium", 0, (1586, 1603), "", "Watches Raleigh come back from the New World", "Elizabeth I on her throne, with the Doctor beside her courtiers", "between the return of the first colonists with tobacco and potatoes in 1586 and her death in 1603"),
 ("BT-001365", 1, "2nd Doctor", "A battlefield, France", 5, "low", 1, 1337, "", "At the start of the Hundred Years' War", "the Doctor watches soldiers fight; the strip names the war, not the place, and France is assumed", "the war began in 1337"),
 ("BT-001365", 2, "2nd Doctor", "A battlefield, France", 5, "low", 1, 1453, "", "At the end of the Hundred Years' War", "the Doctor watches the fighting stop; the strip names the war, not the place, and France is assumed", "the war ended in 1453"),
 ("BT-001458", 1, "3rd Doctor", "Stonehenge, England", 3, "medium", 0, (-2600, -2400), "", "At the building of Stonehenge", "the Doctor talks to a builder beside the half-built stones", "the great stones went up about 2500 BC"),
 ("BT-002172", 1, "4th Doctor", "John Logie Baird's workshop, England", 3, "medium", 0, (1923, 1926), "", "At the birth of television", "the Doctor stands beside Baird's machine", "from Baird's first apparatus in Hastings in 1923 to his public showing in London in 1926"),
 ("BT-002921", 1, "5th Doctor", "The first steam train, Wales", 4, "low", 1, 1804, "Adric", "Watches the first steam train with Adric", "the strip names the train, not the place; the first ran at Penydarren, so Wales is assumed", "Trevithick's engine first ran in 1804"),
 ("BT-003197", 1, "6th Doctor", "Egypt, beside Cleopatra's obelisk", 6, "medium", 0, (-51, -30), "", "Tells Cleopatra her obelisk would suit London", "the Doctor is with Cleopatra beside the obelisk", "Cleopatra's reign, 51 to 30 BC"),
 ("BT-003591", 1, "7th Doctor", "An execution, London", 1, "low", 1, 1606, "Ace", "At an execution with Ace", "the strip shows a beheading and jokes about a penny for the guy; that it is Guy Fawkes, and so London, is assumed", "Guy Fawkes was executed in January 1606"),
]
J = json.load(open(D + "added_beats_v1.json", encoding="utf-8")); raw = open(D + "added_beats_v1.json", encoding="utf-8").read()
for t, n, doc, place, band, pr, pa, d, fr, ev, wp, wd in A:
    b = B[t]; i = "YB94-%s-%d" % (doc.split()[0].rstrip("stndrh"), n); rng = isinstance(d, tuple)
    v2 = {"masterRow": b["v2"]["masterRow"], "masterGroup": b["v2"]["masterGroup"], "masterOrder": b["v2"]["masterOrder"], "media": "Comic", "beatSource": "added from the strip The Dude sent, 25 Dec 2026, 14:52", "sourceIds": [i], "multiDoctorStory": True, "locationStatus": "sourced", "locationSource": SRC, "placeRating": pr, "placeRatingReview": "25 Dec 2026: %s: %s." % (SRC, wp), "datePrecision": "range" if rng else "year", "dateStatus": "interpolated", "dateSource": "assumed from general history: " + wd, "dateRating": "low", "dateRatingReview": "25 Dec 2026: assumed. The strip shows the event and gives no year; %s." % wd, "masterOrderReview": "25 Dec 2026: assumed; placed beside the other strip from the same yearbook."}
    if rng: v2.update({"yearFrom": d[0], "yearTo": d[1]})
    if fr: v2.update({"castRating": "medium", "castSource": SRC})
    J.append({"id": i, "doctor": doc, "era": "Comic", "title": T, "location": place, "year": float(sum(d) / 2) if rng else d + 0.5, "yearLabel": "%d to %d (midpoint)" % d if rng else "%d CE (assumed: the strip names the event, not the year)" % d, "y": c(place, band), "transit": "vortex", "companions": "", "friends": fr, "event": ev, "note": "%s. A comedy strip; the Tardis Wiki does not treat it as a valid source for its own articles." % ev, "category": "comic", "flags": ["comic", "date-assumed"] + (["place-assumed"] if pa else []), "locationConfidence": pr, "dateConfidence": "low", "hostBeat": b["id"], "after": True, "v2": v2})
    led.append([T, i, "story", "", "%s, %s" % (place, J[-1]["yearLabel"]), TAG, "added: %s; %s; %s" % (SRC, wp, wd)])
ind = len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip())
open(D + "added_beats_v1.json", "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=ind) + ("\n" if raw.endswith("\n") else ""))
for p, x, nl in ((D + "beat_corrections_v1.csv", rows, "\n"), ("docs/migration/identity_changes_v1.csv", ids, "\r\n"), ("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")):
    with open(p, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator=nl).writerows(x)
p = "docs/research/stand_in_places_v1.csv"; Q = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in Q:
    if r[0] in GRIM: r[2:] = ["no setting", LOC, "low", why]; n += 1
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(Q)
print(len(rows), len(J), n)
