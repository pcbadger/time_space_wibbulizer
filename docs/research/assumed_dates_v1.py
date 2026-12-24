"""Wide assumed ranges for beats no source can date (The Dude, 24 Dec 2026, 09:33): "I'd change the present day earth range to plus or minus 2. Put them all as low because they are reasoned deductions, not just random".
Rules in assumed_dates_v1.csv:  alien  previous dated story in that Doctor's run, 500 years either side.   vortex  no place, the TARDIS, the vortex and pocket or parallel worlds: the same, 1,000 either side.
gal  Gallifrey time following the Doctor's run, 100 either side.   human  2200 to 2500, two years later for each story (continues the earlier colony rule).   solar  the rest of the solar system, 2050 to 2200.
earth-present  release year, 2 either side (Tenth Doctor: release year plus one).   period  stories with a clear period, set by hand from the finding on file.   same-story  the date of another beat of the same story, where the place was taken from it.
kept  a real stored year, or one placed by an earlier owner ruling, keeps its year and label and is rated low; the likely range (the width for its place; Earth: 5% of the distance from 2000, at least 2 years) is given in the note only,
      because a stored range makes the editor replan the label and would lose months and seasons.
One story shares one date within a kind of place; undated stories in a row step two years so they do not stack; dates more than 10,000 years from 2000 are never used as the previous story. Spans over 100,000 years plot at the end.
Every beat gets the flag date-assumed. Left alone: parked beats, and beats whose date is an open question in PR 162. Run once from the repo root, last."""
import csv, glob, json
D = "docs/eyespider_combined_list/beat_corrections_v1.csv"; L = "docs/research/story_evidence_ledger_v1.csv"
WEAK = {"year-placeholder", "year-inferred", "year-interpolated"}
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
rows, led = [], []
for r in csv.DictReader(open("docs/research/assumed_dates_v1.csv", encoding="utf-8")):
    i, b, lo, hi = r["beat id"], B[r["beat id"]], int(r["year from"]), int(r["year to"]); old = r["value before"]
    say = "%s to %s, assumed: %s" % (yr(lo), yr(hi), r["basis"]); why = "Assumed date (The Dude, 24 Dec 2026, 09:33), rule %s: %s" % (r["rule"], say)
    vals = [("dateConfidence", "low")]
    if r["plot"] != "keep":
        vals += [("year", float(r["plot"]) if r["plot"] else (lo + hi) / 2), ("yearLabel", "%s to %s (assumed: %s)" % (yr(lo), yr(hi), r["basis"])), ("v2.yearBeforeCorrection", b["v2"].get("yearBeforeCorrection") or old),
                 ("v2.dateStatus", "ruling"), ("v2.dateSource", "The Dude, 24 Dec 2026: assumed range, " + r["basis"])]
        if not r["plot"]: vals += [("v2.yearFrom", lo), ("v2.yearTo", hi), ("v2.datePrecision", "range")]
    vals += [("flags", [x for x in b.get("flags") or [] if x not in WEAK and x != "date-assumed"] + ["date-assumed"]), ("v2.dateRating", "low"),
             ("v2.dateRatingReview", "24 Dec 2026: no source gives a date; reasoned date under the owner ruling (%s). %s." % (r["rule"], say[0].upper() + say[1:]))]
    rows += [[i, k, json.dumps(v, ensure_ascii=False), why] for k, v in vals]
    led.append([r["title"], i, "date", old, say, "owner ruling, 24 Dec 2026 (assumed date, %s)" % r["rule"], "applied: owner ruling of 24 Dec 2026, 09:33 (rating low)"])
mine = {r[0] for r in rows}   # beats split from an assumed host would inherit its new flag: they have dates of their own, so keep their flags as they are
rows += [[i, "flags", json.dumps(b.get("flags") or [], ensure_ascii=False), "Assumed date (The Dude, 24 Dec 2026, 09:33): this beat has its own date; flags kept as they were"] for i, b in B.items() if b["v2"].get("splitFrom") in mine and i not in mine]
with open(D, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "correction rows,", len(led), "beats")
