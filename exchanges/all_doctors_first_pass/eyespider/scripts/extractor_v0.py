#!/usr/bin/env python3
"""Clive Method: evidence extractor v0 and the extraction test (15 Dec 2026). UNMASKED: this tests whether an explicit date in the held text can be found and
tied to the story. It is not the masked deduction test. Weights are fixed in advance (below) and are NOT tuned on any story; results are reported on a
development half and a held-out half, split by adaptation family so a novelisation and its TV story fall on the same side. Counts and years only are written.
Environment: GL_REPO, PRIVATE_TEXT, OUT_DIR.  Output: extraction_test_v0.csv, extraction_test_v0_summary.json"""
import csv, os, re, collections, unicodedata, hashlib, json
REPO = os.environ.get("GL_REPO", "."); PRIVATE = os.environ.get("PRIVATE_TEXT", "/home/claude/private_text_sources/"); OUT = os.environ.get("OUT_DIR", REPO + "/docs/clive_method/")
def tol(y):
    if 1960 <= y <= 2030: return 1.0
    if 1900 <= y < 1960: return 1.0 + 4.0 * (1960 - y) / 60.0
    if 2030 < y <= 2100: return 1.0 + 4.0 * (y - 2030) / 70.0
    return 0.1 * abs(y - 2000) ** 0.85
def n(s):
    s = (s or "").split("|")[-1].lower().replace("æ", "ae").replace("œ", "oe").replace("&", "and").replace("’", "").replace("'", "")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", re.sub(r"\s*\([^)]*\)\s*$", "", s)))
# ---- fixed weights (set before any test; never tuned)
W = {"caption": 3.0, "era": 3.0, "encoded": 3.0, "heading": 3.0, "dated": 2.0, "plain": 1.0, "century": 1.5}
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
YEAR = re.compile(r"(?<![\d/.,:\-])(\d{1,2},\d{3}|\d{3,4})(?![\d/]|\.\d)(?:\s*(AD|CE|BC|BCE|A\.D\.))?")
DATE8 = re.compile(r"(?<!\d)(\d{1,5})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?!\d)")
HEAD = re.compile(r"(?:\b\d{1,2}(?:st|nd|rd|th)?\s+%s,?\s+(\d{3,4})\b|\b%s\s+\d{1,2}(?:st|nd|rd|th)?,?\s+(\d{3,4})\b|\b%s,?\s+(\d{3,4})\b)" % (MONTH, MONTH, MONTH))
CENT = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)[\s-]+century\b(?:\s*(BC|BCE|AD|CE))?", re.I)
DATED = re.compile(r"(?:\b(?:in|year|of|until|since|by|around|circa|c\.)\s*(?:the\s+year\s*)?$|[\"“(]$)", re.I)
def extract(text):
    c = collections.defaultdict(float)     # year or (lo,hi) -> weight
    for m in DATE8.finditer(text):
        v = int(m.group(1))
        if 100 <= v <= 99999: c[float(v)] += W["encoded"]
    for m in HEAD.finditer(text):
        v = next((int(g) for g in m.groups() if g), None)
        if v and 100 <= v <= 9999: c[float(v)] += W["heading"]
    for m in YEAR.finditer(text):
        v = int(m.group(1).replace(",", "")); era = (m.group(2) or "").upper().replace(".", "")
        if v < 1000 and not era: continue                   # a bare three-digit number is too often a count
        if era.startswith("B"): v = -v
        pre = text[max(0, m.start() - 16):m.start()]; wide = text[max(0, m.start() - 60):m.start()]
        if era: w = W["era"]
        elif re.search(r"(?i)(?:super|caption|title card)[^\n]{0,40}$", wide): w = W["caption"]
        elif DATED.search(pre) or re.search(r"(?i)\byear\s*$", pre): w = W["dated"]
        else: w = W["plain"]
        c[float(v)] += w
    for m in CENT.finditer(text):
        k = int(m.group(1)); bc = (m.group(2) or "").upper().startswith("B")
        if 1 <= k <= 99: c[(-(k * 100), -((k - 1) * 100 + 1)) if bc else ((k - 1) * 100 + 1, k * 100)] += W["century"]
    return c
def clusters(c):
    pts = sorted(((k if not isinstance(k, tuple) else (k[0] + k[1]) / 2, w, isinstance(k, tuple)) for k, w in c.items()))
    out = []
    for y, w, coarse in pts:
        if out and abs(y - out[-1]["y"]) <= tol(out[-1]["y"]) and not (coarse != out[-1]["coarse"]):
            o = out[-1]; tw = o["w"] + w; o["y"] = (o["y"] * o["w"] + y * w) / tw; o["w"] = tw
        else: out.append({"y": y, "w": w, "coarse": coarse})
    tot = sum(o["w"] for o in out) or 1.0
    for o in out: o["p"] = o["w"] / tot
    return sorted(out, key=lambda o: -o["w"])
# ---- test material
tiers = {r["story_id"]: r for r in csv.DictReader(open(OUT + "story_tiers_v2.csv", encoding="utf-8"))}
rd = {r["story_id"]: r for r in csv.DictReader(open(OUT + "text_readings_v1.csv", encoding="utf-8"))}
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
_load_subs()
KEEP = ("gold candidate", "gold (text confirmed)", "silver candidate", "agreeing, thin wiki page")
rows = []
for sid, r in tiers.items():
    if r["tier"] not in KEEP or sid not in rd: continue
    keys = {n(r["title"])} | {k for k in r["text_via_alias"].split(";") if k}
    fl = []
    for k in keys:
        for sd, full in paths.get(k, []):
            if full not in [x[1] for x in fl] and os.path.getsize(full) < 6_000_000: fl.append((sd, full))
    cc = collections.defaultdict(float)
    for sd, full in fl:
        t = open(full, encoding="utf-8", errors="replace").read()
        t = t[600:] if sd == "scripts" else (t if sd == "subs_stories" else t[3000:-1500])
        t = "\n".join(l for l in t.split("\n") if not re.search(r"(?i)copyright|©|isbn|first published|published by|all rights reserved|reprinted|printed in|revisions?\b|draft\b|shooting script", l))
        for k, w in extract(t).items(): cc[k] += w
    label = [int(v) for v in rd[sid]["label_years"].split(";") if v.lstrip("-").isdigit()]
    cl = clusters(cc)[:5]
    pred = cl[0]["y"] if cl and sum(o["w"] for o in cl) >= 2.0 else None      # abstain when the evidence is thin (total weight under 2)
    def hit(y): return any(abs(y - L) <= tol(L) for L in label)
    fam = hashlib.sha1((r["family"].split(";")[0] or n(r["title"])).encode()).hexdigest()
    rows.append({"story_id": sid, "title": r["title"], "media": r["media"], "tier": r["tier"], "split": "dev" if int(fam[:4], 16) % 2 == 0 else "holdout", "label_years": ";".join(map(str, label)),
                 "pred": "" if pred is None else round(pred), "abstained": pred is None, "top5": " ".join(f"{round(o['y'])}:{round(100 * o['p'])}%" for o in cl),
                 "hit_top1": bool(pred is not None and hit(pred)), "hit_top5": any(hit(o["y"]) for o in cl), "hand_confirmed": r["tier"] == "gold (text confirmed)"})
with open(OUT + "extraction_test_v0.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def summ(rs):
    ans = [r for r in rs if not r["abstained"]]
    return {"stories": len(rs), "abstained": len(rs) - len(ans), "top1_hits_of_answered": sum(r["hit_top1"] for r in ans), "answered": len(ans),
            "top1_rate_answered": round(sum(r["hit_top1"] for r in ans) / len(ans), 3) if ans else None, "top1_rate_all": round(sum(r["hit_top1"] for r in rs) / len(rs), 3) if rs else None,
            "top5_rate_all": round(sum(r["hit_top5"] for r in rs) / len(rs), 3) if rs else None}
out = {"all": summ(rows), "dev": summ([r for r in rows if r["split"] == "dev"]), "holdout": summ([r for r in rows if r["split"] == "holdout"]),
       "hand_confirmed_only": summ([r for r in rows if r["hand_confirmed"]]), "by_media": {m: summ([r for r in rows if r["media"] == m]) for m in sorted({r["media"] for r in rows})}, "weights": W}
json.dump(out, open(OUT + "extraction_test_v0_summary.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "weights"}, indent=1))
