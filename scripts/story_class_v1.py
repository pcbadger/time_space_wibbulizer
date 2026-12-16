#!/usr/bin/env python3
"""Story-level broad-class pass for beats that broad_class_v1 left unknown (read-only; writes no data files).

Lumps beats into stories (same title + media), matches each story to a Tardis wiki page in locally held dumps
(media-aware), reads the infobox setting and plot, classifies setting / species / era, and takes the midpoint when
sources disagree on year. The dumps are read from a local directory and are never copied into the repo; only
classifications, the page title and matched keywords are written.
Run from the repo root: python3 -I scripts/story_class_v1.py [DUMP_DIR]
"""
import csv, glob, os, re, sys, statistics, collections
sys.path.insert(0, os.path.join(os.getcwd(), "scripts"))
import broad_class_v1 as bc

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "docs/eyespider_combined_list")
DUMPS = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads"
UNTITLED = re.compile(r"^\s*$|untitled|^unnamed|^\(?no title\)?|^\?+$", re.I)
SUFFIX = {  # media -> wiki page suffixes that fit
    "Audio": ("audio story", "audio", "podcast", "radio"), "Comic": ("comic story",), "Short story": ("short story",),
    "Prose": ("short story", "novel", "prose"), "Novel": ("novel", "novella"), "TV": ("tv story", "episode", "webcast", "minisode"),
    "Interactive": ("webcast", "game", "interactive", "video game"), "Video": ("video", "home video", "webcast", "minisode", "tv story"),
    "Live": ("stage play", "live", "theatrical"), "Other": (), "footnote (scene in another story)": (),
}
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(.*?\)", "", s).lower())

def strip(w):
    w = re.sub(r"<ref.*?</ref>|<ref[^>]*/>", " ", w, flags=re.S)
    w = re.sub(r"\{\{[^{}]*\}\}", " ", w); w = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", w)
    w = re.sub(r"'{2,}", "", w); w = re.sub(r"&lt;.*?&gt;|<[^>]+>", " ", w)
    return re.sub(r"\s+", " ", w)

def load_pages(wanted):
    pages = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(DUMPS, "*Tardis*.xml"))):
        t = open(f, errors="ignore").read()
        for m in re.finditer(r"<page>.*?</page>", t, re.S):
            p = m.group(0); mt = re.search(r"<title>([^<]+)</title>", p)
            if not mt: continue
            k = norm(mt.group(1))
            if k in wanted: pages[k].append((mt.group(1), p))
    return pages

def pick(cands, media):
    suf = SUFFIX.get(media, ())
    fit = [c for c in cands if any(s in c[0].lower() for s in suf)] if suf else []
    if len(fit) >= 1: return max(fit, key=lambda c: len(c[1])), ("media-matched" if len(fit) == 1 else "media-matched, %d pages" % len(fit))
    if len(cands) == 1: return cands[0], "title only (media suffix differs)"
    return None, "ambiguous: %d pages, none fit %s" % (len(cands), media)

STOP = re.compile(r"^(Cast|Crew|Characters|Worldbuilding|Notes|Story notes|Continuity|Footnotes|References|External links|Behind the scenes|Production|Reception|Credits|Appearances|Cast notes|Plot holes|Quotes|Home video|Merchandise|Publication|Contents|Cover|Other media|Awards|Trivia)\\b", re.I)
PLOT = re.compile(r"^(Plot|Synopsis|Summary|Publisher's summary|Story|Part |Episode |Chapter |Prologue|Epilogue)", re.I)
def plot_text(w):
    """All plot-like sections concatenated (Synopsis, Plot, Summary and their sub-parts), up to the first non-plot heading after plot began."""
    out, on = [], False
    for part in re.split(r"\n(?==+[^=\n]+=+[ \t]*\n)", w):
        m = re.match(r"=+\s*([^=\n]+?)\s*=+[ \t]*\n", part)
        if not m: continue
        h = m.group(1)
        if PLOT.search(h): on = True; out.append(part[m.end():])
        elif on and STOP.search(h): break
        elif on: out.append(part[m.end():])
    return " ".join(out)

def years_in(text):
    ys = []
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th) century\b(?!\s*BC)", text):
        c = int(m.group(1)); ys.append((c - 1) * 100 + 50)
    for m in re.finditer(r"\b(1[0-9]{3}|20[0-9]{2})s?\b", text): ys.append(int(m.group(1)) + (5 if m.group(0).endswith("s") else 0))
    for m in re.finditer(r"\b([2-9][0-9]{3}|[1-9][0-9]{4,5})\b", text): ys.append(int(m.group(1)))
    return [y for y in ys if 1000 <= y <= 200000]

def classify_text(infobox_setting, plot, ptypes, limit=6000):
    r = dict(setting="unknown", species="", era="", mid="", ev=[], conf="low")
    info = strip(infobox_setting or ""); pl = strip(plot or "")[:limit]
    both = info + " " + pl
    # setting
    if re.search(r"time vortex|land of fiction|the matrix|pocket universe|between universes|outside (of )?(space|time)", info, re.I):
        r.update(setting="outside"); r["ev"].append("infobox outside"); r["conf"] = "medium"; return r
    pl_names = [n for n in ptypes if len(n) > 3 and re.search(r"\b" + re.escape(n) + r"\b", both, re.I)]
    e_info = len(bc.EARTH_WORDS.findall(info)) + len(re.findall(r"\bcentury\b", info))
    s_info = len(bc.SPACE_WORDS.findall(info)) + sum(1 for n in pl_names if re.search(r"\b" + re.escape(n) + r"\b", info, re.I))
    e_pl = len(re.findall(r"\b(London|England|Earth|Britain|Paris|America|village|town|school|hospital|police|church|the army|Victorian|medieval)\b", pl))
    s_pl = len(re.findall(r"\b(planet|spaceship|space station|starship|colony|colonists|asteroid|galaxy|alien world|orbit|moon base)\b", pl, re.I)) + len(pl_names)
    E, S = e_info * 3 + e_pl, s_info * 3 + s_pl
    if info.strip() and (e_info or s_info) and not (e_info and s_info):
        E, S = (e_info * 3 + e_pl, 0) if e_info else (0, s_info * 3 + s_pl)  # infobox is decisive when it points one way
        if e_info: S = 0
        else: E = 0
        r["ev"].append("infobox decides")
        r["setting"] = "earth" if e_info else "space"; r["conf"] = "medium"
    elif E >= 3 and E >= 2 * max(S, 1): r.update(setting="earth", conf="medium" if e_info else "low"); r["ev"].append("earth words %d/%d" % (E, S))
    elif S >= 3 and S >= 2 * max(E, 1): r.update(setting="space", conf="medium" if s_info else "low"); r["ev"].append("space words %d/%d" % (S, E))
    elif E + S >= 4: r.update(setting="mixed"); r["ev"].append("mixed earth/space %d/%d" % (E, S)); return r
    elif E or S: r["ev"].append("thin evidence earth/space %d/%d" % (E, S)); return r
    else: return r
    # species (space)
    if r["setting"] == "space":
        types = [ptypes[n] for n in pl_names if ptypes[n] in ("human", "alien")]
        hum = len(re.findall(r"\b(human colony|colonists|human colonists|Earth colony|humans?)\b", pl, re.I)); ali = len(re.findall(r"\b(alien|natives|aliens)\b", pl, re.I))
        if types and len(set(types)) == 1: r["species"] = types[0]; r["ev"].append("planet table " + types[0])
        elif hum >= 3 and hum >= 2 * ali: r["species"] = "human"; r["ev"].append("humans mentioned %d" % hum)
        elif ali >= 3 and ali >= 2 * hum: r["species"] = "alien"; r["ev"].append("aliens mentioned %d" % ali)
        else: r["species"] = "unknown"
    # era: infobox years first, plot years second; midpoint of the two sources when they disagree
    yi, yp = years_in(info), years_in(pl)
    cands = []
    if yi: cands.append(statistics.median(yi))
    if yp and not yi: cands.append(statistics.median(yp))
    elif yp:
        pm = statistics.median(yp)
        if bc.era_of(pm) != bc.era_of(cands[0]): cands.append(pm)  # genuine disagreement: take the midpoint of the two
    if r["setting"] == "space" and r["species"] == "human": r["era"] = "future"; r["ev"].append("human in space is future")
    elif r["setting"] == "earth" or (r["setting"] == "space" and r["species"] == "alien"):
        if cands:
            mid = statistics.mean(cands); r["mid"] = int(mid); r["era"] = bc.era_of(mid)
            r["ev"].append("years: infobox %s, plot %s -> midpoint %d" % (int(statistics.median(yi)) if yi else "-", int(statistics.median(yp)) if yp else "-", mid))
            if not yi: r["conf"] = "low"
        else: r["era"] = "unknown"
    return r

# ---- local story-text sources (epubs of anthologies and novels, OCR text files). Read in memory; never copied. ----
import zipfile, io, html as _html
def epub_chapters(data, label):
    out = []
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return out
    for n in z.namelist():
        if not re.search(r"\.(x?html?)$", n, re.I): continue
        try: t = z.read(n).decode("utf8", "ignore")
        except Exception: continue
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<(?:h1|h2|h3|title)[^>]*>(.*?)</(?:h1|h2|h3|title)>", t, re.S | re.I)]
        body = _html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style).*?</\1>", " ", t, flags=re.S | re.I)))
        if len(body) < 3000: continue
        for h in heads[:3]:
            h = re.sub(r"^(chapter|part)?\s*[\divxlc]+[.:\-\s]+", "", h, flags=re.I).strip()
            if h: out.append((norm(h), label, body))
    return out

def text_sources(wanted):
    idx = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(DUMPS, "*.zip"))):
        try: z = zipfile.ZipFile(f)
        except Exception: continue
        for n in z.namelist():
            base = os.path.basename(n)
            if n.lower().endswith(".epub"):
                for k, lab, body in epub_chapters(z.read(n), os.path.basename(n)):
                    if k in wanted: idx[k].append((lab, body))
            elif n.lower().endswith(".txt") and "text_out" in n and not base.startswith(("errors", "needs_ocr")):
                k = norm(re.sub(r"^\d+\s*", "", re.sub(r"_ocr\.pdf\.txt$|\.txt$", "", base)))
                if k in wanted: idx[k].append((base, z.read(n).decode("utf8", "ignore")))
    return idx

def main():
    ptypes = bc.planet_types(); allb = bc.beats()
    weak = [b for b in allb if b["v2"].get("placement") == "default" or b["v2"].get("unknownLocationProxy")]
    unk = [b for b in weak if bc.classify(b, ptypes)["setting"] == "unknown"]
    stories = collections.OrderedDict()
    untitled = []
    for b in unk:
        media = b["v2"].get("media") or ""
        if UNTITLED.search(b["title"] or ""): untitled.append(b); continue
        stories.setdefault((norm(b["title"]), media), []).append(b)
    wanted = {k[0] for k in stories}
    pages = load_pages(wanted)
    rows = []; C = collections.Counter()
    for (k, media), bs in stories.items():
        row = dict(title=bs[0]["title"], media=media, group="; ".join(sorted({b["v2"]["masterGroup"] for b in bs})), beats="; ".join(b["id"] for b in bs),
                   page="", match="no wiki page", setting="unknown", species="", era="", mid="", conf="", evidence="")
        if k in pages and len(k) > 3:
            pg, how = pick(pages[k], media); row["match"] = how
            if pg:
                row["page"] = pg[0]; w = pg[1]
                im = re.search(r"\|[ \t]*setting[ \t]*=[ \t]*([^\n]*)", w); infobox = im.group(1) if im else ""
                plot = plot_text(w)
                c = classify_text(infobox, plot, ptypes)
                row.update(setting=c["setting"], species=c["species"], era=c["era"], mid=c["mid"], conf=c["conf"], evidence="; ".join(c["ev"]))
        rows.append(row)
        C[(row["setting"], row["species"], row["era"])] += 1
    # second source: local story texts for stories the wiki pass could not place
    todo = {norm(r["title"]) for r in rows if r["setting"] in ("unknown", "mixed")}
    tx = text_sources(todo)
    for r in rows:
        if r["setting"] not in ("unknown", "mixed"): continue
        hits = tx.get(norm(r["title"]))
        if not hits: continue
        lab, body = max(hits, key=lambda h: len(h[1]))
        c = classify_text("", body, ptypes, limit=60000)
        if c["setting"] in ("earth", "space", "outside"):
            r.update(setting=c["setting"], species=c["species"], era=c["era"], mid=c["mid"], conf="low (story text)", evidence="story text: " + "; ".join(c["ev"]), page=r["page"] or "(text: " + lab[:60] + ")")
    # Adaptation links (adaptation_links_v1.csv): an adaptation is reference material for its parent, so the pair is one story and
    # shares one class. Rulings are applied first, then classes flow across links until nothing changes.
    rul = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(OUT, "broad_class_rulings_v1.csv")))}
    for r in rows:
        for bid in r["beats"].split("; "):
            if bid in rul:
                g = rul[bid]; r.update(setting=g["setting"], species=g["species"], era=g["era"], conf="ruling", evidence=g["source"] + ": " + g["note"][:90], mid="")
    byid = {b["id"]: b for b in allb}
    row_of = {bid: r for r in rows for bid in r["beats"].split("; ")}
    links = list(csv.DictReader(open(os.path.join(OUT, "adaptation_links_v1.csv"))))
    nb_ = collections.defaultdict(set)
    for l in links: nb_[l["adaptation beat"]].add(l["parent beat"]); nb_[l["parent beat"]].add(l["adaptation beat"])
    full = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    def strong_class(b):
        if b["v2"].get("placement") == "default" or b["v2"].get("unknownLocationProxy"): return None
        c = bc.classify(b, ptypes)
        if c["setting"] not in ("earth", "space", "outside"): return None
        y = b.get("year"); era = c["era"] or (bc.era_of(y) if isinstance(y, (int, float)) and abs(y) < 10 ** 6 else "")
        return dict(setting=c["setting"], species=c["species"], era=era if c["setting"] != "outside" else "")
    inherited = 0
    for _ in range(3):
        for r in rows:
            if full(r) or r["conf"] == "ruling": continue
            best = None
            for bid in r["beats"].split("; "):
                for o in nb_.get(bid, ()):
                    if o in row_of and row_of[o] is not r and full(row_of[o]): cand = (row_of[o]["setting"], row_of[o]["species"], row_of[o]["era"], "linked story " + row_of[o]["title"][:40])
                    elif o in byid and o not in row_of:
                        sc = strong_class(byid[o])
                        cand = (sc["setting"], sc["species"], sc["era"], "well-placed parent/adaptation " + byid[o]["title"][:40]) if sc and (sc["setting"] == "outside" or sc["era"] or (sc["setting"] == "space" and sc["species"] == "human")) else None
                    else: cand = None
                    if cand and (best is None or cand[3].startswith("well")): best = cand
            if best:
                r.update(setting=best[0], species=best[1], era=best[2], conf="inherited via adaptation link", evidence="inherited from " + best[3]); inherited += 1
    print("inherited through adaptation links:", inherited)
    # The Dude's rulings override everything (docs/eyespider_combined_list/broad_class_rulings_v1.csv)
    rul = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(OUT, "broad_class_rulings_v1.csv")))}
    for r in rows:
        for bid in r["beats"].split("; "):
            if bid in rul:
                g = rul[bid]; r.update(setting=g["setting"], species=g["species"], era=g["era"], conf="ruling", evidence=g["source"] + ": " + g["note"][:90], mid="")
    C = collections.Counter((r["setting"], r["species"], r["era"]) for r in rows)
    hdr = ["title", "media", "group", "beat ids", "wiki page", "match", "setting", "species", "era", "midpoint year", "confidence", "evidence"]
    with open(os.path.join(OUT, "broad_class_stories_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr)
        for r in rows: w.writerow([r["title"], r["media"], r["group"], r["beats"], r["page"], r["match"], r["setting"], r["species"], r["era"], r["mid"], r["conf"], r["evidence"]])
    # untitled review list: details we hold for each
    with open(os.path.join(OUT, "broad_class_untitled_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["beat id", "title as listed", "media", "group", "series / era string", "Doctor", "friends", "foes", "monsters", "year label", "location"])
        for b in untitled:
            w.writerow([b["id"], b["title"], b["v2"].get("media"), b["v2"]["masterGroup"], b["era"], b.get("doctor"), b.get("friends") or "", b.get("foes") or "", b.get("monsters") or "", b.get("yearLabel"), b.get("location")])
    open_set = [r for r in rows if r["setting"] in ("earth", "space") and not ((r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future")))]
    with open(os.path.join(OUT, "broad_class_setting_only_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["title", "media", "group", "beat ids", "setting", "species", "era", "midpoint year", "wiki page", "confidence", "evidence"])
        for r in sorted(open_set, key=lambda r: (r["setting"], r["species"], r["title"])): w.writerow([r["title"], r["media"], r["group"], r["beats"], r["setting"], r["species"], r["era"], r["mid"], r["page"], r["conf"], r["evidence"]])
    resolved = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    nb = lambda r: len(r["beats"].split("; "))
    L = ["# Story-level broad-class pass v1 (read-only)", "",
         "Beats left unknown by the first pass: %d, in %d stories plus %d untitled beats (see broad_class_untitled_v1.csv)." % (len(unk), len(rows), len(untitled)), "",
         "Stories with a wiki page found: %d; with no page: %d." % (sum(1 for r in rows if r["page"]), sum(1 for r in rows if not r["page"])),
         "Stories fully resolved: %d (%d beats)." % (sum(1 for r in rows if resolved(r)), sum(nb(r) for r in rows if resolved(r))),
         "Setting known but species or era open: %d stories." % sum(1 for r in rows if r["setting"] in ("earth", "space") and not resolved(r)),
         "Mixed earth/space: %d stories. Still unknown setting: %d stories (%d beats)." % (sum(1 for r in rows if r["setting"] == "mixed"), sum(1 for r in rows if r["setting"] == "unknown"), sum(nb(r) for r in rows if r["setting"] == "unknown")), "",
         "## Result by setting / species / era (stories)", ""] + ["* %s / %s / %s: %d" % (k[0], k[1] or "-", k[2] or "-", v) for k, v in C.most_common()]
    L += ["", "## Unknown setting by media (stories)", ""] + ["* %s: %d" % (k, v) for k, v in collections.Counter(r["media"] for r in rows if r["setting"] == "unknown").most_common()]
    open(os.path.join(OUT, "broad_class_stories_summary_v1.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
