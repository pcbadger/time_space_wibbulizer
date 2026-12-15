#!/usr/bin/env python3
"""Decide which AHistory dates can be applied (The Dude, 15 Dec 2026: go with AHistory's dates; Power of the Daleks stays 2120; Combat Rock is ?5800; read footnotes on conflicts).
Writes ahistory_dates_applied_v1.csv (applied by build_v2.py) and ahistory_conflicts_v1.csv (not applied, with the footnote's reasoning kind). Facts only."""
import csv, re, os, json, glob, collections
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ahistory_parse.py")).read().split("# ---- compare with beats")[0].replace('print(len(entries)', 'pass#'))
byt = collections.defaultdict(list)
for e in entries: byt[n(e["title"])].append(e)
prop = list(csv.DictReader(open(D + "ahistory_vs_beats_v1.csv", encoding="utf-8")))
def foot(title):
    k = n(title)
    for idx, (pg, l) in enumerate(lines):
        m = re.match(r"^\d{1,4}\s+Dating\s+(.+?)\s*(?:\(|-|–|—|$)", l)
        if m and n(clean_title(m.group(1))) == k:
            txt = " ".join(x[1] for x in lines[idx:idx + 5]); return pg, txt
    return None, None
def media_of(t):
    m = re.match(r"^\d{1,4}\s+Dating\s+.+?\(([^)]{1,40})\)", t)
    c = m.group(1) if m else ""
    if re.search(r"^(MA|NA|EDA|PDA|TEL|NSA|NSA)\b|Telos|Time Hunter|CC\b", c): return {"Novel", "Prose"}
    if re.search(r"^BF|Big Finish|Companion Chronicles|Excelis", c): return {"Audio"}
    if re.search(r"DWM|OWM|DWW|Comic|Yearbook|Annual|Special", c): return {"Comic", "Short story"}
    if re.match(r"^[0-9X]+\.\d+|^X\d|^\d+\.\d+", c): return {"TV"}
    return None
def cleaned(t):
    t = re.sub(r"\((?:p|pp)\.?\s*[\d,\- p]+\)", " ", t); t = re.sub(r"\{p[\d, p\-]*\}", " ", t); t = re.sub(r"#\d+(?:[-–]\d+)?", " ", t)
    t = re.sub(r"\([A-Za-z ]*\s*#?[\dA-Z.\- ]+\)", " ", t)   # series tags like (EDA #28)
    return t
def kind(t):
    k = []
    if re.search(r"(?i)arbitrar", t): k.append("arbitrary year chosen by AHistory")
    if re.search(r"(?i)no (specific |exact |firm )?date|year isn.t (given|specified)|not (established|given)|unspecified|date unknown", t): k.append("no date given in the story")
    if re.search(r"(?i)date is given|year is given|precise date|specific date is given|\bcaption\b|calendar|dated \d|newspaper", t): k.append("date stated in the story or on the cover")
    if re.search(r"(?i)years? (after|before|since|later|earlier)|\bsequel\b|immediately (before|after)|shortly after|shortly before", t): k.append("placed relative to another story")
    if re.search(r"(?i)century", t): k.append("century only")
    return "; ".join(k) or "other (read the footnote)"
SKIP = {"the power of the daleks": "The Dude: the stated 2020 is impossible (humans reaching another star system), kept at 2120"}
CORRECT = {"combat rock": (5800, "5800 (uncertain: ?5800 in AHistory, per The Dude)")}
applied = []; conflicts = []; stats = collections.Counter()
for x in prop:
    k = n(x["ahistory_title"]); es = byt[k]; years = sorted({e["year"] for e in es}); ids = sorted(set(x["beat_id"].split(";")))
    pg, ft = foot(x["ahistory_title"]); cf = cleaned(ft or ""); kd = kind(cf) if ft else "no dating footnote found"
    if k in SKIP: conflicts.append([x["beat_id"], x["ahistory_title"], x["doctor"], x["beat_year"], ", ".join(map(str, years)), kd, pg or "", "kept our date: " + SKIP[k]]); stats["override kept"] += 1; continue
    year = years[0] if len(years) == 1 else None
    label = es[0]["label"]
    if k in CORRECT: year, label = CORRECT[k]
    why = None; fy = []
    if len(years) != 1: why = "AHistory lists several dates for this title (several eras)"
    elif len(ids) != 1: why = "the story has several beats; one date cannot be set for all"
    elif ft is None: why = "no dating footnote found to check the OCR"
    else:
        fy = [int(v.replace(",", "")) for v in re.findall(r"(?<![\d,])(1\d{3}|2\d{3}|\d{1,2},\d{3})(?![\d,])", cf[:300])]
        if fy and not any(abs(abs(year) - v) <= 1 for v in fy): why = "the footnote names a different year (check)"
        elif abs(year) > 20000 and k not in CORRECT: why = "very large year: OCR may be unreliable"
        elif not fy and not x["finding"].startswith("every") and k not in CORRECT: why = "date not confirmed by the footnote and our date is not weak: the header may be one era of several (for example a prologue or epilogue); read the footnote"
    if not why and ft is not None:
        mo = media_of(ft); bm = set(re.split(r"/", x["media"]))
        if mo is not None and not (mo & bm): why = "title also names a story in another medium: AHistory's entry is %s but this beat is %s" % ("/".join(sorted(mo)), x["media"])
    if why: conflicts.append([x["beat_id"], x["ahistory_title"], x["doctor"], x["beat_year"], ", ".join(map(str, years)), kd, pg or "", why]); stats[why[:30]] += 1; continue
    lbl = re.sub(r"\s+", " ", label).strip()
    applied.append([ids[0], x["ahistory_title"], x["doctor"], x["beat_year"], year, lbl, kd, "arbitrary" if "arbitrary" in kd else "", pg, "footnote states the year" if fy else "weak beat date filled"]); stats["applied"] += 1
w = csv.writer(open(D + "ahistory_dates_applied_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["beat id", "ahistory_title", "doctor", "previous_year", "year", "ahistory_date_label", "footnote_reasoning_kind", "arbitrary", "pdf_page", "basis"]); w.writerows(applied)
w = csv.writer(open(D + "ahistory_conflicts_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["beat ids", "ahistory_title", "doctor", "our_years", "ahistory_years", "footnote_reasoning_kind", "pdf_page", "why not applied"]); w.writerows(conflicts)
print(dict(stats))
