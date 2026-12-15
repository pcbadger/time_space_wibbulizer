#!/usr/bin/env python3
"""Second AHistory pass (The Dude, 15 Dec 2026): a date of ours that is a multiple of 50 or within a year of the release/publication year is probably inferred, so AHistory's date replaces it
when the footnote's story code matches the beat's medium and the footnote does not name another year. Appends to ahistory_dates_applied_v1.csv; writes ahistory_weak_date_pass_v1.csv. Run: GL_REPO=<repo> python3 ahistory_apply2.py"""
import csv, re, os, json, glob, collections
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ahistory_apply.py")).read().split("applied = []; conflicts = []")[0]
exec(src)
REPO = os.environ.get("GL_REPO", "."); DD = REPO + "/docs/eyespider_combined_list/"
beats = {}
for f in glob.glob(REPO + "/data/*.json"):
    for b in json.load(open(f, encoding="utf-8")).get("beats", []): beats[b["id"]] = b
rel = collections.defaultdict(set)
for r in csv.DictReader(open(DD + "doctor_appearances_all_v4.csv", encoding="utf-8-sig")):
    m = re.search(r"\b(19\d\d|20\d\d)\b", r["Release date"] or "")
    if m: rel[n(re.sub(r"\s*\(.*?\)$", "", r["Title"]))].add(int(m.group(1)))
done = {r["beat id"] for r in csv.DictReader(open(DD + "ahistory_dates_applied_v1.csv", encoding="utf-8-sig"))}
EXCL0 = {"the power of the daleks", "the parting of the ways", "the chase", "the star beast", "the taking of planet 5", "the eight doctors", "the five doctors", "dominion", "empire of death", "combat rock", "the dying days", "day of the daleks"}
EXCL = {n(x) for x in EXCL0}
def weak(b, title):
    y = b.get("year")
    if not isinstance(y, (int, float)): return None
    if abs(y / 50 - round(y / 50)) < 0.0005 and abs(y) >= 100: return "multiple of 50"
    ry = rel.get(n(re.sub(r"\s*\(.*?\)$", "", title)), set())
    if any(abs(y - r) <= 1.01 for r in ry): return "within a year of the release year"
    return None
# guards: the book mentions our year, or the wiki setting gives it -> ours is supported, so do not replace it
guard = {}
for r in csv.DictReader(open(DD + "ahistory_text_check_v1.csv", encoding="utf-8-sig")):
    ys = [int(t.split(':')[0]) for t in (r["our years found in text"] or "").split(";") if t and (int(t.split(':')[1].split('/')[0]) >= 2 or int(t.split(':')[1].split('/')[1]) >= 1)]
    if ys: guard[r["beat ids"]] = "the book mentions our year %s" % ys
for r in csv.DictReader(open(DD + "ahistory_wiki_check_v1.csv", encoding="utf-8-sig")):
    wy = [int(x) for x in (r["years in the wiki setting field"] or "").split()]
    ours = [int(float(x)) for x in re.findall(r"-?\d+\.?\d*", r["our_years"])]
    if any(o in wy for o in ours): guard[r["beat ids"]] = "the wiki setting gives our year"
import pickle
if os.path.exists('/tmp/wk/wiki_out.pkl'):
    for r in pickle.load(open('/tmp/wk/wiki_out.pkl', 'rb')):
        cs = {int(x) for x in re.findall(r'(\d+)(?:st|nd|rd|th) century', r.get('setting_raw', ''))}
        ay = [a for a in r['A'] if a > 0]
        if cs and len(ay) == 1 and (ay[0] + 99) // 100 not in cs: guard[r['beat ids']] = 'the wiki setting names the %s century, not AHistory\'s' % sorted(cs)
out = []; rows = []
for r in csv.DictReader(open(DD + "ahistory_conflicts_v1.csv", encoding="utf-8-sig")):
    ids = [i for i in r["beat ids"].split(";") if i in beats]; why = ""
    k = n(r["ahistory_title"]); ays = [int(x) for x in re.findall(r"-?\d+", r["ahistory_years"])]
    if all(i in done for i in ids): continue
    if k in EXCL: why = "excluded (ruled separately)"
    elif len(set(ays)) != 1: why = "several AHistory years"
    elif abs(ays[0]) > 20000: why = "very large year"
    elif r["beat ids"] in guard: why = "kept: " + guard[r["beat ids"]]
    else:
        pg, ft = foot(r["ahistory_title"])
        if ft is None: why = "no footnote to check the story code"
        else:
            cf = cleaned(ft); fy = [int(v.replace(",", "")) for v in re.findall(r"(?<![\d,])(1\d{3}|2\d{3}|\d{1,2},\d{3})(?![\d,])", cf[:300])]
            mo = media_of(ft)
            ws = [weak(beats[i], beats[i]["title"]) for i in ids]
            bm = {beats[i]["v2"].get("media") for i in ids if beats[i]["v2"].get("media") and not str(beats[i]["v2"].get("media")).startswith("footnote")}
            if fy and not any(abs(abs(ays[0]) - v) <= 1 for v in fy): why = "footnote names a different year"
            elif mo is None and not fy: why = "footnote story code not recognised"
            elif mo is not None and bm and not (mo & bm): why = "AHistory's entry is %s, the beat is %s" % ("/".join(sorted(mo)), "/".join(sorted(map(str, bm))))
            elif not all(ws): why = "our date does not look inferred"
            else:
                for i, w_ in zip(ids, ws):
                    b = beats[i]; rows.append([i, r["ahistory_title"], r["doctor"], b["year"], ays[0], re.sub(r"\s+", " ", [e["label"] for e in byt[k]][0]).strip(), kind(cf), "arbitrary" if "arbitrary" in kind(cf) else "", pg, "our date looks inferred (%s); footnote story code matches" % w_ + ("; footnote confirms the year" if fy else "")])
    out.append([r["beat ids"], r["ahistory_title"], r["doctor"], r["our_years"], r["ahistory_years"], why or "applied"])
keptt = {o[1] for o in out if o[5].startswith("kept:")}   # a title with one beat kept keeps all its beats (the Fourth Doctor cross-list of Falls the Shadow)
rows = [x for x in rows if x[1] not in keptt]
for o in out:
    if o[5] == "applied" and o[1] in keptt: o[5] = "kept: another beat of this story is supported by the book or wiki"
w = csv.writer(open(DD + "ahistory_weak_date_pass_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["beat ids", "ahistory_title", "doctor", "our_years", "ahistory_years", "result"]); w.writerows(out)
if rows: csv.writer(open(DD + "ahistory_dates_applied_v1.csv", "a", newline="", encoding="utf-8"), lineterminator="\r\n").writerows(rows)
print(len(rows), "beats applied;", collections.Counter(o[5][:45] for o in out))
for r_ in rows: print(r_[:5], r_[9][:60])
