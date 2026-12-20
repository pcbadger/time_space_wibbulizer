#!/usr/bin/env python3
"""Check annual-story beats against the Tardis wiki annual page dump (titles only; the dump itself stays in the private store).
Usage (repo root): python3 -I scripts/annual_title_check_v1.py WIKI_XML [GROUPS_CSV]
Reads data/*.json; writes docs/migration_review/annual_story_titles_wiki_v1.csv (title list from the dump) and annual_beats_vs_wiki_v1.csv.
A beat counts as an annual story if its id has ANN or its title names an Annual. Matching is on normalised title, then on annual year when both are known."""
import csv, os, re, sys, collections, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import migration_candidates_v1 as mc, probable_duplicates_v1 as pdv
NS = "{http://www.mediawiki.org/xml/export-0.11/}"; OUT = os.path.join(mc.ROOT, "docs", "migration_review")
def fld(tx, k):
    m = re.search(r"^\|\s*" + k + r"\s*=\s*(.*)$", tx, re.M)
    return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", m.group(1)).replace("''", "").strip() if m else ""
def annual_year(s):
    m = re.search(r"\b(19\d\d|20\d\d)\b", s or ""); return int(m.group(1)) if m else None
def wiki_rows(path):
    rows = []
    for p in ET.parse(path).getroot().findall(NS + "page"):
        title = p.find(NS + "title").text; tx = p.find(NS + "revision/" + NS + "text").text or ""
        if tx.startswith("#REDIRECT"): continue
        typ = re.search(r"\(([^)]*)\)$", title); anth = fld(tx, "anthology"); cats = re.findall(r"\[\[Category:([^\]|]+)", tx)
        yr = annual_year(anth) or next((int(m.group(1)) for c in cats for m in [re.match(r"(\d{4}) DWAN", c)] if m), None) or annual_year(fld(tx, "release date"))
        rows.append([re.sub(r"\s*\([^)]*\)$", "", title), title, typ.group(1) if typ else "", anth, fld(tx, "doctor"), fld(tx, "release date"), yr or ""])
    return rows
def beat_year(b):
    i = b["id"]; m = re.search(r"ANN-?(\d\d)", i) or re.match(r"ANN-(\d\d)-", i)
    if m: y = int(m.group(1)); return 1900 + y if y > 40 else 2000 + y
    return annual_year(b.get("title"))
def is_annual(b):
    return "ANN" in b["id"].upper() or "annual" in str(b.get("title", "")).lower()
def main(wiki, groups_csv=None):
    W = wiki_rows(wiki); os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "annual_story_titles_wiki_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["story title", "wiki page title", "page type", "anthology", "doctor", "release date", "annual year"]); w.writerows(sorted(W))
    byt = collections.defaultdict(list)
    for r in W: byt[pdv.key(r[0])].append(r)
    B, order, _ = mc.load_beats(mc.ROOT)
    ingroup = set()
    if groups_csv:
        for r in csv.DictReader(open(groups_csv, encoding="utf-8")): ingroup.update(r["beat ids"].split("; "))
    out = []; st = collections.Counter()
    for i in order:
        b = B[i]
        if not is_annual(b): continue
        k = pdv.key(b.get("title")); hits = byt.get(k, []); by = beat_year(b)
        if not hits: res = "title not in wiki annual list"
        elif by and not any(h[6] == by for h in hits if h[6] != ""): res = "title found, but not in the %s annual (wiki: %s)" % (by, ", ".join(sorted({str(h[6]) for h in hits if h[6] != ""})) or "year unknown")
        else: res = "title and year match" if by else "title matches (beat has no annual year)"
        st[res.split(" (")[0].split(", but")[0]] += 1; st["in probable-duplicates list: " + ("yes" if i in ingroup else "no") + " / " + res.split(" (")[0][:20]] += 1
        out.append([i, b.get("title"), b.get("doctor"), mc.v2(b).get("media"), by or "", "yes" if i in ingroup else "no", res, "; ".join(h[1] + " [" + str(h[6]) + "]" for h in hits)[:200]])
    with open(os.path.join(OUT, "annual_beats_vs_wiki_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["beat id", "title", "doctor", "media", "annual year (from id or title)", "in probable-duplicates list", "result", "wiki matches"]); w.writerows(out)
    return W, out, st, ingroup
if __name__ == "__main__":
    W, out, st, ing = main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(len(W), "wiki pages;", len(out), "annual beats;", sum(1 for o in out if o[5] == "yes"), "of them in the probable-duplicates list")
    for k, v in sorted(st.items()): print(" ", k, v)
