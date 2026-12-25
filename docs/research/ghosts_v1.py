"""The Dude, 25 Dec 2026, 10:39 "Sure": two different audios called Ghosts are separated. The Tenth Doctor and River Song one is on Demonese 2 and undated; the Doctor Who: Redacted one (episode 8, Thirteenth Doctor) is at the Powell Estate in 2022. Each had taken a detail from the other's wiki page. Run once from the repo root, before the build."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; M = "docs/migration/"; TAG = "Ghosts (The Dude, 25 Dec 2026, 10:39)"; NEW = "DW-05459"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
t, r = B["BT-005356"], B["BT-005357"]; assert (t["id"], r["id"], t["storyId"], r["storyId"]) == ("row1044", "row1442", "DW-04119", "DW-04119")
W1 = "Tardis Wiki (local dump), Ghosts (10DA audio story)"; W2 = "Tardis Wiki (local dump), Ghosts (Redacted audio story)"
# human space default range, continuing assumed_dates_v1.csv (last used 2732): a crashed colony ship, no date in either wiki or in three reviews
lo, hi = 2734, 3034
rows = [(t["id"], k, v) for k, v in {"year": (lo + hi) / 2, "yearLabel": "%d to %d (midpoint)" % (lo, hi), "dateConfidence": "low", "v2.yearFrom": lo, "v2.yearTo": hi, "v2.datePrecision": "range", "v2.dateRating": "low", "v2.dateStatus": "interpolated", "v2.dateSource": "Editor range midpoint", "v2.multiDoctorStory": False,
        "v2.dateRatingReview": "25 Dec 2026: no source gives a date (both wikis, the wiki's River Song timeline and three reviews were checked). %d to %d, assumed: the crew of a crashed colony ship, so the owner's default range for undated human space. The earlier 2022 belonged to the Redacted story of the same name." % (lo, hi),
        "flags": [x for x in t["flags"] if x not in ("placeholder-location", "year-placeholder")] + ["date-assumed"], "v2.notes": W1}.items()]
rows += [(r["id"], k, v) for k, v in {"location": "Powell Estate", "y": B["BT-000814"]["y"], "locationConfidence": "medium", "v2.placeRating": "medium", "v2.locationBeforeCorrection": r["location"], "v2.locationStatus": "researched: one wiki page", "v2.locationSource": W2 + ": setting Powell Estate, 2022", "v2.notes": W2, "v2.multiDoctorStory": False,
        "v2.placeRatingReview": "25 Dec 2026: %s: the setting line names the Powell Estate. The earlier Demonese 2 belonged to the Tenth Doctor story of the same name." % W2, "flags": [x for x in r["flags"] if x not in ("placeholder-location", "year-placeholder")]}.items()]
def add(p, R, e="\n"):
    with open(p, "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator=e).writerows(R)
add(D + "beat_corrections_v1.csv", [[i, k, json.dumps(v, ensure_ascii=False), TAG] for i, k, v in rows])
add("docs/research/story_evidence_ledger_v1.csv", [["Ghosts", t["id"], "date", t["yearLabel"], "%d to %d, assumed" % (lo, hi), TAG, "applied: " + W1], ["Ghosts", r["id"], "place", r["location"], "Powell Estate", TAG, "applied: " + W2], ["Ghosts", r["id"], "story", "DW-04119", NEW, TAG, "applied: two stories with one title"]], "\r\n")
add(M + "identity_changes_v1.csv", [["25 Dec 2026", "split", "DW-04119", "DW-04119; " + NEW, "Two different audios called Ghosts: the Tenth Doctor and River Song story keeps DW-04119; Doctor Who: Redacted, episode 8 (BT-005357) takes " + NEW, "The Dude"]], "\r\n")
# monsters: the Silurian in the Redacted page's plot had been put on both stories
raw = open(D + "pass6_monsters_v1.csv", encoding="utf-8", newline="").read(); L = raw.splitlines(keepends=True); K = [x for x in L if not x.startswith("row1044,")]; assert len(K) == len(L) - 1
open(D + "pass6_monsters_v1.csv", "w", encoding="utf-8", newline="").write("".join(K))
S = list(csv.reader(open(M + "story_ids_v1.csv", encoding="utf-8-sig"))); assert NEW not in {x[0] for x in S}
for x in S:
    if x[0] == "DW-04119": x[3] = "DW|ghosts|('10th Doctor', 'Audio')|Audio"
S.append([NEW, "DW", "Ghosts", "DW|ghosts|('13th & Fugitive Doctors', 'Audio')|Audio", "active", "25 Dec 2026"])
I = list(csv.reader(open(M + "beat_ids_v1.csv", encoding="utf-8-sig")))
for x in I:
    if x[0] == "BT-005357": assert x[2] == "DW-04119"; x[2] = NEW
for p, X in (("story_ids_v1.csv", S), ("beat_ids_v1.csv", I)):
    with open(M + p, "w", newline="", encoding="utf-8-sig") as h: csv.writer(h, lineterminator="\n").writerows(X)
print(len(rows))
