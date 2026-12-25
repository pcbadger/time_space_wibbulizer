"""The Dude, 25 Dec 2026, 10:39: "see what you can find about river song". The ten River Song stories parked on 16 Dec for want of a date. Sources: Tardis Wiki (local dump) and TARDIS.wiki, read 25 Dec. Three get a date from a source or a story we already date, one follows its series, five get his default ranges (assumed), one already had a date. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; TAG = "River Song (The Dude, 25 Dec 2026, 10:39)"
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
coord = lambda p, band: round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
W = "Tardis Wiki (local dump)"; T = "TARDIS.wiki (read 25 Dec 2026)"
def rng(lo, hi, why, src): return {"year": (lo + hi) / 2, "yearLabel": "%d to %d (midpoint)" % (lo, hi), "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": "range", "v2.dateStatus": "interpolated", "v2.dateSource": "Editor range midpoint", "v2.dateRating": "low", "dateConfidence": "low", "v2.dateRatingReview": "25 Dec 2026: no source gives a date (%s). %d to %d, assumed: %s." % (src, lo, hi, why)}
def one(y, label, rate, why, status="researched: one wiki page", prec="approximate"): return {"year": y, "yearLabel": label, "v2.datePrecision": prec, "v2.dateStatus": status, "v2.dateSource": why, "v2.dateRating": rate, "dateConfidence": rate, "v2.dateRatingReview": "25 Dec 2026: %s." % why}
human = "undated human space, the owner's default range, moved two years later for each story"
E = {
 "V2-THIRDD-0212": (dict(one(B["MD-3-CM2"]["year"] if "MD-3-CM2" in B else 3250, "~3250 CE (at the same time as Carnival of Monsters, Inter Minor)", "low", W + ", Peepshow (audio story), Notes: it takes place at the same time as Carnival of Monsters, which we put at about 3250 on Inter Minor (BT-001589, itself low)")), False),
 "V2-UNIT-0044": (dict(one(2017.16, "~2017.16 (PLACED: UNIT story with Kate Stewart, between Tempest and The Enemy Beyond in series order; wiki decade 2010s; plotting proxy, not a story date)", "medium", W + ", The Power of River Song (audio story): the main setting is the 2010s; placed in series order like the other Kate Stewart stories", "ruling")), False),
 "row1042": (rng(1505, 2505, "500 years either side of the previous dated story, The End of Time", W + " and one review; the Vault scenes have no date"), True),
 "row1725": (rng(2736, 3036, human, W + ", A Brave New World (audio story): colonists from a ship named Armis 20"), True),
 "P31-1162/r195Seve": (rng(2738, 3038, human, T + ", Driftwood (audio story): a ship carrying colonists to Vrexel"), True),
 "row1726": (rng(1481, 2481, "500 years either side of the previous dated story, Logopolis", W + ", Someone I Once Knew (audio story)"), True),
 "row1727": (dict(one(3320, "~3320 CE (assumed: Eighth Doctor Time War, before The Night of the Doctor at 3363)", "low", "assumed. " + W + ", The Rulers of the Universe (audio story): set during the Last Great Time War, with the Eighth Doctor keeping out of the fighting. The year keeps the place given it on 16 Dec", "interpolated")), True),
 "row1722": (dict(one(3361, "~3361 CE (assumed: just before Bad Timing)", "low", "assumed. " + W + ", The Shape of Fear (audio story): set in the Last Great Time War, directly before Bad Timing", "interpolated")), True),
 "row1723": (dict(one(3362, "~3362 CE (assumed: just before The Night of the Doctor at 3363)", "low", "assumed. " + T + ", Bad Timing (audio story): late in the Eighth Doctor's life, just before he becomes the War Doctor, which the owner's timeline puts at 3363", "interpolated")), True),
 "V2-COMPAN-0037": ({}, False)}
c = next(b for b in B.values() if b["v2"]["btId"] == "BT-001589"); assert (c["title"], c["year"]) == ("Carnival of Monsters", 3250); assert B["V2-UNIT-0043"]["year"] < 2017.16 < B["V2-UNIT-0049"]["year"]
rows, led = [], []
for i, (v, assumed) in E.items():
    b = B[i]; assert b["v2"].get("parked"), i; old = b["yearLabel"]; v = dict(v, **{"v2.parked": None, "v2.parkedReason": None})
    if assumed: v["flags"] = [x for x in b["flags"] if x not in ("year-placeholder", "date-assumed")] + ["date-assumed"]
    if i == "row1723":
        why = T + ", Bad Timing (audio story): the setting line names Drey, a planet in the Kasterborous system and the twin of Karn"
        v.update({"location": "Drey (planet, twin of Karn)", "y": 12.98, "locationConfidence": "medium", "v2.placeRating": "medium", "v2.unknownLocationProxy": False, "v2.locationBeforeCorrection": b["location"], "v2.locationStatus": "researched: one wiki page", "v2.locationSource": why, "v2.placeRatingReview": "25 Dec 2026: %s." % why}); v["flags"] = [x for x in v["flags"] if x != "placeholder-location"]
        led.append([b["title"], i, "place", b["location"], v["location"], TAG, "applied: " + why])
    if i == "P31-1162/r195Seve":
        p = "A stricken colony spaceship bound for Vrexel"; why = T + ", Driftwood (audio story): a stricken ship whose colonists are headed for Vrexel; the ship is not named"
        v.update({"location": p, "y": coord(p, 11), "locationConfidence": "low", "v2.placeRating": "low", "v2.locationBeforeCorrection": b["location"], "v2.locationSource": why, "v2.placeRatingReview": "25 Dec 2026: %s." % why}); led.append([b["title"], i, "place", b["location"], p, TAG, "applied: " + why])
    rows += [[i, k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
    led.append([b["title"], i, "date", old, v.get("yearLabel", old), TAG, "applied: " + v.get("v2.dateRatingReview", "already dated 1860 by the wikis; taken off the parked list")])
S = json.load(open(D + "split_beats_v1.json", encoding="utf-8")); raw = open(D + "split_beats_v1.json", encoding="utf-8").read()
def split(host, n, loc, y, year, label, rate, event, page, why):
    S.append({"host": host, "n": n, "title": B[host]["title"], "location": loc, "y": y, "year": year, "yearLabel": label, "band basis": "setting split, 25 Dec 2026", "setting": "as above", "source": TAG, "page": page, "tier": "title+media", "locationConfidence": rate, "dateConfidence": rate, "note": "One beat per setting (The Dude, 24 Dec 2026). %s Cast copied from the first beat of the story, not scene-checked." % why})
    i = "SPL-%s-%d" % (host, n)
    for k, x in (("event", event), ("v2.placeRating", rate), ("v2.dateRating", rate), ("v2.placeRatingReview", "25 Dec 2026: %s: %s" % (page, why)), ("v2.dateRatingReview", "25 Dec 2026: %s: %s" % (page, why)), ("flags", ["audio"])): rows.append([i, k, json.dumps(x, ensure_ascii=False), TAG])
    led.append([B[host]["title"], i, "setting", "", "%s, %s" % (loc, label), TAG, "applied: %s, %s: %s" % (W, page, why)])
split("row1042", 2, "The Café de Paris, Paris", 5.2, 2161, "2161 CE (wiki plot 2160; the waiter's page 2161)", "low", "Meets River for a date and has the Scroll stolen", "Expiry Dating (audio story)", "The Tenth Doctor meets River at the Café de Paris, where the Fifth Doctor picks his pocket. The plot gives 2160 and the waiter's page 2161, the year already used for the Fifth Doctor's side (BT-002770).")
split("V2-UNIT-0044", 2, "Kent", 2.48, 1971.5, "1971 CE (Tardis Wiki setting)", "medium", "Osgood, Sam and Jacqui are stranded in the past, and Vikings help fight the Wampeerix", "The Power of River Song (audio story)", "The setting line gives Kent and 1971; the plot has scenes there.")
split("V2-UNIT-0044", 3, "The Exousia array, in Earth's exosphere", 7.12, 2091.5, "2091 CE (Tardis Wiki setting)", "medium", "River and Osgood sabotage the array", "The Power of River Song (audio story)", "The setting line gives 2091; the plot has River and Osgood on the array above Earth.")
open(D + "split_beats_v1.json", "w", encoding="utf-8").write(json.dumps(S, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\r\n").writerows(led)
p = D + "parked_spinoffs_v1.csv"; raw = open(p, encoding="utf-8", newline="").read(); e = "\r\n" if "\r\n" in raw else "\n"; R = list(csv.reader(open(p, encoding="utf-8"))); n = 0
for r in R:
    if r[0] in E: assert r[3] == "parked"; r[3] = "unparked"; r[6] += "; looked at again for The Dude, 25 Dec 2026 10:39"; n += 1
assert n == len(E), n
with open(p, "w", encoding="utf-8", newline="") as h: csv.writer(h, lineterminator=e).writerows(R)
# Driftwood: the audio had the cast of the short story of the same name (Melanie Bush)
p = D + "pass2_cast_v1.csv"; raw = open(p, encoding="utf-8", newline="").read(); e = "\r\n" if "\r\n" in raw else "\n"; R = list(csv.reader(open(p, encoding="utf-8")))
for r in R:
    if r[0] == "P31-1162/r195Seve": r[1:] = ["Ace; River Song", "Gregor Ganley", "fan wiki", "Driftwood (audio story) (wiki dump)", "4", "infobox main character/featuring/enemy", "story-level lead from the wiki infobox, not scene-checked"]
with open(p, "w", encoding="utf-8", newline="") as h: csv.writer(h, lineterminator=e).writerows(R)
print(len(rows), n)
