#!/usr/bin/env python3
"""Clive Method: provisional ground-truth tiers, version 2 (15 Dec 2026). Replaces classify_tiers.py (v1) and fixes the faults found in
review round 167 (Chas's cover, 15 Dec 2026, 13:09 and 13:15). Facts only are written: no wiki text, no story text.

What changed from v1
  1. Stories are keyed by the master list (beat -> v2.masterRow -> master_beats row), not by beat title text, so composite titles no longer break matching.
     The story id is MEDIUM|normalised title. Adaptation families come from the master list's adaptation_of column plus wiki novelisation links.
  2. AHistory entries come from ahistory_entries_v2.csv (signed years, all years of a heading, page locators). The match is medium-aware: AHistory prints
     TV, novel and audio headings in capitals and comic and short-story headings in quotes (mixed case), and a title that exists in several media is quarantined.
  3. Wiki dates are parsed as signed intervals: BC and BCE, AD and CE, centuries (early, mid, late), decades, millions and billions of years, ranges.
     A wiki page is chosen by medium; two pages for the same title and medium are quarantined (v1 let the last page win).
  4. Tolerance is the piecewise rule in the method doc, section 7.
  5. A story with several periods is not given a label (needs scene work). The target is not the earliest beat.
  6. A "label" needs AHistory and the wiki to agree with each other (mutual agreement), not each separately with our date. Our date is then only a comparison.
  7. Our date's provenance (independent, dependent on AHistory or the wiki, unknown, weak) is recorded from v2.dateStatus and v2.dateSource.
  8. Text held is not text confirmed: text_held comes from a title or alias match; text_checked is only true where a recorded reading of the text set the date.
  9. Paths come from the environment and the run records its inputs.
Environment: GL_REPO (repo checkout), WIKI_INDEX (a pickle of {page title: wikitext}; trusted local files only), PRIVATE_TEXT (private text store),
OUT_DIR (default docs/clive_method in the repo)."""
import csv, json, glob, pickle, re, os, collections, hashlib, datetime
REPO = os.environ.get("GL_REPO", ".")
D = REPO + "/docs/eyespider_combined_list/"
WIKI_INDEX = os.environ.get("WIKI_INDEX", "/tmp/wikiidx.pkl")
PRIVATE = os.environ.get("PRIVATE_TEXT", "/home/claude/private_text_sources/")
OUT = os.environ.get("OUT_DIR", REPO + "/docs/clive_method/")

# ---------- tolerance (method doc section 7)
def tol(y):
    if 1960 <= y <= 2030: return 1.0
    if 1900 <= y < 1960: return 1.0 + 4.0 * (1960 - y) / 60.0
    if 2030 < y <= 2100: return 1.0 + 4.0 * (y - 2030) / 70.0
    return 0.1 * abs(y - 2000) ** 0.85
import unicodedata
def n(s):
    s = (s or "").split("|")[-1]                                   # composite master titles such as "X (TV story)|X"
    s = s.lower().replace("æ", "ae").replace("œ", "oe").replace("&", "and").replace("’", "").replace("'", "")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", re.sub(r"\s*\([^)]*\)\s*$", "", s)))

# ---------- wiki date parsing: signed intervals (lo, hi)
CENT = re.compile(r"\b(early|mid|late|first half of the|second half of the)?[\s-]*(\d{1,2})(?:st|nd|rd|th)[\s-]*(century|millennium)(?:\s*(BCE?|BC|AD|CE))?", re.I)
def clean_wiki(s):
    s = re.sub(r"<ref[^>]*?>.*?</ref>|<[^>]+>|\{\{[^}]*\}\}", " ", s)
    return re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
def wiki_intervals(text):
    s = clean_wiki(text); out = []; used = []
    for m in CENT.finditer(s):
        qual, num, unit, era = (m.group(1) or "").lower(), int(m.group(2)), m.group(3).lower(), (m.group(4) or "").upper()
        size = 1000 if unit == "millennium" else 100
        bc = era in ("BC", "BCE")
        lo, hi = ((num - 1) * size + 1, num * size) if not bc else (-num * size, -((num - 1) * size) - 1)
        third = size // 3
        if qual == "early": hi = lo + third if not bc else hi; lo = lo if not bc else hi - third
        elif qual == "late": lo = hi - third if not bc else lo; hi = hi if not bc else lo + third
        elif qual == "mid": lo, hi = lo + third, hi - third
        elif qual.startswith("first half"): hi = lo + size // 2
        elif qual.startswith("second half"): lo = hi - size // 2
        out.append((lo, hi, "century")); used.append(m.span())
    def free(i): return not any(a <= i < b for a, b in used)
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(million|billion)\s*years?\s*(ago|in the future|into the future|from now|later|before the present)?", s, re.I):
        v = float(m.group(1)) * (1e6 if m.group(2).lower() == "million" else 1e9); d = (m.group(3) or "").lower()
        if d == "ago" or d.startswith("before"): out.append((-v + 2000, -v + 2000, "deep")); used.append(m.span())
        elif d: out.append((v + 2000, v + 2000, "deep")); used.append(m.span())
    for m in re.finditer(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{1,7})\s*(BCE?|BC|AD|CE)\b", s):
        if not free(m.start()): continue
        v = int(m.group(1).replace(",", "")); out.append(((-v if m.group(2).upper().startswith("B") else v),) * 2 + ("era",)); used.append(m.span())
    for m in re.finditer(r"(?<![\d,.])(\d{3,4})s\b", s):
        if free(m.start()): v = int(m.group(1)); out.append((v, v + 9, "decade")); used.append(m.span())
    for m in re.finditer(r"(?<![\d,.])(?<![A-Za-z]-)(?<![A-Za-z])(\d{1,3}(?:,\d{3})+|\d{3,4})(?![\d,]*\s*(?:st|nd|rd|th)\b)(?!\d)", s):
        if not free(m.start()): continue
        v = int(m.group(1).replace(",", "")); pre = s[max(0, m.start() - 14):m.start()].lower()
        if re.search(r"(post|after|since|from)[\s-]*$", pre): out.append((v, v + 200, "bound"))          # "post-1968": a lower bound, not a date
        elif re.search(r"(pre|before|until)[\s-]*$", pre): out.append((v - 200, v, "bound"))
        elif re.search(r"(circa|c\.|approx\w*|around|about|roughly)\s*$", pre): out.append((v - 2 * tol(v), v + 2 * tol(v), "approx"))
        else: out.append((v, v, "year"))
    return out
STRONG = {"year", "era", "deep"}
def near_interval(y, lo, hi):
    if lo <= y <= hi: return True
    edge = lo if y < lo else hi
    return abs(y - edge) <= tol(edge)

# ---------- our beats grouped by master story
mb = {r["master_row"]: r for r in csv.DictReader(open(D + "master_beats_v0.1.0.csv", encoding="utf-8-sig"))}
ms_rows = list(csv.DictReader(open(D + "master_story_list_v0.1.0.csv", encoding="utf-8-sig")))
fam = {}   # (normalised title, media) -> family key (the adapted story's normalised title)
for r in ms_rows:
    ao = (r.get("adaptation_of") or "").split("|")
    if len(ao) >= 2 and ao[1].strip(): fam[(n(r["title"]), r["media"])] = n(ao[1])
def provenance(b):
    v = b.get("v2") or {}; st = str(v.get("dateStatus") or ""); src = str(v.get("dateSource") or "")
    if st in ("inferred", "interpolated", "placeholder") or "unverified plotting proxy" in st or "inferred" in str(b.get("yearLabel", "")): return "weak"
    if "AHistory" in src or st == "sourced" and "AHistory" in str(b.get("yearLabel", "")): return "dependent: AHistory"
    if "wiki" in st or "wiki" in src.lower(): return "dependent: wiki"
    if "story text" in st or "novel text" in st: return "independent: story text"
    return "unknown"
stories = collections.defaultdict(lambda: {"years": [], "prov": [], "rows": set(), "doctors": set(), "titles": set(), "bids": [], "text_checked": False})
for f in sorted(glob.glob(REPO + "/data/*.json")):
    if "manifest" in f: continue
    dd = json.load(open(f, encoding="utf-8")); L = dd["beats"] if isinstance(dd, dict) else dd
    for b in L:
        if not isinstance(b, dict) or "title" not in b: continue
        v = b.get("v2") or {}; mr = v.get("masterRow"); mrow = mb.get(mr)
        if not mrow: continue
        media = mrow["media"]
        if media.startswith("footnote"): continue
        try: y = float(b["year"])
        except Exception: continue
        key = (media, n(mrow["title"]))
        s = stories[key]; s["years"].append(y); s["prov"].append(provenance(b)); s["rows"].add(mr); s["doctors"].add(mrow["doctor"]); s["titles"].add(mrow["title"]); s["bids"].append(b.get("id"))
        if str(v.get("dateStatus") or "").startswith(("pass 2: story text", "sourced: novel text")): s["text_checked"] = True

# ---------- AHistory (v2 parse)
ah_rows = list(csv.DictReader(open(D + "ahistory_entries_v2.csv", encoding="utf-8")))
ah = collections.defaultdict(list)
for e in ah_rows: ah[n(e["ahistory_title"])].append(e)
def ah_caps(e): t = re.sub(r"[^A-Za-z]", "", e["ahistory_title"]); return bool(t) and t == t.upper()
CAPS_MEDIA = {"TV", "Novel", "Prose", "Audio", "Video", "Interactive", "Other", "?"}
und = list(csv.DictReader(open(D + "ahistory_undatable_v2.csv", encoding="utf-8")))
UND = {"TV": {"TV"}, "Novels": {"Novel", "Prose"}, "Audios": {"Audio"}, "Comics": {"Comic"}}
und_by = collections.defaultdict(list)
for u in und: und_by[n(u["title"])].append(u)

# ---------- wiki pages (trusted local pickle)
idx = pickle.load(open(WIKI_INDEX, "rb"))
MEDRE = {"TV": r"TV story", "Audio": r"audio story", "Comic": r"comic story", "Novel": r"novel", "Prose": r"novelisation|novel|short story", "Short story": r"short story",
         "Video": r"home video|webcast|mini-episode", "Interactive": r"game|interactive", "Other": r"[^)]*", "?": r"[^)]*"}
byn = collections.defaultdict(list)
for t in idx: byn[n(t)].append(t)
def setting(x):
    m = re.search(r"\|\s*setting\s*=([^\n]*)", x); return m.group(1) if m else ""
def plotwords(x):
    m = re.search(r"==\s*(?:Plot|Synopsis|Summary)\s*==(.*?)(?:\n==[^=]|\Z)", x, re.S | re.I)
    if not m: return 0
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", m.group(1)); t = re.sub(r"\{\{[^}]*\}\}|<[^>]+>|'+", "", t); return len(t.split())

# ---------- text store and aliases
files = collections.defaultdict(set)
for sd in ("nov", "target", "target_novelisations", "scripts", "telos", "nsa", "benny_nas", "short_trips", "decalogs", "benny_audio_prose", "ss", "annual"):
    p = PRIVATE + sd
    if not os.path.isdir(p): continue
    for fn in os.listdir(p):
        base = re.sub(r"\.txt$", "", fn)
        for part in re.split(r" - ", base): files[n(re.sub(r"\(.*?\)", "", part))].add(sd)
        ms = re.search(r"episode-\d+-(.+?)-(?:shooting|blue|yellow|green|pink|white|goldenrod|salmon|cherry|buff|rev|script|draft|production|final|transmission)", base)   # script file names carry the title as a slug
        if ms: files[n(ms.group(1).replace("-", " "))].add(sd)
_ix = PRIVATE + "subs_index.csv"          # private index written by subs_merge_v2.py: story title -> subtitle text
if os.path.exists(_ix):
    for _r in csv.DictReader(open(_ix, encoding="utf-8")):
        for _p in re.split(r" / |\|", _r["title"]): files[n(re.sub(r"\(.*?\)", "", _p))].add("subs_stories")
alias = collections.defaultdict(set)      # normalised title -> other normalised titles of the same work
def link(a, b):
    if a and b and a != b: alias[a].add(b); alias[b].add(a)
for r in ms_rows:
    ao = (r.get("adaptation_of") or "").split("|")
    if len(ao) >= 2 and ao[1].strip(): link(n(r["title"]), n(ao[1]))
for t, x in idx.items():                   # wiki novelisation pages: "Doctor Who and the X (novelisation)" adapts one "(TV story)" page, found in the lead
    if t.endswith("(novelisation)"):
        lead = x[:3000]
        m = re.search(r"adapt\w*[^\[]{0,60}\[\[([^\]|]+\((?:TV story)\))", lead)
        if m and m.group(1) in idx: link(n(t), n(m.group(1)))
        elif re.search(r"^Doctor Who and the ", t):
            cand = re.sub(r"^Doctor Who and (?:the )?", "", re.sub(r"\s*\(novelisation\)$", "", t))
            for tt in byn.get(n(cand), []):
                if tt.endswith("(TV story)"): link(n(t), n(tt))
MANUAL_ALIAS = [("The Crusade", "Doctor Who and the Crusaders"), ("The Crusade", "The Crusaders")]   # The Dude, 15 Dec 2026 12:34: The Crusade was novelised as The Crusaders
for a, b in MANUAL_ALIAS: link(n(a), n(b))

def text_held(k):
    names = {k} | alias.get(k, set())
    for a in list(names): names |= alias.get(a, set())
    hit = {nm for nm in names if nm in files}
    return bool(hit), (sorted(hit - {k})[:2] if hit - {k} else [])

media_by_title = collections.defaultdict(set)      # media in which a title is a distinct work (an adaptation of the same-titled story is the same work)
for (media, k) in stories:
    if fam.get((k, media)) == k: continue
    media_by_title[k].add("Novel" if media == "Prose" else media)
for k, ms in media_by_title.items():                  # a prose or video row with the same title as a TV story is taken to be that story's adaptation, not a different work
    if "TV" in ms: ms -= {"Prose", "Novel", "Video"}

rows = []; quarantine = []
for (media, k), s in sorted(stories.items()):
    ours = sorted({round(y, 3) for y in s["years"]})
    # periods: clusters of beat years more than twice the tolerance apart
    clusters = 1
    for a, b in zip(ours, ours[1:]):
        if b - a > 2 * tol(a): clusters += 1
    # AHistory, medium-aware
    cand = ah.get(k, []); ah_status = "none"; ahy = []; ah_ids = []
    if cand:
        ok = [e for e in cand if (media in CAPS_MEDIA) == ah_caps(e)]
        same_style = {m for m in media_by_title[k] if (m in CAPS_MEDIA) == (media in CAPS_MEDIA)}
        if len(same_style) > 1 and (("Novel" if media == "Prose" else media) in same_style): ah_status = "ambiguous medium"
        elif not ok: ah_status = "none"
        else:
            for e in ok:
                ah_ids.append(e["ahistory_id"])
                if e["all_years"]: ahy += [int(v) for v in e["all_years"].split(";") if v]
            ah_status = "matched" if ahy else ("unit year only" if ok else "none")
    # wiki page by medium
    pages = [t for t in byn.get(k, []) if re.search(r"\((?:%s)\)$" % MEDRE.get(media, ".*"), t)]
    wk_status = "none"; wiv = []; pg = ""; pw = 0
    if len(pages) > 1: wk_status = "ambiguous pages"
    elif pages:
        pg = pages[0]; wiv = wiki_intervals(setting(idx[pg])); pw = plotwords(idx[pg]); wk_status = "matched" if wiv else "page, no date"
    def ours_in_iv(ivs): return any(near_interval(y, lo, hi) for y in ours for lo, hi, _ in ivs)
    ah_ok = bool(ahy) and any(near_interval(y, a, a) for y in ours for a in ahy)
    wk_ok = bool(wiv) and ours_in_iv(wiv)
    mutual = bool(ahy) and bool(wiv) and any(near_interval(a, lo, hi) for a in ahy for lo, hi, _ in wiv)
    strong = mutual and any(kd in STRONG and near_interval(a, lo, hi) for a in ahy for lo, hi, kd in wiv) and any(kd in STRONG and near_interval(y, lo, hi) for y in ours for lo, hi, kd in wiv)
    ahc = 1                                                       # clusters of AHistory years: a title AHistory dates in several places is not one clean label
    for a_, b_ in zip(sorted(set(ahy)), sorted(set(ahy))[1:]):
        if b_ - a_ > 2 * tol(a_): ahc += 1
    if ahc > 1 and ah_status == "matched": ah_status = "several dates"
    th, via = text_held(k)
    prov = collections.Counter(s["prov"]).most_common(1)[0][0] if s["prov"] else "unknown"
    u = [x for x in und_by.get(k, []) if media in UND.get(x["medium_group"], set())]
    # tier
    if ah_status == "ambiguous medium" or wk_status == "ambiguous pages": tier = "quarantined (ambiguous match)"
    elif ah_status == "several dates" and clusters == 1: tier = "AHistory several periods, ours one"     # a possible missing scene of ours, or two different works with one title
    elif u: tier = "AHistory undatable" + (" (part)" if u[0]["scope"].startswith("part") else "")
    elif clusters > 1: tier = "multi-period (needs scene work)"
    elif mutual and (ah_ok and wk_ok) and not strong: tier = "agree at coarse level only"
    elif mutual and (ah_ok and wk_ok): tier = "gold candidate" if th else ("silver candidate" if pw >= 150 else "agreeing, thin wiki page")
    elif mutual: tier = "sources agree, ours differs"
    elif ahy and wiv: tier = "sources conflict"
    elif ahy or wiv: tier = "one source agrees" if (ah_ok if ahy else wk_ok) else "one source differs"
    else: tier = "no external date"
    rows.append({"story_id": media + "|" + k, "title": sorted(s["titles"])[0], "media": media, "doctors": "; ".join(sorted(s["doctors"]))[:60], "master_rows": len(s["rows"]),
                 "family": ";".join(sorted(alias.get(k, set())))[:60], "ours_years": ";".join(str(round(y)) for y in ours[:6]), "ours_provenance": prov, "periods": clusters,
                 "ahistory_status": ah_status, "ahistory_ids": ";".join(ah_ids[:4]), "ahistory_years": ";".join(map(str, ahy[:5])), "ahistory_matches_ours": ah_ok,
                 "wiki_status": wk_status, "wiki_page": pg, "wiki_intervals": ";".join(f"{a}..{b}" for a, b, _ in wiv[:5]), "wiki_matches_ours": wk_ok, "ahistory_wiki_agree": mutual, "agreement_strength": ("year-level" if strong else "coarse" if mutual else ""),
                 "plot_words": pw, "text_held": th, "text_via_alias": ";".join(via), "text_checked": s["text_checked"], "ahistory_undatable": bool(u), "tier": tier})
    if tier.startswith("quarantined"): quarantine.append([media + "|" + k, ah_status, wk_status, ";".join(pages)[:120]])

# recorded hand readings of the held text (text_readings_confirmed_v1.csv): a story whose scene was read and whose date is stated becomes text-checked
cf = OUT + "text_readings_confirmed_v1.csv"
if os.path.exists(cf):
    conf = {(r["media"], n(r["title"])): r["reading_verdict"] for r in csv.DictReader(open(cf, encoding="utf-8"))}
    for r in rows:
        v = conf.get((r["media"], n(r["title"])))
        if v:
            r["text_checked"] = v.startswith("confirmed: year stated") or v.startswith("confirmed: encoded") or v.startswith("confirmed: two periods")
            r["text_reading"] = v
            if r["tier"] == "gold candidate" and r["text_checked"] and "two periods" not in v: r["tier"] = "gold (text confirmed)"
for r in rows: r.setdefault("text_reading", "")
os.makedirs(OUT, exist_ok=True)
with open(OUT + "story_tiers_v2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(OUT + "story_tiers_v2_quarantine.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["story_id", "ahistory_status", "wiki_status", "wiki_pages"]); w.writerows(quarantine)
c = collections.Counter(r["tier"] for r in rows)
info = {"run": datetime.date.today().isoformat(), "stories": len(rows), "tiers": dict(c), "ahistory_entries": len(ah_rows), "wiki_pages_indexed": len(idx),
        "text_titles_indexed": len(files), "text_alias_pairs": sum(len(v) for v in alias.values()) // 2,
        "inputs": {p: hashlib.sha1(open(p, "rb").read()).hexdigest()[:12] for p in (D + "master_beats_v0.1.0.csv", D + "master_story_list_v0.1.0.csv", D + "ahistory_entries_v2.csv", D + "ahistory_undatable_v2.csv")},
        "wiki_index": {"path": WIKI_INDEX, "bytes": os.path.getsize(WIKI_INDEX)}}
json.dump(info, open(OUT + "story_tiers_v2_run.json", "w"), indent=1)
print(len(rows), "stories")
for k_, v in c.most_common(): print(" ", k_, v)
