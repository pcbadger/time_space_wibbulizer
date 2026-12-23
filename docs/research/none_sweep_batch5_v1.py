"""None sweep batch 5: the Sixth Doctor (The Dude, 23 Dec 2026: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats of data/doctor_06.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note (the none was migrated from the legacy "inferred" confidence and never looked at). 223 beats on main (ae7486f).
One lookup per story, shared by date and place, in BOTH wikis: the Tardis Wiki local dump (/tmp/p6_wiki.pkl, built from the dumps in private_text_sources) and TARDIS.wiki (MediaWiki API read 23 Dec 2026; compact result kept in none_sweep_batch5_tardiswiki_raw_v1.json: page title, setting field, first sentence only). The two wikis are one source family (medium is the ceiling).
Outcomes per field, using the rules of the earlier batches (decide_date / decide_place of unrated_batch6_sixth_v1.py):
 a) a source gives or supports the stored value: rated low or medium, with a review note naming the sources;
 b) a source disagrees (a different year, or a place our wording does not match): the stored value is NOT changed, the rating stays none, the review note records the contradiction, and the beat goes on the questions list;
 c) looked and found nothing (no year, no place, no page, only a summary): the rating stays none, and the review note now says "looked at ... (rated none)", so none means looked;
 d) a multi-setting page or an inconclusive reading: kept none, noted, and on the questions list when a human reading would help.
Writes none_sweep_batch5_decisions_v1.csv, none_sweep_batch5_evidence_v1.csv and the correction rows (v2.dateRating, v2.placeRating and their review notes). Run from a clean worktree: GL_REPO=$PWD python3 -I docs/research/none_sweep_batch5_v1.py"""
import csv, importlib.util, json, math, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
spec = importlib.util.spec_from_file_location('b6', R + 'unrated_batch6_sixth_v1.py'); B6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B6)
FILES = ['doctor_06']
LOOKED = '23 Dec 2026'
REASON = 'None sweep batch 5, Sixth Doctor (The Dude, 23 Dec 2026): '
KEY = {'date': 'dateRating', 'place': 'placeRating'}
SIG = {'Audio': 'audio story', 'Short story': 'short story', 'Prose': 'novel', 'Comic': 'comic story', 'TV': 'TV story'}

def norm(s): return B6.norm(s)
def parse_years(s):
    ys, rg, cen = set(), [], []
    t = s or ''
    bce = bool(re.search(r'\b(BCE|BC|B\.C\.)', t))
    for a, b in re.findall(r'(?<![\d,])(\d{3,4})\s*[-\u2013\u2014]\s*(\d{2,4})(?![\d,])', t):
        a = int(a); b = int(b) if len(b) > 2 else int(str(a)[:2] + b)
        if b > a: rg.append((-b if bce else a, -a if bce else b))
    for m in re.findall(r'(?<![\d,.])(\d{3,4})(?![\d,]|s)', t):
        ys.add(-int(m) if bce else int(m))
    for n in re.findall(r'(\d+)(?:st|nd|rd|th)\s+century', t, re.I):
        n = int(n); cen.append((-(n * 100), -((n - 1) * 100 + 1)) if bce else ((n - 1) * 100 + 1, n * 100))
    for dcd in re.findall(r'(?<!\d)(\d{3})0s', t): rg.append((int(dcd) * 10, int(dcd) * 10 + 9))
    return ys, rg, cen
def span_s(l): return ';'.join('%d-%d' % x for x in l)
def ev_row(story, medium, source, page, setting):
    ys, rg, cen = parse_years(setting)
    return {'story': story, 'medium': medium, 'source': source, 'page': page, 'setting note': setting, 'years stated': ';'.join(str(y) for y in sorted(ys)), 'year ranges stated': span_s(rg), 'century ranges stated': span_s(cen), 'places stated': '', 'years approximate': ''}

def mclass(m):
    m = (m or '').lower()
    if m in ('audio', 'big finish', 'audio story'): return 'audio'
    if m in ('tv', 'tv story', 'television'): return 'tv'
    if m.startswith('comic'): return 'comic'
    if m in ('novel', 'prose', 'short story', 'novelisation', 'novella', 'annual', 'lit story'): return 'prose'
    if 'game' in m: return 'game'
    return m or '?'

def beats():
    return json.load(open(os.path.join(ROOT, 'data', 'doctor_06.json'), encoding='utf-8'))['beats']
def cohort(bs=None):
    bs = bs or beats(); out = []
    for b in bs:
        v = b['v2']
        if (v.get('dateRating') == 'none' and not v.get('dateRatingReview')) or (v.get('placeRating') == 'none' and not v.get('placeRatingReview')): out.append(b)
    return out

_W = None
def dump_pages():
    global _W
    if _W is None:
        import pickle
        sys.path.insert(0, os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts'))
        from p2_pool import nk
        W = pickle.load(open('/tmp/p6_wiki.pkl', 'rb')); PG = collections.defaultdict(list)
        for t, p in W.items(): PG[nk(re.sub(r'\s*\(.*$', '', t))].append(p)
        _W = (PG, nk)
    return _W

def evidence(bs):
    PG, nk = dump_pages(); tw = {(r[0], r[1]): r for r in json.load(open(R + 'none_sweep_batch5_tardiswiki_raw_v1.json', encoding='utf-8'))}
    rows = {}; seen = set()
    for b in bs:
        t = re.sub(r'\s*[\[\(].*', '', b['title']); med = b['v2'].get('media') or ''; k = (t, med)
        if k in seen: continue
        seen.add(k); out = []
        c = [p for p in PG.get(nk(t), []) if mclass(p['medium']) == mclass(med) and (6 in p['doctors'] or not p['doctors'])] or [p for p in PG.get(nk(t), []) if mclass(p['medium']) == mclass(med)]
        if c:
            st = (c[0]['ib'].get('setting') or '').strip()
            out.append(ev_row(norm(t), med, 'Tardis Wiki (local dump)', c[0]['title'], st))
        x = tw.get((t, med)) or tw.get((b['title'], med))
        if x and x[2]:
            st = (x[4] or '').strip()
            if st.startswith('|'): st = ''
            out.append(ev_row(norm(t), med, 'TARDIS.wiki', x[2], st))
        rows[(norm(t), med)] = out
    return rows

GAZ = None
def gazetteer():
    global GAZ
    if GAZ is None: GAZ = {r['place']: (int(r['band']), float(r['y'])) for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8'))}
    return GAZ
MONTHS = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
def clean_place(setting):
    t = setting or ''
    t = re.sub(r"\{\{il\|(.*?)\}\}", lambda m: '; '.join(m.group(1).split('|')), t)
    t = t.replace("''", '').replace('"', '')
    outp = []
    for part in re.split(r'[;]|,\s|\sand\s|\s&\s', t):
        q = part.strip()
        if not q: continue
        if re.search(r'\d', q) or re.search(MONTHS, q) or re.search(r'(century|\bBC\b|far future|distant past|various times|the \d|\bearly\b|\blate\b|\bmid\b|Middle Ages|Victorian)', q, re.I): continue
        outp.append(q)
    return outp
import hashlib
sys.path.insert(0, os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts'))
EXTRA_EARTH = {'iceland': (64.9, -18.6, 'europe'), 'switzerland': (46.8, 8.2, 'europe'), 'australia': (-25.0, 134.0, 'world'), 'las vegas': (36.17, -115.14, 'world'), 'hong kong': (22.3, 114.17, 'world'), 'arizona': (34.3, -111.7, 'world'),
               'tenochtitlan': (19.43, -99.13, 'world'), 'samsø': (55.87, 10.6, 'europe'), 'carcassonne': (43.21, 2.35, 'europe'), 'mortlake': (51.47, -0.27, 'london'), 'new zealand': (-41.0, 174.0, 'world'), 'grand canyon': (36.1, -112.1, 'world'),
               'irish sea': (53.5, -5.0, 'uk'), 'north devon': (51.05, -4.0, 'england'), 'los angeles': (34.05, -118.24, 'world'), 'france': (46.6, 2.5, 'europe'), 'denmark': (56.0, 10.0, 'europe'), 'germany': (51.0, 10.0, 'europe'), 'united states of america': (39.8, -98.6, 'world'), 'usa': (39.8, -98.6, 'world'), 'california': (36.8, -119.4, 'world')}
GENERIC = re.compile(r'\b(planet|station|prison|ship|space|base|fairground|house|school|college|bed|city|museum|cruiser|asteroid|world|foundation|institute|archipelago|republic|vault|matrix|toyroom|arcade|gardens|camp|skull|unnamed|mobile|transmission|freefall|waxworks|forest|institution|laboratory|colony|moon|ruins|heaven|sheol)\b', re.I)
def frac_hash(name, lo=0.1, hi=0.84):
    h = int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF
    return round(lo + h * (hi - lo), 2)
TARDIS_TOKENS = {"doctor's tardis", 'tardis', 'space-time visualiser', 'space-time visualizer'}
HUMAN_EVID = re.compile(r'colonists?\b|human colony|colonised by humans|earth colony|human settlers|human settlement|settled by humans', re.I)
def story_text(b):
    """Text of the story's Tardis Wiki dump page (read in code only; never printed or committed)."""
    PG, nk = dump_pages(); t = re.sub(r'\s*[\[\(].*', '', b['title']); med = b['v2'].get('media') or ''
    c = [p for p in PG.get(nk(t), []) if mclass(p['medium']) == mclass(med) and (6 in p['doctors'] or not p['doctors'])] or [p for p in PG.get(nk(t), []) if mclass(p['medium']) == mclass(med)]
    if not c: return []
    return [str(x[1]) for x in c[0].get('paras', [])] + [str(c[0].get('blurb', ''))]
def classify_extra(q, b=None):
    """A single clear name not in the gazetteer -> (band, y, basis) or None. The Dude, 23 Dec 2026 20:28: a world we do not recognise is NOT assumed alien. A name that is not in the planets list or the wiki planet clues is classed only on the guide's evidence rules (human: the story page says the people are human colonists); otherwise it stays unclassified (None)."""
    k = re.sub(r'^the ', '', q.lower())
    if k in TARDIS_TOKENS: return (-3, -3.0, 'the TARDIS (Vortex band, as the other inside-the-TARDIS beats)')
    if k == 'earth': return (6, 6.5, 'Earth with no place named: band 6 (Global Earth), middle of the band')
    if re.search(r'parallel (universe|earth|world)|alternate (universe|earth)', q, re.I): return (-1, round(-1 - frac_hash(k), 2), 'parallel Earth: band -1 (build guide 3.2.1), name-hash fraction')
    if k in EXTRA_EARTH:
        from gazetteer import place_earth
        la, lo, reg = EXTRA_EARTH[k]; bb, y, basis = place_earth(q, la, lo, reg); return (bb, y, basis)
    if GENERIC.search(q) or re.search(r'\d', q) or len(q.split()) > 3 or q.lower().startswith(('earth', 'london')): return None
    if b is not None and re.search(r'\b(planet|world|colony|moon|settlement|asteroid)\b', ' '.join(x for x in story_text(b) if q.lower() in x.lower()), re.I) and any(q.lower() in x.lower() and HUMAN_EVID.search(x) and re.search(r'\bhumans?\b|\bEarth\b', x) for x in story_text(b)): return (11, round(11 + frac_hash(k), 2), 'class human: the story page describes human colonists (guide evidence rule 1), band 11, name-hash fraction')
    return None
def is_placeholder_place(b): return (b.get('location') or '').lower().startswith('unknown location (inferred')
def is_placeholder_date(b): return b['v2'].get('dateStatus') in ('interpolated', 'inferred') or '(inferred, not a story date)' in (b.get('yearLabel') or '')
def place_override(b, rows):
    """-> (location, y, rating, why) or (None, ...) with a reason; only for a placeholder place and a clear gazetteer match."""
    have = [r for r in rows if (r['setting note'] or '').strip()]
    if not have: return None, 'no setting', None
    parts = clean_place(have[0]['setting note'])
    if not parts: return None, 'the setting gives no named place (%s)' % have[0]['setting note'][:60], None
    G = gazetteer(); hits = []; extra = None
    for q in parts:
        k = re.sub(r'^the ', '', q.lower())
        if k in G: hits.append((q, G[k]))
        elif q.lower() in G: hits.append((q, G[q.lower()]))
    multi_raw = bool(re.search(r'\band\b|&|;', have[0]['setting note']))
    if not hits and len(parts) == 1:
        extra = classify_extra(parts[0], b)
    elif not hits and parts and all(re.sub(r'^the ', '', q.lower()) in TARDIS_TOKENS for q in parts):
        extra = classify_extra(parts[0], b)
    elif not hits and len(parts) == 2 and not multi_raw:   # a sub-location followed by a parent place in the EXTRA_EARTH list
        e2 = classify_extra(parts[1], b) if re.sub(r'^the ', '', parts[1].lower()) in EXTRA_EARTH else None
        if e2: extra = e2
    if extra:
        loc = ', '.join(parts[:2])
        if loc.lower() == 'earth': loc = 'Earth \u2014 place not named in the wiki setting field'
        return (loc, extra[1], 'low', 'wiki setting names %s (%s)' % (loc, extra[2])), None, None
    if not hits: return None, 'wiki names %s: not one clear named place, so its band and y need a ruling' % ', '.join(parts[:4]), ', '.join(parts[:4])
    ok = len(hits) == len(parts) or (len(parts) == 2 and len(hits) == 1 and hits[0][0] == parts[1])   # every named place is in the gazetteer, or a sub-location followed by its parent place
    if not ok or len({h[1][0] for h in hits}) > 1 or any(q.lower() in ('earth', 'the big bang', 'post-war universe') for q in parts): return None, 'wiki names several or mixed places (%s), so the band needs a ruling' % ', '.join(parts[:4]), ', '.join(parts[:4])
    loc = ', '.join(parts[:4]); y = hits[0][1][1]
    both = len({r['source'] for r in have}) > 1 and len({tuple(clean_place(r['setting note'])) for r in have}) == 1
    return (loc, y, 'low', 'wiki setting names %s (gazetteer band %d)' % (loc, hits[0][1][0])), None, None
def date_override(b, rows):
    """-> ((year, label, from, to, rating, why), None) or (None, reason)."""
    have = [r for r in rows if (r['setting note'] or '').strip()]
    if not have: return None, 'no setting'
    ys, rg, cen = set(), set(), set()
    for r in have:
        ys |= {int(y) for y in r['years stated'].split(';') if y}; rg |= set(B6.spans(r['year ranges stated'])); cen |= set(B6.spans(r['century ranges stated']))
    both = len({r['source'] for r in have}) > 1
    if len(ys) == 1 and not rg and not cen and not re.search(r'\band\b|\bto\b', have[0]['setting note']):
        y = next(iter(ys)); lab = ('%d BCE' % -y if y < 0 else '%d CE' % y) + ' (%s, story-level)' % ('Tardis Wiki and TARDIS.wiki' if both else have[0]['source'])
        return (float(y), lab, None, None, 'low', 'wiki setting gives %d' % y), None
    if not ys and (len(rg) + len(cen)) == 1:
        a, c = next(iter(rg or cen)); lab = '%d to %d (%s, story-level range)' % (a, c, 'Tardis Wiki and TARDIS.wiki' if both else have[0]['source'])
        return ((a + c) / 2, lab, a, c, 'low', 'wiki setting gives the range %d to %d' % (a, c)), None
    if ys or rg or cen: return None, 'wiki gives several years or ranges (%s)' % ', '.join(str(y) for y in sorted(ys))
    return None, 'wiki gives no year'

OVR = {}
def run():
    OVR.clear(); bs = beats(); co = cohort(bs); EV = evidence(co); out = []
    SIBS = bs
    for b in co:
        t = re.sub(r'\s*[\[\(].*', '', b['title']); med = b['v2'].get('media') or ''; rows = EV.get((norm(t), med), [])
        have = [r for r in rows if (r['setting note'] or '').strip()]
        for field, fnc in (('date', B6.decide_date), ('place', B6.decide_place)):
            key = KEY[field]
            if not (b['v2'].get(key) == 'none' and not b['v2'].get(key + 'Review')): continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-'): out.append([b['id'], b['title'], med, field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; no correction route for a review note', 'skipped: synthetic beat', 'none']); continue
            pages = ' | '.join(r['page'] for r in rows)
            if not rows: out.append([b['id'], b['title'], med, field, stored[:90], '', 'Tardis Wiki (local dump) and TARDIS.wiki', '', 'no page of the same medium in the dump, and none found on TARDIS.wiki by title or search', '', 'none']); continue
            if not have: out.append([b['id'], b['title'], med, field, stored[:90], '', ' and '.join(sorted({r['source'] for r in rows})), pages, '%s has an empty setting field, so there is no %s to compare' % (pages, field), '', 'none']); continue
            rating, src, why, flag = fnc(b, have)
            if rating in (None, 'none') and field == 'date' and is_placeholder_date(b):   # rule 1: a placeholder date is overridden by one clear source
                ov, why2 = date_override(b, have)
                if ov:
                    OVR[(b['id'], field)] = ov; out.append([b['id'], b['title'], med, field, stored[:90], ov[4], ' and '.join(sorted({r['source'] for r in have})), pages, 'rule 1 (placeholder date overridden by the wiki): ' + ov[5] + '; was ' + stored[:60], '', 'sweep (rule 1)']); continue
            if rating in (None, 'none') and field == 'place' and is_placeholder_place(b):
                ov, why2, sugg = place_override(b, have)
                if ov:
                    OVR[(b['id'], field)] = ov; out.append([b['id'], b['title'], med, field, stored[:90], ov[2], ' and '.join(sorted({r['source'] for r in have})), pages, 'rule 1 (placeholder place overridden by the wiki): ' + ov[3] + '; y %.2f from the gazetteer' % ov[1], '', 'sweep (rule 1)']); continue
                if sugg: out.append([b['id'], b['title'], med, field, stored[:90], '', src, pages, why2 + '; suggested wording: ' + sugg, 'question: place needs a ruling', 'none']); continue
            if rating is None:
                # inconclusive: multi-setting, summary only, or a place our wording does not match
                fl = 'place not matched' if 'does not match' in why else flag.replace('skipped: ', '')
                out.append([b['id'], b['title'], med, field, stored[:90], '', src, pages, why, 'question: ' + fl, 'none']); continue
            if field == 'date' and rating == 'none' and ' not ' in str(why):   # a sibling beat of the same story carries the year the page gives: multi-setting, not a conflict
                py = {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', str(why).split(' not ')[0])}
                if any(o is not b and norm(o['title']) == norm(b['title']) and py & {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', o.get('yearLabel') or '')} for o in SIBS):
                    out.append([b['id'], b['title'], med, field, stored[:90], '', src, pages, why + '; another beat of this story carries the year the page gives, so this is a multi-setting story', 'question: multi-setting page', 'none']); continue
            out.append([b['id'], b['title'], med, field, stored[:90], rating, src, pages, why, flag, 'sweep' if rating in ('low', 'medium') else 'none'])
    return out, EV

def note_for(rating, src, why, flag, pages):
    srcs = src
    if rating in ('low', 'medium'): return '%s: looked at %s (%s); %s; the stored value was not changed. Step: sweep (none sweep, The Dude 23 Dec 2026).' % (LOOKED, srcs, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated low', why)
    if flag == 'wiki disagrees': return '%s: looked at %s (rated none); the source disagrees: %s; the stored value was not changed. Flagged: listed on the owner questions list.' % (LOOKED, srcs, why)
    return '%s: looked at %s (rated none): %s; the stored value was not changed.' % (LOOKED, srcs, why)

def apply(out):
    corr = []; BEATS = {b['id']: b for b in beats()}
    for bid, title, med, field, stored, rating, src, pages, why, flag, step in out:
        if flag == 'skipped: synthetic beat': continue
        k = 'v2.' + KEY[field]
        r = rating or 'none'
        note = note_for(r, src or 'Tardis Wiki (local dump) and TARDIS.wiki', why, flag, pages)
        if flag.startswith('question'): note = '%s: looked at %s (rated none): %s; the stored value was not changed. Flagged: listed on the owner questions list.' % (LOOKED, src or 'Tardis Wiki (local dump) and TARDIS.wiki', why)
        reason = REASON + why
        if (bid, field) in OVR:
            ov = OVR[(bid, field)]; bb = BEATS[bid]; rs = 'None sweep batch 5 rule 1 (Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder): ' + why
            if field == 'date':
                corr += [[bid, 'year', repr(ov[0]), rs], [bid, 'yearLabel', json.dumps(ov[1]), rs], [bid, 'v2.yearBeforeCorrection', json.dumps(bb['yearLabel']), rs], [bid, 'v2.dateStatus', json.dumps('sourced: wiki setting, story-level (not scene-verified)'), rs], [bid, 'v2.dateSource', json.dumps('Tardis Wiki and TARDIS.wiki setting field, story-level, read 23 Dec 2026; earlier source %s kept in v2.dateBeforeCorrection' % bb['v2'].get('dateSource')), rs], [bid, 'v2.dateBeforeCorrection', json.dumps('%s %s (%s)' % (bb['year'], bb['yearLabel'], bb['v2'].get('dateSource'))), rs]]
                if ov[2] is not None: corr += [[bid, 'v2.yearFrom', str(ov[2]), rs], [bid, 'v2.yearTo', str(ov[3]), rs], [bid, 'v2.datePrecision', json.dumps('range'), rs]]
            else:
                corr += [[bid, 'location', json.dumps(ov[0]), rs], [bid, 'y', repr(ov[1]), rs], [bid, 'v2.locationBeforeCorrection', json.dumps(bb['location']), rs], [bid, 'v2.locationStatus', json.dumps('sourced: wiki setting, story-level (not scene-verified)'), rs], [bid, 'v2.locationSource', json.dumps('Tardis Wiki and TARDIS.wiki setting field, story-level, read 23 Dec 2026; earlier source %s kept in v2.locationBeforeCorrection' % bb['v2'].get('locationSource')), rs]]
            note = '%s: looked at %s (rated %s); %s; replaces the placeholder (%s), which is kept in the before-correction field. Step: sweep (rule 1, none sweep).' % (LOOKED, src, rating, why, stored)
        if rating: corr.append([bid, k, json.dumps(rating), reason])
        corr.append([bid, k + 'Review', json.dumps(note), reason])
    return corr

if __name__ == '__main__':
    out, EV = run()
    with open(R + 'none_sweep_batch5_evidence_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['story', 'medium', 'source', 'page', 'setting note', 'years stated', 'year ranges stated', 'century ranges stated', 'places stated', 'years approximate'])
        for rows in EV.values():
            for r in rows: w.writerow([r[k] for k in ['story', 'medium', 'source', 'page', 'setting note', 'years stated', 'year ranges stated', 'century ranges stated', 'places stated', 'years approximate']])
    with open(R + 'none_sweep_batch5_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows(out)
    corr = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    c = collections.Counter((r[3], r[5] or ('question' if r[9].startswith('question') else 'none looked')) for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())))
