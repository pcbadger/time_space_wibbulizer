#!/usr/bin/env python3
"""Compare matched private texts with beats: scene locations, dates (on-screen supers) and cast. PROPOSALS ONLY - nothing is written to data/*.json.
Writes docs/eyespider_combined_list/text_scene_findings_v1.csv and text_scene_summary_v1.csv (facts and counts, short scene-heading labels, no quoted prose).
Run: GL_REPO=<repo> python3 text_scene_check.py"""
import csv, os, re, json, glob, collections
REPO = os.environ.get("GL_REPO", "."); PRIV = "/home/claude/private_text_sources/"; D = REPO + "/docs/eyespider_combined_list/"
def n(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", (t or "").lower().replace("’", "'").replace("'", ""))).strip()
# beats by master row
beats = collections.defaultdict(list)
for f in sorted(glob.glob(REPO + "/data/*.json")):
    for b in json.load(open(f, encoding="utf-8")).get("beats", []): beats[(b.get("v2") or {}).get("masterRow")].append(b)
mrows = collections.defaultdict(list)
for r in csv.DictReader(open(D + "master_beats_v0.1.0.csv", encoding="utf-8-sig")): mrows[(r["title"], r["media"], r["doctor"])].append(r["master_row"])
mrows_by_doctor = collections.defaultdict(list)
for k_, v_ in mrows.items(): mrows_by_doctor[k_[2]] += v_
def story_beats(title, media, doctor):
    keys = [k for k in mrows if k[0] == title and k[1] == media and (k[2] == doctor or True)]
    out = []; seen = set()
    for k in keys:
        for mr in mrows[k]:
            for b in beats.get(mr, []):
                if id(b) not in seen: seen.add(id(b)); out.append(b)
    return out
def parts(s): return [x.strip() for x in re.split(r"[;,/]|\band\b", s or "") if x.strip() and not x.strip().lower().startswith(("solo", "none", "unknown"))]
ALIAS_MASTER = {"missy", "the master", "master", "harold saxon", "o"}
ALIAS_TIMELORDS = {"time lord", "time lords", "timelords", "cyberlords", "cyber lords", "cyberlord", "cybermasters", "cybermaster", "cyber masters", "cyber master"}
short_ok = set()
def variants(name):
    base = re.sub(r"\(.*?\)", "", name).strip(); toks = [t for t in re.split(r"\s+", base) if len(t) >= 2 and t.lower() not in ("de", "of", "von", "van", "the", "mr", "dr")]
    v = {n(base)}
    for t in re.split(r"\s+", base):
        if len(t) >= 2 and n(t) not in GENERIC and not t.lower() in ("de", "of", "von", "van", "the"): short_ok.add(n(t))
    if toks: v |= {n(toks[0]), n(toks[-1])}
    if toks and len(toks[0]) >= 6: v.add(n(toks[0][:4]))   # scripts shorten names (Wilfred -> Wilf)
    if base.lower().endswith("s") and len(base) > 4: v.add(n(base[:-1]))
    if n(base) in ALIAS_MASTER: v |= ALIAS_MASTER
    if n(base) in ALIAS_TIMELORDS: v |= ALIAS_TIMELORDS   # The Dude 14 Dec: in The Power of the Doctor the Time Lords are converted into Cyberlords
    return {x for x in v if len(x) > 3 or (len(x) >= 2 and x in short_ok)}
ROSTER = set()
for bl in beats.values():
    for b in bl:
        for fld in ("companions", "friends", "foes"):
            for p in parts(b.get(fld)): ROSTER.add(p)
GENERIC = {"the", "doctor", "unit", "time", "lord", "lords", "tardis", "human", "humans", "alien", "aliens", "queen", "king", "sir", "lady", "man", "woman", "guard", "soldier"}
SCENE = re.compile(r"\b(INT\.?|EXT\.?|INT/EXT\.?|EXT/INT\.?)\s+(.+?)(?:\s+[-–]\s+(?:DAY|NIGHT|DAWN|DUSK|EVENING|MORNING|AFTERNOON|CONTINUOUS|LATER|SUNSET|SUNRISE)\b.*)?\s*$")
SUPER = re.compile(r"(?i)\b(super|caption|title card|text on screen|on screen|date)\b")
YEAR = re.compile(r"\b(1[0-9]{3}|2[0-9]{3})\b")
def analyse_script(txt):
    heads = collections.Counter(); supers = collections.Counter(); speakers = collections.Counter()
    for ln in txt.split("\n"):
        s = ln.strip()
        m = SCENE.search(s) if re.match(r"^(\d+[A-Z]?\s+)?(\d\d:\d\d:\d\d\s+)?(INT|EXT)", s) else None
        if m:
            loc = re.sub(r"\s+\d+[A-Z]?$", "", m.group(2).strip()); loc = re.sub(r"\s*[-–]\s*(DAY|NIGHT).*$", "", loc); heads[loc.upper()] += 1
        if SUPER.search(s) and len(s) < 200:
            for y in YEAR.findall(s): supers[int(y)] += 1
        if re.fullmatch(r"[A-Z][A-Z .'’-]{1,30}(\s*\((CONT'D|V\.O\.|O\.S\.|O\.C\.|CONT’D)\))?", s) and not s.startswith(("INT", "EXT", "CUT", "FX", "MIX", "SUPER", "CAPTION", "END", "FADE", "TITLE", "CONTINUED", "SMASH", "BLACK", "FLASH", "DISSOLVE", "OPENING", "PRE")):
            speakers[re.sub(r"\s*\(.*?\)", "", s).strip()] += 1
    return heads, supers, speakers
rows = []; summary = []
M = list(csv.DictReader(open(D + "text_matches_v1.csv", encoding="utf-8")))
def add(*a): rows.append(list(a))
groups = collections.OrderedDict()
for m in M:
    if not m["master_title"] or m["master_title"].startswith("(non"): continue
    series = m["source_set"]; fpath = PRIV + ("scripts/" if series == "script" else series + "/") + m["text_file"]
    if os.path.exists(fpath): groups.setdefault((m["master_title"], m["media"], m["doctor"], series), []).append((m["text_file"], fpath))
def cap(h): return " ".join(w.capitalize() if not w.endswith("'S") else w[:-2].capitalize() + "'s" for w in h.split())
for (title, media, doctor, series), files in groups.items():
    sb = story_beats(title, media, doctor); tf = "; ".join(f for f, _ in files)[:150]
    if not sb: summary.append([title, doctor, media, tf, 0, "no beats found for this story"]); continue
    txt = "\n".join(open(fp, errors="ignore").read() for _, fp in files); tl = n(txt); tl_ns = tl.replace(" ", "")
    absent = collections.defaultdict(set)
    for b in sb:
        for fld in ("companions", "friends", "foes", "monsters"):
            for p_ in parts(b.get(fld)):
                vs = variants(p_)
                if vs and not any(((" " + v + " ") in (" " + tl + " ")) or (len(v) > 6 and v.replace(" ", "") in tl_ns) for v in vs if v not in GENERIC): absent[(fld, p_)].add(b.get("id"))
    nloc = ndate = 0
    for (fld, p_), ids in sorted(absent.items()):
        whole = len(ids) == len(sb)
        add(title, doctor, media, tf, "cast", ";".join(sorted(map(str, ids)))[:200], fld + ": " + p_, "name not found anywhere in the text" + (" (all %d parts of the story searched)" % len(files) if len(files) > 1 else ""),
            "candidate removal" + (" (all beats of the story)" if whole else ""), "medium" if series == "script" else "low (editions and adaptations vary)", "proposal, not applied")
    ncast = len(absent)
    if series == "script":
        heads, supers, speakers = analyse_script(txt)
        eraroster = set()
        for mr in mrows_by_doctor.get(doctor, []):
            for b in beats.get(mr, []):
                for fld in ("companions", "friends", "foes"): eraroster |= set(parts(b.get(fld)))
        have = " ".join(n(p_) for b in sb for fld in ("companions", "friends", "foes") for p_ in parts(b.get(fld)))
        for sp, c in speakers.most_common(40):
            if c < 4 or len(n(sp)) < 4 or n(sp) in GENERIC: continue
            cand = [r_ for r_ in eraroster if n(sp) in variants(r_) | {n(re.sub(r"\(.*?\)", "", r_))}]
            if cand and (" " + n(sp)) not in (" " + have) and not any(w.startswith(n(sp)) for w in have.split()):
                add(title, doctor, media, tf, "cast", "", "speaks %d times: %s (this Doctor's cast name: %s)" % (c, cap(sp), cand[0]), "speaks in the script but is in no beat of the story", "candidate addition", "medium", "proposal, not applied"); ncast += 1
        stop = {"the", "of", "and", "a", "in", "on", "at", "to", "tardis", "day", "night", "unnamed", "location", "inferred", "this", "doctors", "typical", "placement"}
        def toks(s_): return {t for t in n(s_).split() if len(t) > 2 and t not in stop}
        bl = [(b, toks(b.get("location", ""))) for b in sb]
        topheads = [h for h, c in heads.most_common(10) if "TARDIS" not in h and c >= 3][:6]
        unmatched = [h for h in topheads if toks(h) and not any(toks(h) & bt for _, bt in bl)]
        if unmatched:
            nloc += 1; add(title, doctor, media, tf, "location", ";".join(str(b.get("id")) for b in sb)[:200], "beat locations: " + " | ".join(str(b.get("location"))[:45] for b in sb[:3]),
                "scene headings used 3+ times and absent from every beat: " + "; ".join(cap(h) for h in unmatched[:5]), "candidate extra or corrected location (check scene)", "low", "proposal, not applied")
        for b in sb:
            if "Unnamed location" in str(b.get("location", "")) or str(b.get("locationConfidence", "")) == "placeholder":
                nloc += 1; add(title, doctor, media, tf, "location", str(b.get("id")), "placeholder: " + str(b.get("location"))[:60], "most frequent scene headings: " + "; ".join(cap(h) for h in topheads[:3]), "candidate location for placeholder beat", "medium" if len(sb) == 1 else "low", "proposal, not applied")
        if supers:
            ys = sorted(supers); yb = [b for b in sb if isinstance(b.get("year"), (int, float))]
            for b in yb:
                if str(b.get("dateConfidence", "")) in ("inferred", "interpolated", "placeholder"):
                    add(title, doctor, media, tf, "date", str(b.get("id")), "inferred year %s" % b.get("year"), "years on screen in the script: " + ", ".join(map(str, ys[:6])), "candidate date for inferred beat", "medium" if len(yb) == 1 else "low", "proposal, not applied"); ndate += 1
            miss = [y for y in ys if not any(abs(b["year"] - y) <= 1 for b in yb)]
            if miss:
                add(title, doctor, media, tf, "date", ";".join(str(b.get("id")) for b in yb)[:200], "beat years: " + ", ".join(sorted({str(round(b["year"])) for b in yb})[:6]), "years on screen with no beat within a year: " + ", ".join(map(str, miss[:6])), "a screen year has no matching beat (check scene or flashback)", "low", "proposal, not applied"); ndate += 1
    summary.append([title, doctor, media, tf, len(sb), "cast flags %d, location flags %d, date flags %d" % (ncast, nloc, ndate)])
w = csv.writer(open(D + "text_scene_findings_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["story", "doctor", "media", "text_file", "field", "beat_ids", "beat_value", "text_evidence", "proposal", "confidence", "status"]); w.writerows(rows)
w = csv.writer(open(D + "text_scene_summary_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["story", "doctor", "media", "text_file", "beats_compared", "result"]); w.writerows(summary)
c = collections.Counter((r[4], r[8]) for r in rows); print(len(summary), "texts compared;", len(rows), "proposals"); [print(k, v) for k, v in c.most_common()]
