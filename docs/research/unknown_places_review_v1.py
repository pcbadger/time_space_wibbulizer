"""Review of PR 179 (Chas, 25 Dec 2026, 07:47) and The Dude's ruling the same morning. Five places go back to unknown, sources are spelled out for two entries, and BT-007287 is no longer marked as a stand-in. Run once from the repo root, after slist_and_key_v1.py."""
import csv, glob, json, subprocess
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Unknown places (The Dude, 25 Dec 2026, 07:15): review"; BASE = "bdf9c1b"   # main before this pass
def load(txt): return {b["v2"]["btId"][3:]: b for b in json.loads(txt)["beats"]}
B, O = {}, {}
for f in glob.glob("data/*.json"):
    if "manifest" in f: continue
    B.update(load(open(f, encoding="utf-8").read())); O.update(load(subprocess.run(["git", "show", BASE + ":" + f], capture_output=True, text=True, check=True).stdout))
V, out = {}, {}
for t, why in {"001825": "Ameron is named only on the wiki's Skaro page, as the Daleks' origin; nothing shows it is the setting", "004570": "the synopsis is for the whole set, not this story", "004571": "the synopsis is for the whole set, not this story"}.items():
    o = O[t]; V[t] = {"location": o["location"], "y": o["y"], "locationConfidence": o["locationConfidence"], "flags": o["flags"], "v2.locationStatus": o["v2"]["locationStatus"], "v2.locationSource": o["v2"]["locationSource"], "v2.unknownLocationProxy": True, "v2.placeRating": "none", "v2.placeRatingReview": "25 Dec 2026: looked again and left unknown; %s." % why}; out[t] = why
for t in ("004601", "004602"):
    why = "the Last Great Time War is the setting, but no source names a place in it"; V[t] = {"v2.locationStatus": "inferred", "locationConfidence": "inferred", "v2.placeRating": "none", "v2.placeRatingReview": "25 Dec 2026: %s." % why}; out[t] = why
cor = "Tardis Wiki, the biography sections of Seventh Corsair and Hand of Omega, both citing this story: the theft at the City Obsidian is the story's own event. The First Doctor receives the Hand on Gallifrey afterwards"
V["000541"] = {"v2.locationSource": TAG + ": " + cor, "v2.placeRatingReview": "25 Dec 2026: %s." % cor}
yr = "Tardis Wiki, plot section of Expiry Dating: the date is set for 2160 and the Fifth Doctor arrives a year later. The Fifth Doctor's biography page says 2061 instead. The plot section is preferred because it gives the sequence; both are kept here"
V["002770"] = {"v2.dateSource": TAG + ": " + yr, "v2.dateRatingReview": "25 Dec 2026: 2161 CE, low. %s." % yr}
ah = "the year 177 of the Islamic calendar, from the story text, which falls in 793 and 794. The Dude, 25 Dec 2026: within a year is good enough that far back"
V["007126"] = {"v2.dateSource": TAG + ": " + ah, "v2.dateRatingReview": "25 Dec 2026: 793 CE, %s." % ah}
V["007287"] = {"v2.unknownLocationProxy": False}
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], k, json.dumps(x, ensure_ascii=False), TAG] for t, v in V.items() for k, x in v.items())
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([B[t]["title"], B[t]["id"], "place", B[t]["location"], V[t].get("location", B[t]["location"]), TAG, "applied: back to unknown; " + w] for t, w in out.items())
p = "docs/research/unknown_places_214_v1.csv"; R = list(csv.reader(open(p, encoding="utf-8")))
for r in R:
    t = r[0][3:]
    if t in out: r[2:] = ["still unknown", "", "", out[t], ""]
    if t == "000541": r[5] = cor
with open(p, "w", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R)
print(len(out), "back to unknown")
