#!/usr/bin/env python3
"""AHistory parse, version 2 (15 Dec 2026). Reads the private OCR of Parkin and Pearson, AN UNAUTHORISED HISTORY OF THE
DOCTOR WHO UNIVERSE (scan of the 2nd edition cover; front matter reads First Edition, November 2007). Writes facts only
(no quoted prose): titles, date labels, signed years, page locators, flags.

Changes from version 1 (ahistory_parse.py):
  * headings that wrap over up to four lines are joined before the arrow is looked for;
  * all years in a heading are kept (ranges, "1965 and 1965/1966"), signed, with BC, millions and billions handled;
  * a heading with no year (for example "(29th April - 1st May) - THE DAEMONS") inherits the last explicit heading year and is flagged;
  * every entry records the PDF page, the printed page (PDF page minus 2), and the line number on the PDF page;
  * the "None of the Above" section (printed pages 414 to 415) is read into its own list of stories the book calls undatable;
  * a per-entry stable id is written, so later joins use the id and not the title.
Run: GL_REPO=<repo> AHISTORY_OCR=<path to OCR text> python3 ahistory_parse2.py
Output: docs/eyespider_combined_list/ahistory_entries_v2.csv, ahistory_undatable_v2.csv"""
import re, csv, os, collections
REPO = os.environ.get("GL_REPO", ".")
D = REPO + "/docs/eyespider_combined_list/"
SRC = os.environ.get("AHISTORY_OCR", "/home/claude/private_text_sources/nonfiction/AHistory_Parkin_Pearson_OCR.txt")
EDITION = "Parkin and Pearson, AHistory, 2nd edition cover (Mad Norwegian Press), private OCR scan; printed page = PDF page - 2"
OFFSET = 2
raw = open(SRC, encoding="utf-8").read()
pages = re.split(r"=== PAGE (\d+) ===\n", raw)
lines = []   # (pdf_page, line_no_on_page, text)
for i in range(1, len(pages), 2):
    for k, l in enumerate(pages[i + 1].split("\n")): lines.append((int(pages[i]), k, l.rstrip()))

SECOND = re.compile(r"(?<=\s)[¢€@]?\s?(?:c\.?\s)?\d[\d,]*(?:\s*(?:BC|AD))?\s*(?:\([^)]*\))?\s*[-–—]\s*[“\"A-Z]")
ARROW = re.compile(r"(?:-\s?[>»]|—\s?[>»]|[~=]>|→|[“\"”’™]\s?>|\s>\s)")
JUNK = "•¢€@*~=-–—©«»°¥&?|{}[]_·.,;:'\"“”‘’`´ \t/\\"
START = re.compile(r"^(?:(?:[cC¢€]\.?|circa|around|about)\s*)?(?:\d[\d,]*(?:\s*(?:BC|AD))?\b|\()")
YEAR_NUM = re.compile(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d+)(?![\d,]*\s*(?:st|nd|rd|th)\b)(?!st|nd|rd|th)(?:\s*(million|billion|MYA))?", re.I)
def n(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", re.sub(r"^(the|a|an) ", "", (t or "").lower().replace("&", "and").replace("’", "").replace("'", "")))).strip()
def clean_title(t):
    t = re.sub(r"[™®©*°’”“\"'‘`]+\s*$", "", t.strip()); t = re.sub(r"^[“\"‘'`]+", "", t)
    t = re.sub(r"[™®©]", "", t); t = re.sub(r"[“”\"]+", "", t); t = re.sub(r"\s+", " ", t).strip(" .,;:-*°'’")
    return t
def split_header(h):
    """header text before the arrow -> (date part, title).
    Method 1: the last dash whose right-hand side starts with a letter or quote (a title, in any case), so "2086 (25th April) - Black Destiny"
    and "(31st December - 1st January) - THE DALEKS' MASTER PLAN" both split correctly.
    Method 2 (no dash): the trailing run of tokens with no lowercase letters."""
    h = re.sub(r"[™®©]", "", h).rstrip(" \"“”'’*°")
    h = re.sub(r"(?<=[\d)])\s*[-–—]\s*(?=[A-Z“\"‘'])", " - ", h)
    h = re.sub(r"\b(BC|AD)\s*[-–—]\s*(?=[A-Z“\"‘'])", r"\1 - ", h)       # "1927-REAL TIME" -> "1927 - REAL TIME"
    best = None
    for m in re.finditer(r"\s[-–—]\s*", h):
        rest = h[m.end():].lstrip("“”\"‘'` ")
        left = h[:m.start()]
        if rest and rest[0].isalpha() and len(rest) >= 3 and left.strip() and left.count("(") == left.count(")"): best = m
    if best is not None:
        return h[:best.start()].strip(), h[best.end():].strip()
    toks = h.split(); k = len(toks)
    while k > 0:
        t = toks[k - 1]
        if re.search(r"[a-z]", t): break
        k -= 1
    title = " ".join(toks[k:]); date = " ".join(toks[:k])
    m = re.match(r"^(BC|AD)\b\s*(.*)$", title)
    if m: date += " " + m.group(1); title = m.group(2)
    return date, title
def years_of(date):
    ys = []; bc = bool(re.search(r"\bBC\b", date))
    for m in YEAR_NUM.finditer(date):
        if re.search(r"/\s*$", date[:m.start()]): continue     # the short form after a slash was already expanded
        v = int(m.group(1).replace(",", "")); mult = (m.group(2) or "").lower()
        if mult == "million": v *= 1_000_000
        elif mult == "billion": v *= 1_000_000_000
        # "1944/5" -> 1945 ; "1965/1966" handled as two numbers
        end = m.end()
        sm = re.match(r"\s*/\s*(\d{1,4})\b", date[end:])
        ys.append(v)
        if sm:
            nxt = sm.group(1)
            if len(nxt) < len(str(v)): nxt = str(v)[:len(str(v)) - len(nxt)] + nxt
            ys.append(int(nxt))
    if any(v >= 100 for v in ys): ys = [v for v in ys if v > 31 or v >= 100]   # a stray small number is a day of the month with its ordinal suffix lost
    out = []
    for v in ys:
        if v not in out: out.append(v)
    return [(-v if bc else v) for v in out]

# two-column pages: a line can hold the end of one heading and the start of another; split at the second heading start
_exp = []
MID = re.compile(r"(?<=[a-z,.;\"”’)])\s+[¢€@?]?\s?(?:c\.?\s)?(?:\d[\d,]*(?:\s*(?:BC|AD))?\s*(?:\([^)]*\))?|\?)\s*[-–—]\s*[“\"A-Z][^>]{2,90}?(?:-\s?[>»]|—\s?[>»])")
for pg, k, l in lines:
    mm = MID.search(l)
    if mm and mm.start() > 8:
        _exp.append((pg, k, l[:mm.start()].rstrip())); l = l[mm.start():].lstrip()
    m = ARROW.search(l)
    if m:
        m2 = SECOND.search(l, m.end())
        while m2:
            _exp.append((pg, k, l[:m2.start()].rstrip())); l = l[m2.start():].lstrip(); m = ARROW.search(l)
            m2 = SECOND.search(l, m.end()) if m else None
    _exp.append((pg, k, l))
lines = _exp
entries = []; cur_year = None; unit_year = None
idx = 0
while idx < len(lines):
    pg, k, l = lines[idx]
    if pg < 18 or pg > 415:
        idx += 1; continue
    l = re.sub(r"^[\W_]{0,4}\{", "(", l); l = re.sub(r"^[\W_]{0,3}\d\.\s?(?=\d{3,}\s*[-–—(])", "", l)   # "7.2305 - TITLE": a mis-read "?" before the year
    l = re.sub(r"^[wW]\s+(?=\d)", "", l)
    mu = re.match(r"^\W*Unit Year\s*(-?\d+)", l, re.I)
    if mu: unit_year = int(mu.group(1)); idx += 1; continue
    s0 = l.strip(" \t•¢€@*~=-–—©«»°¥&|{}[]_·")
    qm = re.match(r"^[\W_]{0,4}\?\s*[-–—]?\s*(?=[“\"A-Z])", l)           # "? - TITLE": the book gives no date
    tm = re.match(r"^[\W_]{0,6}(?:[“\"][A-Z][^”\"]{2,70}[”\"]|[A-Z][A-Z0-9 ,:!?&'’/\-\.“”\"™®©*]{3,80})\s*[™®©*°’”“\"\']*\s*(?:-\s?[>»]|—\s?[>»]|[~=]>|→|\s>\s)", l)  # title only
    if START.match(l.lstrip(JUNK)): head = l.lstrip(JUNK); kind = "dated"
    elif START.match(s0): head = s0; kind = "dated"
    elif qm: head = l[qm.end():]; kind = "question"
    elif tm: head = l.lstrip(JUNK + "?"); kind = "titleonly"
    else:
        idx += 1; continue
    joined = head; used = 1
    am = ARROW.search(joined)
    while not am and used < 4 and idx + used < len(lines):
        nxt = lines[idx + used][2].strip()
        if not nxt:
            if idx + used + 1 < len(lines) and lines[idx + used + 1][2].strip().startswith(("->", "-»", "—>")): used += 1; continue
            break
        if re.search(r"[A-Za-z]-$", joined) and re.match(r"[A-Za-z]", nxt): joined = joined[:-1] + nxt   # soft hyphen at a line break
        else: joined += " " + nxt
        used += 1; am = ARROW.search(joined)
    if am:
        header = joined[:am.start()]
    else:
        # fallback: a heading with a dash and a long capital title but no readable arrow
        m = re.match(r"^((?:c\.?\s*)?\d[\d,]*[^-–—]{0,40})\s*[-–—]\s*([A-Z0-9][A-Z0-9 ,:!?&/'’\-\.“”\"™®©*]{7,80})", head)
        if not m: idx += 1; continue
        header = m.group(1) + " - " + m.group(2); used = 1
    if kind in ("question", "titleonly"): date, title = ("?" if kind == "question" else ""), header
    else: date, title = split_header(header)
    title = clean_title(title)
    if kind == "dated" and ("|" in date or len(date) > 45):          # two-column bleed: keep only the trailing date phrase
        mt = re.search(r"((?:c\.?\s*)?\d[\d,]*(?:\s*(?:BC|AD))?(?:\s*\([^)]*\))?)\s*$", date)
        if mt: date = mt.group(1)
    if len(title) < 2 or len(title) > 90 or (len(re.findall(r"[A-Za-z]", title)) < 3 and not re.fullmatch(r"\d{1,3}", title)) or (re.match(r"^[\d, \-]*$", title) and not (kind == "dated" and am and re.fullmatch(r"\d{1,3}", title))) or title.startswith("(") or re.match(r"^(DWM|DWW|p\d+)\b", title):
        idx += 1; continue
    ys = years_of(date) if kind == "dated" else []
    if kind == "dated" and not re.search(r"\d", date): kind = "question"; date = "?"
    approx = bool(re.match(r"^\W*(?:c\.?|¢|€|circa|around|about)\b", date, re.I)) or bool(re.match(r"^[@¢€]?\s*[c¢€]\s", l.strip()))
    if kind == "dated" and len(re.findall(r"\b[A-Z]{3,}\b", re.sub(r"\b(?:BC|AD)\b", "", date))) >= 2: idx += used; continue   # prose in capitals, not a heading
    if kind == "dated" and ys and all(abs(v) < 100 for v in ys) and not re.search(r"\b(BC|AD)\b", date) and not re.search(r"\b(?:19|20)\d\d\b", date): ys = []; kind = "question"; date = "?"   # a lone small number is a mis-read question mark
    inherited = False; unitlab = ""
    if kind == "question":
        ys = [None]
    elif kind == "titleonly":
        if unit_year is not None: ys = [None]; unitlab = f"Unit Year {unit_year}"
        else: ys = [None]            # a title-only heading outside the UNIT section carries no year (Gallifreyan and Time War sections use their own scale)
    elif not ys:
        if unit_year is not None: ys = [None]; unitlab = f"Unit Year {unit_year}"      # a UNIT-section heading with a day and month but no year
        elif cur_year is None: idx += used; continue
        else: ys = [cur_year]; inherited = True
    else:
        cur_year = ys[-1] if len(ys) > 1 and abs(ys[-1] - ys[0]) <= 2 else ys[0]
        unit_year = None if (ys[0] is not None and not (1965 <= ys[0] <= 1985 and kind == "titleonly")) else unit_year
    entries.append({"title": title, "label": ((re.sub(r"\s+", " ", date).strip(" -•¢*") + (" / " + unitlab if unitlab and date else "")) or unitlab), "year": ys[0], "year_end": ys[-1], "all_years": [y for y in ys if y is not None],
                    "approx": approx, "inherited": inherited, "pdf_page": pg, "line": k, "unit": unitlab, "kind": kind})
    idx += used

# dating-note flags (keyword classes only, no text kept)
def n2(t): return n(clean_title(t))
notes = {}
for i, (pg, k, l) in enumerate(lines):
    m = re.match(r"^\d{1,4}\s+Dating\s+(.+?)\s*(?:\(|-|–|—|$)", l)
    if m:
        blob = " ".join(x[2] for x in lines[i:i + 6]); key = n2(m.group(1)); kind = []
        if re.search(r"(?i)arbitrar|no date is given|never given|isn.t given|is not given|no firm date|no specific date", blob): kind.append("arbitrary or undated")
        if re.search(r"(?i)\bscript|\bpress release|\bpublicity|\bbook\b.*\bblurb|\bcover\b|\bjacket", blob): kind.append("behind the scenes source")
        if re.search(r"(?i)\bsaid\b|\bstates?\b|\bsays\b|\bmentions?\b|\bdialogue|\bcaption|\bscreen|\bcalendar|\bchronometer|\bdate(?:d)? (?:is|of)|\bread", blob): kind.append("in-story evidence")
        notes.setdefault(key, set()).update(kind)

out = []
for j, e in enumerate(entries, 1):
    ks = notes.get(n2(e["title"]), set())
    out.append([f"AH2-{j:04d}", e["title"], e["label"], "" if e["year"] is None else e["year"], "" if e["year_end"] is None else e["year_end"], ";".join(str(y) for y in e["all_years"]),
                "yes" if e["approx"] else "", "yes" if e["inherited"] else "", "; ".join(sorted(ks)), e["pdf_page"], e["pdf_page"] - OFFSET, e["line"], e["unit"], e["kind"]])
with open(D + "ahistory_entries_v2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ahistory_id", "ahistory_title", "date_label", "year", "year_end", "all_years", "approximate", "year_inherited", "evidence_flags", "pdf_page", "printed_page", "line_on_pdf_page", "unit_year", "heading_kind"])
    w.writerows(out)
print(len(entries), "entries;", len({n(e['title']) for e in entries}), "distinct titles;", sum(1 for e in entries if e["inherited"]), "with inherited year;", sum(1 for e in entries if len(e["all_years"]) > 1), "with several years")

# ---- None of the Above (printed 414 to 415 = PDF 416 to 417)
nota = [l for pg, k, l in lines if pg in (416, 417)]
text = "\n".join(nota)
cat = None; und = []
for l in nota:
    s = l.strip()
    if re.match(r"^(TV Stories|Novels|Books|Audios?\.?|Comics|Other)\b", s):
        cat = re.match(r"^(TV Stories|Novels|Books|Audios?|Comics|Other)", s).group(1).rstrip(".")
    m = re.match(r"^([A-Z“\"][^()]{2,70}?)\s*\(((?:\d+\.\d+|EDA|PDA|NA|TEL|BF|VMA|NSA|DWM|BBCT|FP)[^)]*)\)?\s*$", s)
    if cat in ("TV Stories",) and re.match(r"^([A-Z][A-Za-z0-9’'\- ,:!?.]+?)\s*\((\d+\.\d+)(?:,\s*([^)]*))?\)?", s):
        mm = re.match(r"^([A-Z][A-Za-z0-9’'\- ,:!?.]+?)\s*\((\d+\.\d+)(?:,\s*([^)]*))?\)?", s)
        und.append(["TV", clean_title(mm.group(1)), mm.group(2), (mm.group(3) or "").strip(), "whole story" if not mm.group(3) else "part: " + mm.group(3).strip()[:60]])
    elif cat in ("Books", "Novels", "Audios", "Audio", "Comics") and m:
        und.append([cat, clean_title(m.group(1)), m.group(2), "", "whole story"])
for t in re.finditer(r"[“\"]([^”\"]{3,60})[”\"]\s*\((DW[MW][^)]{0,60})\)", text):
    und.append(["Comics", clean_title(t.group(1)), t.group(2), "", "whole story"])
seen = set(); rows = []
for r in und:
    key = (r[0], n(r[1]))
    if key in seen: continue
    seen.add(key); rows.append(r)
with open(D + "ahistory_undatable_v2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["medium_group", "title", "catalogue_ref", "qualifier", "scope"]); w.writerows(rows)
print(len(rows), "undatable rows;", dict(collections.Counter(r[0] for r in rows)))
