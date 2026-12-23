"""None sweep batch 10 follow-up (Eleventh Doctor), 23 Dec 2026.
Owner rulings applied: (19:47) wiki is better than placeholder; (20:28) a century is a valid range, and an unrecognised planet is not assumed alien (a planet has one class: human, alien, unknown, pocket universe or gallifrey; classed by the planets list in gazetteer_v1.csv / planet_clues_v1.csv, and left unclassed where the evidence is thin); (20:29) parallel universe is a valid band.
Reads the batch 10 decisions and evidence, re-decides only the held rows (placeholder places and interpolated dates that stayed none), writes docs/research/none_sweep_batch10_followup_decisions_v1.csv and appends corrections to beat_corrections_v1.csv.
Run from a clean worktree with GL_REPO=$PWD:  python3 -I docs/research/none_sweep_batch10_followup_v1.py [--write]"""
import csv, hashlib, json, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
TAG = 'none_sweep_batch10'
sys.path.insert(0, os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts'))
from gazetteer import place_earth
MONTHS = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
BEATS = {b['id']: b for b in json.load(open(os.path.join(ROOT, 'data', 'doctor_11.json'), encoding='utf-8'))['beats']}
GAZ = {r['place']: (int(r['band']), float(r['y']), r['basis']) for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8'))}
PLACEHOLDER = re.compile(r'^Unknown location|\(inferred|typical placement', re.I)
PARALLEL = re.compile(r'parallel (universe|earth|world)|alternate (universe|earth|world|reality)|alternative (universe|earth|world)|mirror universe|pete.s world', re.I)
EXTRA_EARTH = {'iceland': (64.9, -18.6, 'europe'), 'switzerland': (46.8, 8.2, 'europe'), 'australia': (-25.0, 134.0, 'world'), 'las vegas': (36.17, -115.14, 'world'), 'hong kong': (22.3, 114.17, 'world'), 'arizona': (34.3, -111.7, 'world'), 'new zealand': (-41.0, 174.0, 'world'), 'los angeles': (34.05, -118.24, 'world'), 'france': (46.6, 2.5, 'europe'), 'denmark': (56.0, 10.0, 'europe'), 'germany': (51.0, 10.0, 'europe'), 'birmingham': (52.48, -1.9, 'england'), 'leadworth': (51.5, -1.5, 'england'), 'utah': (39.3, -111.6, 'world'), 'lake silencio': (37.1, -109.6, 'world')}

# Plainly-Earth places named in the wiki setting field, read from the setting text already fetched (evidence CSV): (location text, lat, lon, region). They are real places on Earth, so their band comes from the Earth gazetteer rules, not from the planets list.
MANUAL = {
 'CM07-0020': ('Blue Boar Services, M1, England', 52.2, -1.1, 'england'), 'V2-ELEVEN-0027': ('The Horse & Jockey, Leadworth, England', 51.5, -1.5, 'england'),
 'CM07-0045': ('Birmingham, England', 52.48, -1.9, 'england'), 'CM07-0056': ('Edinburgh, Scotland', 55.95, -3.19, 'uk'), 'CM07-0060': ('North Sea', 56.0, 3.0, 'europe'),
 'CM09-0014': ('Whitechapel & Scotland Yard, London, England', 51.515, -0.07, 'london'), 'CM07-0065': ('Skelsdale Nuclear Power Station, England', 54.0, -1.5, 'england'),
 'P31-0522': ('Memphis, Tennessee, USA', 35.15, -90.05, 'world'), 'P31-0522/r184Elev': ('Memphis, Tennessee, USA', 35.15, -90.05, 'world'),
 'CM07-0088': ('Leadworth, England', 51.5, -1.5, 'england'), 'CM07-0099': ('Bodleian Library, Oxford, England', 51.754, -1.254, 'england'),
 'GL01-0041': ('Barry Island, Wales', 51.39, -3.27, 'uk'), 'V2-ELEVEN-0351': ('Hampshire, England', 51.06, -1.31, 'england'),
 'P31-0372': ('International Date Line, Pacific Ocean', 0.0, 180.0, 'world'), 'P31-0372/r380Elev': ('International Date Line, Pacific Ocean', 0.0, 180.0, 'world'),
 'row1086': ('Salem Village, Massachusetts, USA', 42.57, -70.93, 'world'), 'row1069': ('Hythe Prison, London, England', 51.5, -0.1, 'london'),
 'CM07-0155': ('Britain', 54.0, -2.0, 'uk'), 'P31-1808': ('Verbier Museum of the Impossible, Verbier, Switzerland', 46.1, 7.23, 'europe'),
 'CM23-0013': ('Parliament Hill, London, England', 51.56, -0.15, 'london'), 'P31-1698': ('Madame Tussauds, London, England', 51.523, -0.155, 'london'),
 'P47-0013': ('United Kingdom', 54.0, -2.0, 'uk'), 'CM07-0118': ('Himbleton, Worcestershire, England', 52.2, -2.1, 'england'),
 'V2-ELEVEN-0126': ('Sutton Mallet, Somerset, England', 51.1, -2.9, 'england'),
}
GENERIC_EARTH = {'CM07-0057', 'CM07-0053'}   # setting is only "Earth" (various times and places / post solar flares)

def frac_hash(name, lo=0.1, hi=0.84):
    h = int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF
    return round(lo + h * (hi - lo), 2)
def norm(s): return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()

def clean_place(setting):
    t = re.sub(r"\{\{il\|(.*?)\}\}", lambda m: '; '.join(m.group(1).split('|')), setting or '').replace("''", '').replace('"', '')
    out = []
    for part in re.split(r'[;]|,\s|\sand\s|\s&\s', t):
        q = part.strip()
        if not q: continue
        if re.search(r'\d', q) or re.search(MONTHS, q) or re.search(r'(century|\bBC\b|far future|distant past|various times|the \d|\bearly\b|\blate\b|\bmid\b|Middle Ages|Victorian|christmas|halloween)', q, re.I): continue
        out.append(q)
    return out

def one_place(q):
    """One name -> (band, y, basis, kind) or None.  The class of a planet comes from the planets list through the gazetteer; a name in neither list is not classed."""
    k = re.sub(r'^the ', '', q.lower())
    if k in ("doctor's tardis", 'tardis'): return (-3, -3.0, 'the TARDIS (Vortex and dimensions band, as the other inside-the-TARDIS beats)', 'tardis')
    if k == 'anglica': return (11, round(11 + frac_hash('anglica'), 2), 'owner ruling (The Dude, 23 Dec 2026 20:50): Anglica sounds human (close to Anglican); class human, band 11', 'owner')
    if k in GAZ: b, y, basis = GAZ[k]; return (b, y, 'gazetteer: ' + basis, 'gazetteer')
    if k in EXTRA_EARTH:
        la, lo, reg = EXTRA_EARTH[k]; b, y, basis = place_earth(q, la, lo, reg); return (b, y, basis, 'earth')
    return None

def resolve_place(rows, title, bid=''):
    if bid in MANUAL:
        loc, la, lo, reg = MANUAL[bid]; b, y, basis = place_earth(loc, la, lo, reg)
        return (loc, y, 'the wiki setting names %s, a real place on Earth (%s)' % (loc, basis), None)
    if bid in GENERIC_EARTH: return ('Earth \u2014 place not named in the wiki setting field', 6.5, 'the wiki names only Earth: global Earth band 6', None)
    have = [r for r in rows if (r['setting note'] or '').strip()]
    txt = ' '.join((r['setting note'] or '') for r in have)
    if PARALLEL.search(txt):
        parts = clean_place(have[0]['setting note'])
        parts = [p for p in parts if not PARALLEL.search(p)]
        loc = 'Parallel Earth \u2014 ' + (', '.join(parts[:3]) if parts else 'alternate universe setting')
        return (loc, round(-1 - frac_hash(norm(title) + ' parallel', 0.05, 0.85), 2), 'a parallel universe or Earth setting: band -1 (parallel Earths), as the other parallel-Earth beats', None)
    cleaned = {tuple(clean_place(r['setting note'])) for r in have}
    parts = list(next(iter(cleaned))) if len(cleaned) == 1 else None
    if parts is None:
        merged = []
        for c in cleaned:
            for p in c:
                if norm(p) not in {norm(x) for x in merged}: merged.append(p)
        parts = merged
    if not parts: return (None, None, None, 'the setting names no place')
    if any(q.lower() in ('earth',) for q in parts) and len(parts) == 1:
        return ('Earth \u2014 place not named in the wiki setting field', 6.5, 'the wiki names only Earth: global Earth band 6', None)
    hits = []
    for q in parts:
        h = one_place(q)
        if h is None: return (None, None, None, 'class unknown: "%s" is not in the planets list or the gazetteer, so it is not classed (not assumed alien)' % q)
        hits.append((q, h))
    bands = {h[1][0] // 1 for h in hits}
    if len(bands) > 1: return (None, None, None, 'several places in different bands (%s)' % ', '.join(q for q, _ in hits))
    q, h = hits[0]
    loc = ', '.join(q for q, _ in hits)
    return (loc, h[1], 'wiki setting names %s (%s)' % (loc, h[2]), None)

def spans(s): return [tuple(int(x) for x in p.split('-')) for p in (s or '').split(';') if p and '-' in p and p.count('-') == 1]

def resolve_date(rows):
    have = [r for r in rows if (r['setting note'] or '').strip()]
    ys = {int(y) for r in have for y in r['years stated'].split(';') if y}
    sp = {s for r in have for s in spans(r['year ranges stated'])} | {s for r in have for s in spans(r['century ranges stated'])}
    sp = {s for s in sp if s[0] < s[1]}
    rawsp = {s for r in have for s in spans(r['year ranges stated'])} | {s for r in have for s in spans(r['century ranges stated'])}
    if len(clean_place(' ; '.join(r['setting note'] for r in have[:1]))) > 2: return None   # several settings: not a story-level range
    if not ys and len(rawsp) == 1 and len(sp) == 1:
        a, c = next(iter(sp))
        if c - a in (9, 99): return (a, c, 'the setting gives the %s %d to %d' % ('century' if c - a == 99 else 'decade', a, c))
    return None

def decisions():
    ev = {}
    for r in csv.DictReader(open(R + TAG + '_evidence_v1.csv', encoding='utf-8')): ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    dec = list(csv.DictReader(open(R + TAG + '_decisions_v1.csv', encoding='utf-8')))
    out = []
    for d in dec:
        b = BEATS.get(d['beat id'])
        if not b or d['rating'] != 'none' or b['id'].startswith('GL-'): continue
        rows = ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), b['v2'].get('media') or ''), [])
        field = d['field']
        if b['v2'].get('parked'):   # parked by the owner (River Song spin-off bearings, 16 Dec 2026): his ruling stands until he lifts it
            out.append((b, field, None, None, None, 'parked by the owner (River Song: no sourced date): left for his ruling', rows)); continue
        if field == 'place' and PLACEHOLDER.search(b.get('location') or '') and 'planet, ship' in d['finding']:
            loc, y, why, q = resolve_place(rows, b['title'], b['id'])
            out.append((b, 'place', loc, y, why, q, rows))
        if field == 'date' and 'gives a range' in d['finding'] or (field == 'date' and 'several years or a range' in d['finding']):
            r = resolve_date(rows)
            out.append((b, 'date', r, None, None, None if r else 'several years, ranges or settings', rows))
    return out

RULE = 'owner rulings (The Dude, 23 Dec 2026): 19:47 wiki is better than placeholder; 20:28 a century is a valid range and an unrecognised planet is not assumed alien; 20:29 parallel universe is a valid band'
LOOKED = '23 Dec 2026'

def build():
    out = decisions(); rows = []; corr = []
    for b, field, a, y, why, q, ev in out:
        srcs = ' and '.join(sorted({'Tardis Wiki (local dump)' if r['source'].startswith('Tardis') else 'TARDIS.wiki' for r in ev if (r['setting note'] or '').strip()})) or 'Tardis Wiki and TARDIS.wiki'
        setting = ' | '.join(dict.fromkeys(r['setting note'][:90] for r in ev if r['setting note']))[:160].replace('"', "'")
        reason = 'Follow-up to none sweep batch 10, Eleventh Doctor (%s)' % RULE
        if field == 'place':
            k = 'v2.placeRating'; stored = (b.get('location') or '')[:90]
            if a:
                loc = a
                corr += [[b['id'], 'v2.locationBeforeCorrection', json.dumps(b.get('location')), reason], [b['id'], 'location', json.dumps(loc), reason]]
                if not (loc.startswith("The Doctor's TARDIS")): corr += [[b['id'], 'y', json.dumps(float(y)), reason]]
                corr += [[b['id'], 'v2.locationSource', json.dumps('%s infobox setting, read 23 Dec 2026 (none sweep batch 10 follow-up)' % srcs), reason], [b['id'], k, json.dumps('low'), reason],
                         [b['id'], k + 'Review', json.dumps('%s: looked at %s (rated low, one source family); %s; the wiki is better than a placeholder (The Dude, 19:47), so the page replaces the placeholder place and the earlier wording is kept in v2.locationBeforeCorrection; spatial band from the planets list / gazetteer, not assumed. Step: sweep (follow-up).' % (LOOKED, srcs, why)), reason]]
                rows.append([b['id'], b['title'], 'place', stored, 'p', 'low', srcs, why, '%s | y %s' % (loc, y)])
            else:
                note = '%s: looked at %s (rated none); the page gives "%s" for the setting; %s; the stored placeholder was not changed. Step: sweep (follow-up, still open).' % (LOOKED, srcs, setting[:110], q)
                rows.append([b['id'], b['title'], 'place', stored, 'c', 'none', srcs, q, ''])
        else:
            k = 'v2.dateRating'; stored = (b.get('yearLabel') or '')[:90]
            if a:
                lo, hi, why2 = a; mid = (lo + hi) / 2
                lab = '%d to %d (midpoint)' % (lo, hi)
                corr += [[b['id'], 'v2.yearBeforeCorrection', json.dumps(b.get('yearLabel')), reason], [b['id'], 'v2.yearFrom', json.dumps(lo), reason], [b['id'], 'v2.yearTo', json.dumps(hi), reason], [b['id'], 'v2.datePrecision', json.dumps('range'), reason],
                         [b['id'], 'year', json.dumps(mid), reason], [b['id'], 'yearLabel', json.dumps(lab), reason], [b['id'], 'dateConfidence', json.dumps('low'), reason], [b['id'], 'v2.dateStatus', json.dumps('researched: two wikis' if ' and ' in srcs else 'researched: one wiki page'), reason],
                         [b['id'], 'v2.dateSource', json.dumps('%s infobox setting, read 23 Dec 2026 (none sweep batch 10 follow-up)' % srcs), reason], [b['id'], k, json.dumps('low'), reason],
                         [b['id'], k + 'Review', json.dumps('%s: looked at %s (rated low, one source family); %s; a century or decade is a valid range (The Dude, 20:28) and the wiki is better than a placeholder (19:47), so the page replaces the interpolated year as a range plotted at the midpoint %s, earlier label kept in v2.yearBeforeCorrection. Step: sweep (follow-up).' % (LOOKED, srcs, why2, mid)), reason]]
                rows.append([b['id'], b['title'], 'date', stored, 'e', 'low', srcs, why2, '%d to %d | year %s' % (lo, hi, mid)])
            else:
                note = '%s: looked at %s (rated none); the page gives "%s" for the setting; %s; the stored date was not changed. Step: sweep (follow-up, still open).' % (LOOKED, srcs, setting[:110], q)
                rows.append([b['id'], b['title'], 'date', stored, 'c', 'none', srcs, q, ''])
    return rows, corr

if __name__ == '__main__':
    rows, corr = build(); import collections
    print(dict(collections.Counter((r[2], r[4]) for r in rows)))
    if '--write' in sys.argv:
        with open(R + TAG + '_followup_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'field', 'stored value (unchanged unless outcome p or e)', 'outcome (p place replaced, e range replaced, c still open)', 'rating', 'source family', 'finding', 'new value']); w.writerows(rows)
        with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
        print(len(corr), 'correction rows appended')
