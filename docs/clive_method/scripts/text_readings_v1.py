#!/usr/bin/env python3
"""Clive Method: automated text readings, version 1 (15 Dec 2026). For every story in story_tiers_v2.csv that has a text held, scan the text for year
mentions and record counts only (no quoted text). This is a screening pass, not the recorded reading that makes a label: a stated year found here still has
to be confirmed in its scene (see the manual confirmation file). Environment: GL_REPO, PRIVATE_TEXT, OUT_DIR.
Output: docs/clive_method/text_readings_v1.csv"""
import csv, os, re, collections, unicodedata
REPO = os.environ.get("GL_REPO", "."); PRIVATE = os.environ.get("PRIVATE_TEXT", "/home/claude/private_text_sources/"); OUT = os.environ.get("OUT_DIR", REPO + "/docs/clive_method/")
OVR = {r['story_id']: int(r['label_year']) for r in csv.DictReader(open(OUT + 'label_overrides_v1.csv', encoding='utf-8'))} if os.path.exists(OUT + 'label_overrides_v1.csv') else {}   # hand-set labels (The Dude)
def tol(y):
    if 1960 <= y <= 2030: return 1.0
    if 1900 <= y < 1960: return 1.0 + 4.0 * (1960 - y) / 60.0
    if 2030 < y <= 2100: return 1.0 + 4.0 * (y - 2030) / 70.0
    return 0.1 * abs(y - 2000) ** 0.85
def n(s):
    s = (s or "").split("|")[-1].lower().replace("æ", "ae").replace("œ", "oe").replace("&", "and").replace("’", "").replace("'", "")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", re.sub(r"\s*\([^)]*\)\s*$", "", s)))
paths = collections.defaultdict(list)
_ix = PRIVATE + "subs_index.csv"          # private index written by subs_merge_v2.py
def _load_subs():
    if os.path.exists(_ix):
        for _r in csv.DictReader(open(_ix, encoding="utf-8")):
            for _p in re.split(r" / |\|", _r["title"]): paths[n(re.sub(r"\(.*?\)", "", _p))].append(("subs_stories", PRIVATE + "subs_stories/" + _r["file"]))
for sd in ("nov", "target", "target_novelisations", "scripts", "telos", "nsa", "benny_nas", "short_trips", "decalogs", "benny_audio_prose", "ss", "annual"):
    p = PRIVATE + sd
    if not os.path.isdir(p): continue
    for fn in sorted(os.listdir(p)):
        base = re.sub(r"\.txt$", "", fn); full = p + "/" + fn
        for part in re.split(r" - ", base): paths[n(re.sub(r"\(.*?\)", "", part))].append((sd, full))
        ms = re.search(r"episode-\d+-(.+?)-(?:shooting|blue|yellow|green|pink|white|goldenrod|salmon|cherry|buff|rev|script|draft|production|final|transmission)", base)
        if ms: paths[n(ms.group(1).replace("-", " "))].append((sd, full))
YEAR = re.compile(r"(?<![\d/.,:\-])(\d{1,2},\d{3}|\d{3,4})(?![\d/]|\.\d)(?:\s*(AD|CE|BC|BCE))?")
DATED = re.compile(r"(?:\b(?:in|year|of|until|since|by|around|circa|c\.)\s*(?:the\s+year\s*)?$|[\"“(]$)", re.I)
DATE8 = re.compile(r"(?<!\d)(\d{1,5})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?!\d)")   # an encoded date such as 60120717 (6012-07-17), as in The Doctor's Daughter
CENT = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)[\s-]+century\b", re.I)
def scan(text):
    allc = collections.Counter(); dated = collections.Counter(); sup = collections.Counter()
    for m in DATE8.finditer(text):
        v = int(m.group(1))
        if 100 <= v <= 99999: allc[v] += 1; dated[v] += 1
    for m in CENT.finditer(text):
        c = int(m.group(1)); v = (c - 1) * 100 + 50
        if 1 <= c <= 99: allc[v] += 0; dated[v] += 1   # century mentions count as dated context for the middle of that century (coarse)
    for m in YEAR.finditer(text):
        v = int(m.group(1).replace(",", "")); era = (m.group(2) or "").upper()
        if era.startswith("B"): v = -v
        pre = text[max(0, m.start() - 16):m.start()]
        allc[v] += 1
        if era or DATED.search(pre) or re.search(r"(?i)\b(?:year|a\.?d\.?)\s*$", pre): dated[v] += 1
        if re.search(r"(?i)(?:super|caption|title card|date)[^\n]{0,40}$", text[max(0, m.start() - 60):m.start()]): sup[v] += 1
    return allc, dated, sup
_load_subs()
rows = []
for r in csv.DictReader(open(OUT + "story_tiers_v2.csv", encoding="utf-8")):
    if r["text_held"] != "True": continue
    keys = {n(r["title"])} | {k for k in r["text_via_alias"].split(";") if k}
    fl = []
    for k in keys:
        for sd, full in paths.get(k, []):
            if full not in [x[1] for x in fl] and os.path.getsize(full) < 6_000_000: fl.append((sd, full))
    if not fl: continue
    allc = collections.Counter(); dated = collections.Counter(); sup = collections.Counter(); size = 0
    for sd, full in fl:
        t = open(full, encoding="utf-8", errors="replace").read(); size += len(t)
        # drop front and back matter and any line that is about publication, so a copyright or draft year is not read as a story date
        t = t[600:] if sd == "scripts" else (t if sd == "subs_stories" else t[3000:-1500])
        t = "\n".join(l for l in t.split("\n") if not re.search(r"(?i)copyright|©|isbn|first published|published by|all rights reserved|reprinted|printed in|revisions?\b|draft\b|shooting script", l))
        a, d, s_ = scan(t); allc += a; dated += d; sup += s_
    label = set()
    for v in r["ahistory_years"].split(";"):
        if v.lstrip("-").isdigit(): label.add(int(v))
    for iv in r["wiki_intervals"].split(";"):
        m = re.match(r"(-?[\d.e+]+)\.\.(-?[\d.e+]+)$", iv)
        if m and m.group(1) == m.group(2):
            try: label.add(int(float(m.group(1))))
            except ValueError: pass
    if r["story_id"] in OVR: label = {OVR[r["story_id"]]}
    ours = [int(float(v)) for v in r["ours_years"].split(";") if re.fullmatch(r"-?\d+", v)]
    def near(y, ref, k=1.0): return abs(y - ref) <= k * tol(ref)
    ex = sum(c for y, c in allc.items() for L in label if abs(y - L) <= 1)
    tl = sum(c for y, c in allc.items() for L in label if near(y, L))
    dl = sum(c for y, c in dated.items() for L in label if near(y, L))
    sl = sum(c for y, c in sup.items() for L in label if near(y, L))
    nearl = sum(c for y, c in allc.items() for L in label if near(y, L, 3))
    ours_m = sum(c for y, c in allc.items() for o in ours if near(y, o))
    topd = dated.most_common(4); topa = allc.most_common(4)
    if not label: v = "no label year"
    elif dl or sl: v = "label year stated in a dated or caption context"
    elif tl >= 2: v = "label year appears (no dated context)"
    elif tl == 1 or nearl: v = "label year appears once or near"
    elif sum(dated.values()) == 0: v = "silent (no dated year mentions)"
    elif topd and topd[0][1] >= 3: v = "other year dominant"
    else: v = "label year not found"
    rows.append({"story_id": r["story_id"], "title": r["title"], "media": r["media"], "tier": r["tier"], "files": len(fl), "chars": size, "label_years": ";".join(str(x) for x in sorted(label)[:5]),
                 "label_exact_mentions": ex, "label_tol_mentions": tl, "label_dated_mentions": dl, "label_caption_mentions": sl, "ours_mentions": ours_m,
                 "top_years": " ".join(f"{y}:{c}" for y, c in topa), "top_dated_years": " ".join(f"{y}:{c}" for y, c in topd), "auto_verdict": v})
with open(OUT + "text_readings_v1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c = collections.Counter(r["auto_verdict"] for r in rows); print(len(rows), "stories read"); [print(" ", k, v) for k, v in c.most_common()]
g = [r for r in rows if r["tier"] == "gold candidate"]; print("gold candidates", len(g), dict(collections.Counter(r["auto_verdict"] for r in g)))
