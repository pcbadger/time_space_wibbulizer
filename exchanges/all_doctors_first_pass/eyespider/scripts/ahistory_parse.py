#!/usr/bin/env python3
"""Parse the OCR of AHistory (private) into dated entries, then compare with beats. Writes facts only (no quoted text):
docs/eyespider_combined_list/ahistory_entries_v1.csv  (story, date label, year, flags, printed page)
docs/eyespider_combined_list/ahistory_vs_beats_v1.csv (proposals; nothing applied)
Run: GL_REPO=<repo> python3 ahistory_parse.py"""
import re, csv, os, json, glob, collections
REPO = os.environ.get("GL_REPO", "."); D = REPO + "/docs/eyespider_combined_list/"
SRC = "/home/claude/private_text_sources/nonfiction/AHistory_Parkin_Pearson_OCR.txt"
def n(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", re.sub(r"^(the|a|an) ", "", (t or "").lower().replace("&", "and").replace("’", "").replace("'", "")))).strip()
raw = open(SRC, encoding="utf-8").read()
# keep page numbers: split on page markers
pages = re.split(r"=== PAGE (\d+) ===\n", raw)
lines = []   # (pdf_page, text)
for i in range(1, len(pages), 2):
    for l in pages[i + 1].split("\n"): lines.append((int(pages[i]), l.rstrip()))
# locate regions: chronology body starts at the first BC year header; footnotes follow each period, so keep all
ARROW = re.compile(r"\s*(->|-»|→|—>|~>|=>|[“\"”]>|-\s>|—\s?>|>\s)")
START = re.compile(r"^[•¢*~=\-\s©«»°¥]*((?:c\.|circa|around|about|~)?\s*\d+(?:,\d{3})*(?:\s*(?:BC|AD))?(?:\s*(?:\([^)]{0,40}\)?))?)\s*[-–—~=]\s*(\S.*)$")
def clean_title(t):
    t = re.sub(r"[™®©*°’”“\"'‘`]+\s*$", "", t.strip()); t = re.sub(r"^[“\"‘'`]+", "", t)
    t = re.sub(r"[™®©]", "", t); t = re.sub(r"[“”\"]+", "", t); t = re.sub(r"\s+", " ", t).strip(" .,;:-*°'’")
    return t
def parse_date(lbl):
    s = lbl.strip(); neg = bool(re.search(r"\bBC\b", s)); approx = bool(re.match(r"(?i)(c\.|circa|around|about|~)", s))
    m = re.search(r"(\d{1,3}(?:,\d{3})+|\d+)", s)
    if not m: return None, approx
    y = int(m.group(1).replace(",", "")); return (-y if neg else y), approx
entries = []
for idx, (pg, l) in enumerate(lines):
    if pg < 18: continue
    m = START.match(l)
    if not m: continue
    dlabel, rest = m.group(1), m.group(2)
    nxt = lines[idx + 1][1] if idx + 1 < len(lines) else ""
    text = rest + " " + nxt
    am = ARROW.search(text)
    if am: title = text[:am.start()]
    else:
        cm = re.match(r"([A-Z0-9][A-Z0-9 ,:!?&/'’\-\.“”\"™®©*]{5,80})", rest)
        if not cm or len(re.findall(r"[A-Z]", cm.group(1))) < 6: continue
        title = cm.group(1)
    title = clean_title(title)
    if len(title) < 3 or len(title) > 90 or not re.search(r"[A-Za-z]{3}", title): continue
    if re.match(r"^\d[\d, \-]*$", title): continue
    y, approx = parse_date(dlabel)
    if y is None: continue
    entries.append({"page": pg, "label": re.sub(r"\s+", " ", dlabel).strip(" •¢*-"), "year": y, "approx": approx, "title": title, "line": idx})
# dating notes: "NNN Dating <Title> (...)" -> classify the evidence type by keywords (no text kept)
notes = {}
for idx, (pg, l) in enumerate(lines):
    m = re.match(r"^\d{1,4}\s+Dating\s+(.+?)\s*(?:\(|-|–|—|$)", l)
    if m:
        blob = " ".join(x[1] for x in lines[idx:idx + 6]); key = n(clean_title(m.group(1)))
        kind = []
        if re.search(r"(?i)arbitrar|no date is given|never given|isn.t given|is not given|no firm date|no specific date", blob): kind.append("arbitrary or undated")
        if re.search(r"(?i)\bscript|\bpress release|\bpublicity|\bbook\b.*\bblurb|\bcover\b|\bjacket", blob): kind.append("behind the scenes source")
        if re.search(r"(?i)\bsaid\b|\bstates?\b|\bsays\b|\bmentions?\b|\bdialogue|\bcaption|\bscreen|\bcalendar|\bchronometer|\bdate(?:d)? (?:is|of)|\bread", blob): kind.append("in-story evidence")
        notes.setdefault(key, set()).update(kind)
for e in entries:
    ks = notes.get(n(e["title"]), set()); e["flags"] = "; ".join(sorted(ks))
    e["arbitrary"] = "arbitrary or undated" in ks
w = csv.writer(open(D + "ahistory_entries_v1.csv", "w", newline="", encoding="utf-8")); w.writerow(["ahistory_title", "date_label", "year", "approximate", "evidence_flags", "pdf_page"])
for e in entries: w.writerow([e["title"], e["label"], e["year"], "yes" if e["approx"] else "", e["flags"], e["page"]])
print(len(entries), "entries;", len({n(e['title']) for e in entries}), "distinct titles;", sum(1 for e in entries if e['arbitrary']), "flagged arbitrary/undated")
# ---- compare with beats
beats = collections.defaultdict(list)
for f in sorted(glob.glob(REPO + "/data/*.json")):
    for b in json.load(open(f, encoding="utf-8")).get("beats", []): beats[(b.get("v2") or {}).get("masterRow")].append(b)
mrows = collections.defaultdict(list)
for r in csv.DictReader(open(D + "master_beats_v0.1.0.csv", encoding="utf-8-sig")): mrows[(n(re.sub(r"\s*\(.*?\)$", "", r["title"])), r["media"], r["doctor"])].append(r["master_row"])
bytitle = collections.defaultdict(list)
for k, v in mrows.items(): bytitle[k[0]].append((k, v))
out = []; stats = collections.Counter()
byt = collections.defaultdict(list)
for e in entries: byt[n(e["title"])].append(e)
for k, es in byt.items():
    hit = bytitle.get(k)
    if not hit: stats["no master title match"] += 1; continue
    years = sorted({e["year"] for e in es})
    for doctor in sorted({key[2] for key, _ in hit}):
        rows = [(key, row) for key, mr in hit if key[2] == doctor for row in mr]
        sb = [b for key, row in rows for b in beats.get(row, []) if isinstance(b.get("year"), (int, float))]
        if not sb: continue
        def close(by, ay): return abs(__import__("math").floor(by) - ay) <= (1 if abs(ay) < 3000 else max(1, abs(ay) * 0.001))
        if any(close(b["year"], ay) for b in sb for ay in years): stats["agree (any beat, any AHistory date for the title)"] += 1; continue
        near = min(((abs(b["year"] - ay), b, ay) for b in sb for ay in years), key=lambda x: x[0])[1]
        weakall = all(str(b.get("dateConfidence", "")) in ("inferred", "interpolated", "placeholder") or "inferred" in str(b.get("yearLabel", "")) for b in sb)
        arb = all(e["arbitrary"] for e in es); e0 = es[0]
        kind = "every beat's date is weak (inferred) and AHistory gives one" if weakall else "no beat is within a year of any AHistory date for this title"
        out.append([";".join(str(b.get("id")) for b in sb)[:120], near.get("title"), doctor, "/".join(sorted({key[1] for key, _ in rows}))[:40], ", ".join(sorted({str(round(b["year"], 1)) for b in sb})[:5]), near.get("yearLabel"), near.get("dateConfidence"), e0["title"], "; ".join(sorted({e["label"] for e in es}))[:80], ", ".join(map(str, years[:6])), "yes" if arb else "", e0["flags"], kind, "medium" if (weakall and not arb) else "low", "proposal, not applied"])
        stats["weak fill" if weakall else "differs"] += 1
w = csv.writer(open(D + "ahistory_vs_beats_v1.csv", "w", newline="", encoding="utf-8"))
w.writerow(["beat_id", "beat_title", "doctor", "media", "beat_year", "beat_year_label", "beat_date_confidence", "ahistory_title", "ahistory_date", "ahistory_year", "ahistory_arbitrary", "evidence_flags", "finding", "confidence", "status"]); w.writerows(out)
print(dict(stats), len(out), "proposals")
