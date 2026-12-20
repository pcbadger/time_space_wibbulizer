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

STOP = re.compile(r"^(Cast|Crew|Characters|Worldbuilding|Notes|Story notes|Continuity|Footnotes|References|External links|Behind the scenes|Production|Reception|Credits|Appearances|Cast notes|Plot holes|Quotes|Home video|Merchandise|Publication|Contents|Cover|Other media|Awards|Trivia)\b", re.I)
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
    """Years and periods in text, each span counted once. BC dates are skipped. A period is kept only if its whole span fits one era
    (the 20th century spans 1960 and the 21st spans 2030, so those are held open)."""
    ys, taken = [], []
    def free(m):
        if any(m.start() < e and s0 < m.end() for s0, e in taken): return False
        taken.append((m.start(), m.end())); return True
    for m in re.finditer(r"\b(\d{1,3})(?:st|nd|rd|th) century\b" + bc.BC_AFTER, text, re.I):
        if not free(m): continue
        y = bc.period_mid(*bc.century_span(int(m.group(1))))
        if y is not None: ys.append(y)
    for m in re.finditer(r"\b(\d{3,6})(s?)\b" + bc.BC_AFTER, text, re.I):
        if not free(m): continue
        v = int(m.group(1))
        if not 1000 <= v <= 200000: continue
        if m.group(2):
            y = bc.period_mid(*bc.decade_span(v))   # a decade crossing 1960 or 2030 (the 2030s) is held open
            if y is not None: ys.append(y)
        else: ys.append(v)
    return ys

def classify_text(infobox_setting, plot, ptypes, limit=6000):
    r = dict(setting="unknown", species="", era="", mid="", ev=[], conf="low")
    info = strip(infobox_setting or ""); pl = strip(plot or "")[:limit]
    both = info + " " + pl
    # setting
    if re.search(r"time vortex|land of fiction|the matrix|pocket universe|between universes|outside (of )?(space|time)", info, re.I):
        r.update(setting="outside"); r["ev"].append("infobox outside"); r["conf"] = "medium"; return r
    pl_names = [n for n in ptypes if len(n) > 3 and re.search(r"\b" + re.escape(n) + r"\b", both, re.I)]
    e_info = len(bc.EARTH_PLACE.findall(info)) + len(bc.EARTH_WORDS.findall(info)) - len(bc.EARTH_PLACE.findall(info))  # a century is not an Earth cue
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
    if yp and not yi and r["setting"] == "earth": cands.append(statistics.median(yp))  # plot years alone are not trusted for alien space
    elif yp and yi:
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


# ---- more evidence: wiki category tags and AHistory (two-wiki rule: story text, then wiki and AHistory) --------------------
EARTH_PLACES = set()
def earth_places():
    if EARTH_PLACES: return EARTH_PLACES
    for r in csv.DictReader(open(os.path.join(OUT, "place_geo_table_v1.csv"))): EARTH_PLACES.add(r["place key"].strip().lower())
    EARTH_PLACES.update("england great britain united kingdom uk scotland wales ireland europe asia africa america united states usa canada australia oceania middle east russia germany france italy china japan india egypt".split())
    return EARTH_PLACES

def cat_evidence(cats, ptypes):
    """Setting / era evidence from a wiki page's category tags. Returns dict(setting, species, era, year, ev). Weaker than the infobox."""
    r = dict(setting="", species="", era="", year=None, ev=[])
    for c in cats:
        m = re.match(r"(?:\w+ )?[Ss]tories set (?:in|on|at|during|entirely in|outside) (?:the )?(.+)$", c) or re.match(r"(?:Audio |Comic |Short )?stories set (?:in|on) (?:the )?(.+)$", c, re.I)
        if not m: continue
        x = m.group(1).strip(); xl = x.lower()
        if re.search(r"^(time and space|tardis|land of fiction)$|^outside time and space", xl) or "entirely in the tardis" in c.lower():
            r.update(setting="outside"); r["ev"].append("category: " + c); continue
        if re.search(r"dreams|virtual realit", xl): r.setdefault("weak_outside", c); continue
        ym = re.match(r"(\d{3,4})$", x); dm = re.match(r"(\d{3,4})s$", x); cm = re.match(r"(\d{1,3})(?:st|nd|rd|th) century$", x, re.I)
        if ym: r["year"] = int(ym.group(1)); r["ev"].append("category year"); continue
        if dm:
            y = bc.period_mid(*bc.decade_span(int(dm.group(1))))
            if y is not None: r["year"] = y; r["ev"].append("category decade")
            else: r["ev"].append("category decade held open (spans eras): " + x)
            continue
        if cm:
            y = bc.period_mid(*bc.century_span(int(cm.group(1))))
            if y is not None: r["year"] = y; r["ev"].append("category century")
            else: r["ev"].append("category century held open (spans eras): " + x)
            continue
        if xl == "far future": r["era"] = "future"; r["ev"].append("category: far future"); continue
        if xl == "distant past": r["era"] = "past"; r["ev"].append("category: distant past"); continue
        if re.match(r"world war (i|1)$", xl): r["year"] = 1916; r["ev"].append("category: WWI"); continue
        if re.match(r"world war (ii|2)$", xl): r["year"] = 1942; r["ev"].append("category: WWII"); continue
        if xl in ("rassilon era", "dark times"): r.update(setting="space", species="alien", era="past"); r["ev"].append("category: " + c); continue
        if xl in ("last great time war", "e-space") or xl.startswith("sol system"): continue  # too loose for a setting
        if xl == "earth" or xl in earth_places(): r["setting"] = r["setting"] or "earth"; r["ev"].append("category place: " + x); continue
        if xl in ptypes: r.update(setting="space", species=ptypes[xl] if ptypes[xl] in ("human", "alien") else ""); r["ev"].append("category planet: " + x); continue
        if xl in ("the moon", "moon", "neptune", "mars"): r["setting"] = r["setting"] or "space"; r["ev"].append("category: " + x)
    return r

def ahistory_years():
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(OUT, "ahistory_entries_v2.csv"))):
        if r["year"] and r["heading_kind"] == "dated":
            try: d[norm(r["ahistory_title"])].append(int(float(r["year"])))
            except ValueError: pass
    return {k: v[0] for k, v in d.items() if len(v) == 1}

def main():
    ptypes = bc.planet_types(); allb = bc.beats()
    weak = [b for b in allb if (b["v2"].get("placement") == "default" or b["v2"].get("unknownLocationProxy")) and not b["v2"].get("parked")]  # parked beats are not revisited (The Dude, 16 Dec 2026)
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
                row["_cats"] = re.findall(r"\[\[Category:([^\]|]+)", w)
                row["_yi"] = years_in(strip(infobox)); row["_yp"] = years_in(strip(plot)[:6000])
                row.update(setting=c["setting"], species=c["species"], era=c["era"], mid=c["mid"], conf=c["conf"], evidence="; ".join(c["ev"]))
        rows.append(row)
        C[(row["setting"], row["species"], row["era"])] += 1
    # second source: local story texts for stories the wiki pass could not place
    todo = {norm(r["title"]) for r in rows if r["setting"] == "unknown"}
    tx = text_sources(todo)
    for r in rows:
        if r["setting"] != "unknown": continue
        # a text file is matched by title only, so it is used only for prose-type stories; a TV story or a footnote beat sharing a title with a short story is not that story (spot-check, 18 Dec 2026)
        if not any(w in r["media"].lower() for w in ("short story", "prose", "novel")): continue
        hits = tx.get(norm(r["title"]))
        if not hits: continue
        lab, body = max(hits, key=lambda h: len(h[1]))
        c = classify_text("", body, ptypes, limit=60000)
        if c["setting"] in ("earth", "space", "outside"):
            r.update(setting=c["setting"], species=c["species"], era=c["era"], mid=c["mid"], conf="low (story text)", evidence="story text: " + "; ".join(c["ev"]), page=r["page"] or "(text: " + lab[:60] + ")")
    # more evidence for stories still not fully placed: wiki categories and AHistory (independent of each other and of the plot text)
    ahist = ahistory_years()
    isfull = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    for r in rows:
        if isfull(r) or r["setting"] == "mixed": continue
        ce = cat_evidence(r.get("_cats", []), ptypes); ah = ahist.get(norm(r["title"]))
        ev = list(ce["ev"])
        if r["setting"] == "unknown":
            if ce["setting"]: r.update(setting=ce["setting"], species=ce["species"], conf="low (wiki category)")
            elif ce.get("weak_outside"): r.update(setting="outside", conf="low (dream or virtual reality category; to verify)"); ev.append("category: " + ce["weak_outside"])
        elif r["setting"] == "space" and r["species"] in ("", "unknown") and ce["species"]: r["species"] = ce["species"]; ev.append("category species")
        if r["setting"] == "space" and ce["setting"] == "earth" and r["conf"].startswith("low") or (r["setting"] == "space" and ce["setting"] == "earth" and "category" not in r["evidence"] and r["conf"] == "low"):
            r["setting"] = "mixed"; r["species"] = ""; r["era"] = ""; ev.append("conflict: text or plot says space, wiki category says Earth place")
        if r["setting"] == "space" and r["species"] == "human" and not r["era"]: r["era"] = "future"; ev.append("human in space is future")
        # era candidates by independent source: wiki (infobox years, else category year), AHistory; plot years only if nothing else
        wy = statistics.median(r["_yi"]) if r.get("_yi") else ce["year"]
        cands = [("wiki", wy)] if wy else []
        if ah: cands.append(("AHistory", ah)); ev.append("AHistory year %d" % ah)
        plot_only_ok = r["setting"] == "earth"  # for alien space, plot years are too often release years or Earth framing
        if not cands and r.get("_yp") and plot_only_ok: cands.append(("plot", statistics.median(r["_yp"])))
        if r["setting"] == "unknown" and cands and all(y < 1960 for _, y in cands) and not ce["setting"]:
            r.update(setting="earth", conf="low (dated before 1960 by " + "/".join(n for n, _ in cands) + ")"); ev.append("probable earth: dated before 1960")
        need_era = r["setting"] == "earth" or (r["setting"] == "space" and r["species"] == "alien")
        if need_era and r["era"] in ("", "unknown"):
            if cands:
                ys = [y for _, y in cands]; mid = statistics.mean(ys); cls = {bc.era_of(y) for y in ys}
                r["mid"] = int(mid)
                # disagreeing sources keep the era open: the midpoint is a display proxy only (Chas, round 248)
                r["era"] = bc.era_of(mid) if len(cls) == 1 else "unknown"
                ev.append((("sources agree on %s, year %d" % (r["era"], mid)) if len(cands) > 1 else ("single source: %s, year %d" % (cands[0][0], mid))) if len(cls) == 1 else ("sources disagree (%s); midpoint %d" % (", ".join("%s %d" % (n, y) for n, y in cands), mid)))
            elif ce["era"]: r["era"] = ce["era"]
        if ev: r["evidence"] = (r["evidence"] + "; " if r["evidence"] else "") + "; ".join(ev)
    # Clive's own clue overrides (DWM reviews and strip guides, hand-read; low confidence), below The Dude's rulings
    clues = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(OUT, "broad_class_clues_v1.csv")))}
    for r in rows:
        if isfull(r) or r["conf"] == "ruling": continue
        for bid in r["beats"].split("; "):
            if bid in clues:
                g = clues[bid]; r.update(setting=g["setting"], species=g["species"], era=g["era"], conf="low (hand-read clue)", evidence=g["source"] + ": " + g["note"][:110], mid="")
    # Adaptation links (adaptation_links_v1.csv): an adaptation is reference material for its parent, so the pair is one story and
    # shares one class. Rulings are applied first, then classes flow across links until nothing changes.
    rul = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(OUT, "broad_class_rulings_v1.csv")))}
    def apply_rulings():
        """Rulings are keyed by beat. A group with several beats is changed only if every beat is ruled (and agrees); otherwise it is flagged."""
        for r in rows:
            ids = r["beats"].split("; "); ruled = [b for b in ids if b in rul]
            if not ruled: continue
            vals = {(rul[b]["setting"], rul[b]["species"], rul[b]["era"]) for b in ruled}
            if len(ruled) == len(ids) and len(vals) == 1:
                g = rul[ruled[0]]; r.update(setting=g["setting"], species=g["species"], era=g["era"], conf="ruling", evidence=g["source"] + ": " + g["note"][:90], mid="")
            else:
                r["evidence"] = (r["evidence"] + "; " if r["evidence"] else "") + "PARTIAL OR CONFLICTING RULING for %s, group not changed" % ", ".join(ruled)
    apply_rulings()
    byid = {b["id"]: b for b in allb}
    row_of = {bid: r for r in rows for bid in r["beats"].split("; ")}
    links = [l for l in csv.DictReader(open(os.path.join(OUT, "adaptation_links_v1.csv"))) if l["direction"] == "directed"]  # tied links stay undirected
    # child -> parent only (Chas, round 237): an adaptation takes its class from its own parent, never from siblings.
    # Undirected (tied) links are left out. Parents are shared by many adaptations, so siblings must not donate to each other.
    parents = collections.defaultdict(set)
    for l in links: parents[l["adaptation beat"]].add((l["parent beat"], l["parent title"], l["parent media"]))
    nb_ = {c: {p for p, _, _ in ps} for c, ps in parents.items()}
    full = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    def strong_class(b):
        if b["v2"].get("placement") == "default" or b["v2"].get("unknownLocationProxy"): return None
        c = bc.classify(b, ptypes)
        if c["setting"] not in ("earth", "space", "outside"): return None
        y = b.get("year"); era = c["era"] or (bc.era_of(y) if isinstance(y, (int, float)) and abs(y) < 10 ** 6 else "")
        return dict(setting=c["setting"], species=c["species"], era=era if c["setting"] != "outside" else "")
    inherited = 0; proposals = []
    for r in rows:
        if full(r) or r["conf"] == "ruling": continue
        cands = []   # (setting, species, era, donor beat id, relation)
        for bid in r["beats"].split("; "):
            for o in sorted(nb_.get(bid, ())):
                if o in row_of and row_of[o] is not r:
                    d = row_of[o]
                    if d["setting"] == "mixed" or full(d):
                        cands.append((d["setting"], d["species"], d["era"], o, "parent (story pass) " + d["title"][:40]))
                elif o in byid and o not in row_of:
                    sc = strong_class(byid[o])
                    if sc and (sc["setting"] == "outside" or sc["era"] or (sc["setting"] == "space" and sc["species"] == "human")):
                        cands.append((sc["setting"], sc["species"], sc["era"], o, "parent (well placed) " + byid[o]["title"][:40]))
        if not cands: continue
        classes = {c[:3] for c in cands}; donors = sorted({c[3] for c in cands})
        conflict = "conflict: parents disagree" if len(classes) > 1 else ""
        best = next((c for c in cands if c[0] == "mixed"), cands[0])
        proposals.append([r["beats"], r["title"], r["media"], r["setting"], r["species"], r["era"], best[0], best[1], best[2], best[4], "; ".join(donors), "child to parent", conflict]); inherited += 1
    # Proposed only (Chas, round 238): the stored class is not replaced; donor, relation and conflict are kept for review.
    with open(os.path.join(OUT, "adaptation_inheritance_proposed_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["beat ids", "title", "media", "current setting", "current species", "current era", "proposed setting", "proposed species", "proposed era", "donor (evidence)", "donor beat ids", "relation", "conflict"]); w.writerows(proposals)
    print("proposed through adaptation links (not applied):", inherited)
    # The Dude's rulings override everything (docs/eyespider_combined_list/broad_class_rulings_v1.csv)
    apply_rulings()
    C = collections.Counter((r["setting"], r["species"], r["era"]) for r in rows)
    hdr = ["title", "media", "group", "beat ids", "wiki page", "match", "setting", "species", "era", "midpoint year", "confidence", "evidence", "era conflict (midpoint of disagreeing sources)"]
    with open(os.path.join(OUT, "broad_class_stories_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr)
        for r in rows: w.writerow([r["title"], r["media"], r["group"], r["beats"], r["page"], r["match"], r["setting"], r["species"], r["era"], r["mid"], r["conf"], r["evidence"], "yes" if "sources disagree" in r["evidence"] else ""])
    # untitled review list: details we hold for each
    with open(os.path.join(OUT, "broad_class_untitled_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["beat id", "title as listed", "media", "group", "series / era string", "Doctor", "friends", "foes", "monsters", "year label", "location"])
        for b in untitled:
            w.writerow([b["id"], b["title"], b["v2"].get("media"), b["v2"]["masterGroup"], b["era"], b.get("doctor"), b.get("friends") or "", b.get("foes") or "", b.get("monsters") or "", b.get("yearLabel"), b.get("location")])
    # active mixed list, generated in this run after the rulings; 'mixed' means more than one setting (Earth, space or outside)
    with open(os.path.join(OUT, "broad_class_mixed_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["title", "media", "group", "beat ids", "wiki page", "earth/space vote evidence", "infobox year", "plot year", "era hint (infobox first, then plot)", "era recorded by ruling", "ruling or conflict note"])
        for r in rows:
            if r["setting"] != "mixed": continue
            yi, yp = r.get("_yi") or [], r.get("_yp") or []
            hint = bc.era_of(statistics.median(yi)) if yi else (bc.era_of(statistics.median(yp)) if yp else "")
            w.writerow([r["title"], r["media"], r["group"], r["beats"], r["page"], r["evidence"][:100], int(statistics.median(yi)) if yi else "", int(statistics.median(yp)) if yp else "", hint, r["era"], "ruling" if r["conf"] == "ruling" else ""])
    open_set = [r for r in rows if r["setting"] in ("earth", "space") and not ((r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future")))]
    with open(os.path.join(OUT, "broad_class_setting_only_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["title", "media", "group", "beat ids", "setting", "species", "era", "midpoint year", "wiki page", "confidence", "evidence"])
        for r in sorted(open_set, key=lambda r: (r["setting"], r["species"], r["title"])): w.writerow([r["title"], r["media"], r["group"], r["beats"], r["setting"], r["species"], r["era"], r["mid"], r["page"], r["conf"], r["evidence"]])
    resolved = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    nb = lambda r: len(r["beats"].split("; "))
    L = ["# Story-level broad-class pass v1 (read-only)", "",
         "Beats left unknown by the first pass: %d, in %d stories plus %d untitled beats (see broad_class_untitled_v1.csv)." % (len(unk), len(rows), len(untitled)), "",
         "Stories with a selected wiki page: %d; with no wiki page: %d (of which %d use a local story-text fallback)." % (sum(1 for r in rows if r["page"] and not r["page"].startswith("(text:")), sum(1 for r in rows if not r["page"] or r["page"].startswith("(text:")), sum(1 for r in rows if r["page"].startswith("(text:"))),
         "Stories fully resolved: %d (%d beats)." % (sum(1 for r in rows if resolved(r)), sum(nb(r) for r in rows if resolved(r))),
         "Setting known but species or era open: %d stories." % sum(1 for r in rows if r["setting"] in ("earth", "space") and not resolved(r)),
         "Mixed earth/space: %d stories. Still unknown setting: %d stories (%d beats)." % (sum(1 for r in rows if r["setting"] == "mixed"), sum(1 for r in rows if r["setting"] == "unknown"), sum(nb(r) for r in rows if r["setting"] == "unknown")), "",
         "## Result by setting / species / era (stories)", ""] + ["* %s / %s / %s: %d" % (k[0], k[1] or "-", k[2] or "-", v) for k, v in C.most_common()]
    L += ["", "## Unknown setting by media (stories)", ""] + ["* %s: %d" % (k, v) for k, v in collections.Counter(r["media"] for r in rows if r["setting"] == "unknown").most_common()]
    L += ["", "## Accuracy check (first method, wiki infobox and plot)", "",
          "Run against 330 stories that already had strong placement and a wiki page: setting agreed for 266 (81%), era (Earth only) for 121 of 141 (86%). Compared with the first-pass word rules, not a human ruling. Not re-run for the later sources below.", "",
          "## Sources, in the order used", "",
          "1. The Dude's rulings (`broad_class_rulings_v1.csv`).",
          "2. Tardis wiki dumps held locally: infobox setting, plot sections, and category tags (set in a place, year, century, far future, outside time and space). Plot years alone are not trusted for alien space.",
          "3. AHistory year (independent of the wiki); where sources disagree on era, the midpoint is used and the disagreement is written in the evidence column.",
          "4. Local story texts (anthology epubs, novels): low confidence; 3+ mentions of a year with matching places used by hand for a few.",
          "5. Doctor Who Magazine OCR text (`dwm_clues_v1.csv`): searched for each weak title; the OCR is column-interleaved and mostly adverts and listings, so only six strip guides and contents pages gave a usable clue (`broad_class_clues_v1.csv`).",
          "6. Adaptation links (`adaptation_links_v1.csv`): linked adaptations are listed in `adaptation_inheritance_proposed_v1.csv` as proposals only (a well-placed parent could give its adaptation a class); nothing is applied until Chas and The Dude agree.",
          "", "Source text is read in memory or from the private store and is never copied into the repo; only classifications, page titles, issue numbers and short evidence notes are recorded."]
    open(os.path.join(OUT, "broad_class_stories_summary_v1.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
