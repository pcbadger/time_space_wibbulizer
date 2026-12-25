"""Field by field check of the 52 retired copies against the entries kept (Chas, 25 Dec 2026, 09:02). Carries over what only the retired copy had, and lists every other difference with the reason the kept value stands. Run once from the repo root, after repeated_scenes_v1.py. BEFORE is the last commit that held both copies."""
import csv, glob, json, subprocess
D = "docs/eyespider_combined_list/"; TAG = "Repeated scenes (The Dude, 25 Dec 2026, 08:56): field check"; BEFORE = "8580303"
def load(t): return {b["v2"]["btId"]: b for b in json.loads(t)["beats"]}
O, N = {}, {}
for f in subprocess.run(["git", "ls-tree", "--name-only", BEFORE, "data/"], capture_output=True, text=True, check=True).stdout.split():
    if f.endswith(".json") and "manifest" not in f: O.update(load(subprocess.run(["git", "show", BEFORE + ":" + f], capture_output=True, text=True, check=True).stdout))
for f in glob.glob("data/*.json"):
    if "manifest" not in f: N.update(load(open(f, encoding="utf-8").read()))
def flat(b): d = {k: v for k, v in b.items() if k != "v2"}; d.update({"v2." + k: v for k, v in b["v2"].items()}); return d
BOOK = {"id", "era", "mainlineOrder"} | {"v2." + k for k in ("btId", "masterRow", "masterOrder", "masterOrderBeforeMove", "masterOrderBeforeTimelineSplit", "timelineBase", "corrected", "mergedFootnoteFrom", "newBeat", "eighthTimelineRule", "sceneAnalysis")}
HIST = {"v2.yearBeforeCorrection", "v2.dateBeforeCorrection", "v2.locationBeforeCorrection"}
DATE = ("year", "yearLabel", "dateConfidence", "v2.yearFrom", "v2.yearTo", "v2.datePrecision", "v2.dateRating", "v2.dateRatingReview", "v2.dateStatus", "v2.dateSource")
# whole date taken from the retired copy: title -> (fields, reason)
TAKE = {"The Heroine, the Hero and the Megalomaniac": (DATE, "the retired copy had a researched range; the kept entry had only the default range for a human colony"),
        "Regeneration Impossible": (("yearLabel",), "the retired copy's label gives the full day")}
KEPT = {"It's a Wonderful War": "both are assumed; the kept entry has the date The Dude placed on 16 Dec", "Nine Minutes Past Four": "the kept entry follows the rule for stories set in the TARDIS; the retired copy had the 16 Dec Ninth Doctor Time War placing. The Dude, 25 Dec, 09:23: later only if the story mentions the Time War; it does not, so this stands",
        "Party Animals": "the kept entry follows the rule for stories outside time; the retired copy's date was matched and never verified", "Together in Eclectic Dreams": "same assumed range, two years apart by the build's spacing"}
rows, out = [], []
for r in csv.DictReader(open("docs/research/repeated_scenes_v1.csv", encoding="utf-8")):
    if r["view"] != "retired": continue
    g, k = flat(O[r["beat id"]]), flat(N[r["other entry"]]); t = r["title"]; take = {}
    if g["category"] == "short" and k["category"] == "novel": take["category"] = ("short", "it is a short story")
    if g.get("v2.pass2Cast") and not k.get("v2.pass2Cast"): take["v2.pass2Cast"] = (g["v2.pass2Cast"], "where the cast came from; the kept entry already has that cast")
    for f in TAKE.get(t, ((), ""))[0]:
        if g.get(f) != k.get(f): take[f] = (g.get(f), TAKE[t][1])
    fl = [("short" if x == "novel" and "category" in take else x) for x in k.get("flags") or []]
    if fl != (k.get("flags") or []): take["flags"] = (fl, "it is a short story")
    for f, (v, why) in take.items(): rows.append([k["id"], f, json.dumps(v, ensure_ascii=False), TAG]); out.append([r["beat id"], r["other entry"], t, r["doctor"], f, json.dumps(g.get(f), ensure_ascii=False), json.dumps(k.get(f), ensure_ascii=False), "carried over", why])
    for f, v in g.items():
        if v in (None, "", [], {}, False) or v == k.get(f) or f in take or f in BOOK: continue
        if f in HIST: why = "history of the retired row's own corrections; does not describe the kept entry"
        elif f in DATE or f in ("v2.dateRatingBasis", "v2.dateOffsetDerived"): why = KEPT.get(t, "the kept entry's date is as well sourced or better")
        elif f in ("y", "location", "locationConfidence") or f.startswith("v2.place") or f.startswith("v2.location"): why = "same place; the kept entry is as well sourced or better" if t not in ("Deleted Scenes",) else "same place name; the kept entry's plot height is from the wiki setting"
        elif f == "flags": why = "labels for the retired row's own date or place"
        else: why = "wording or bookkeeping only"
        out.append([r["beat id"], r["other entry"], t, r["doctor"], f, json.dumps(v, ensure_ascii=False), json.dumps(k.get(f), ensure_ascii=False), "kept entry stands", why])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(rows)
with open("docs/research/repeated_scenes_fields_v1.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h, lineterminator="\n"); w.writerow(["retired", "kept", "title", "doctor", "field", "retired value", "kept value", "result", "reason"]); w.writerows(out)
import collections; print(len(rows), collections.Counter(o[7] for o in out)); print(collections.Counter(o[4] for o in out if o[7] == "carried over"))
