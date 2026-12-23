"""None sweep batch 7, follow-up (The Dude, 23 Dec 2026): 19:47 "Wiki is better than placeholder"; 20:28 "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests."; 20:29 "Also parallel universe is a valid band".
Re-decides the fields batch 7 held as none (no misfile flags): (1) a century or decade range is a valid range; contiguous ranges merge into one; a single year in a parallel universe is still a year; (2) a named world is classed by the gazetteer (planets list type, wiki planet-page clue, E-Space), never assumed alien; a world with no class stays a question; (3) parallel/alternate universe settings take band -1, pocket universes -2, the Void and other dimensions -3 (build guide section 3.2.1 and rule 8).
Run from a clean worktree after none_sweep_batch7_v1.py: python3 -I docs/research/none_sweep_batch7_followup_v1.py"""
import csv, importlib.util, json, math, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
sys.path.insert(0, os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts'))
spec = importlib.util.spec_from_file_location('n7', R + 'none_sweep_batch7_v1.py'); N7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(N7)
import hashlib
def frac_hash(name, lo=0.1, hi=0.84):
    h = int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF
    return round(lo + h * (hi - lo), 2)
GAZ = {r['place']: (int(r['band']), float(r['y']), r['basis']) for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8'))}
EXTRA_EARTH = {'new york': (40.71, -74.0, 'world'), 'new york city': (40.71, -74.0, 'world'), 'melbourne': (-37.81, 144.96, 'world'), 'salzburg': (47.8, 13.04, 'europe'), 'verbier': (46.1, 7.23, 'europe'), 'asia minor': (39.0, 35.0, 'world'),
               'soho': (51.514, -0.134, 'london'), 'covent garden': (51.512, -0.123, 'london'), 'lambeth': (51.49, -0.12, 'london'), 'london': (51.51, -0.12, 'london'), 'milan': (45.46, 9.19, 'europe'), 'vienna': (48.21, 16.37, 'europe'), 'prague': (50.08, 14.42, 'europe'),
               'cornwall': (50.3, -4.9, 'england'), 'galway': (53.27, -9.05, 'uk'), 'ireland': (53.4, -8.0, 'uk'), 'australia': (-25.0, 134.0, 'world'), 'los angeles': (34.05, -118.24, 'world'), 'egypt': (26.8, 30.8, 'world')}
MONTHS = r'\b(January|February|March|April|May|June|July|August|September|October|November|December|Christmas|spring|summer|autumn|winter)\b'
UNIV = [(re.compile(r'parallel universe|alternate universe|alternative universe', re.I), -1, 'a parallel universe (band -1, parallel Earths; build guide 3.2.1 and rule 8)'),
        (re.compile(r"uncharted universe|Sontarans' universe", re.I), -2, 'a pocket universe (band -2; build guide 3.2.1 and rule 8)'),
        (re.compile(r'\bthe Void\b', re.I), -3, 'the Void, an other dimension (band -3, vortex and dimensions; build guide 3.2.1)')]
GENERIC = re.compile(r'\b(planet|station|prison|ship|space|base|fairground|house|school|college|bed|city|museum|cruiser|asteroid|world|foundation|institute|freighter|outpost|moon base|room|beach|home|castle|palace|ruins|bar|shop|hotel|suite|stately|research|council|TARDIS)\b', re.I)
def parts_of(note):
    t = (note or '').replace("''", '').replace('"', '')
    out = []
    for p in re.split(r'[;]|,\s', t):
        q = p.strip()
        if q: out.append(q)
    return out
def classify_part(q):
    k = re.sub(r'^the ', '', q.lower())
    if k in ("doctor's tardis", 'tardis', "the doctor's tardis"): return (-3, -3.0, 'the TARDIS (vortex band)')
    if k in GAZ: return GAZ[k]
    if q.lower() in GAZ: return GAZ[q.lower()]
    if k in EXTRA_EARTH:
        from gazetteer import place_earth
        la, lo, reg = EXTRA_EARTH[k]; return place_earth(q, la, lo, reg)
    return None
def decide_place2(b, rows):
    """-> (rating, source, why, applied dict or None)"""
    useful = [r for r in rows if (r['setting note'] or '').strip() and not N7.other_doctor(r)]
    src = ' and '.join(dict.fromkeys(r['source'] for r in useful))
    notesl = list(dict.fromkeys(r['setting note'] for r in useful))
    if not notesl: return None
    notes = ' | '.join(notesl)
    if len(notesl) > 1 and not all(n in notesl[0] or notesl[0] in n for n in notesl): return None
    note = max(notesl, key=len)
    ps = parts_of(note)
    marker = None
    for rx, band, basis in UNIV:
        if rx.search(note): marker = (band, basis); break
    if marker:
        band, basis = marker
        others = [p for p in ps if not any(rx.search(p) for rx, _, _ in UNIV)]
        if len(note.split(';')) > 1 and any(re.search(r'gallifrey', p, re.I) for p in ps): return None
        y = round(band - frac_hash(note, 0.1, 0.84), 2) if band < -1 else round(band - frac_hash(note, 0.1, 0.84), 2)
        loc = {-1: 'Parallel Earth \u2014 ', -2: 'Pocket universe \u2014 ', -3: 'Vortex and dimensions \u2014 '}[band] + note
        return ('low', src, 'the wiki setting gives "%s", which is %s; the stored place is an inferred placeholder, so the wiki place replaces it (owner rulings: wiki is better than placeholder; parallel universe is a valid band)' % (note, basis), dict(location=loc, y=y, note=note))
    parts = [p for p in ps if not re.search(r'\d', p) and not re.search(MONTHS, p, re.I) and not re.search(r'(century|\bBC\b|far future|early|late|mid|Victorian|era\b)', p, re.I)]
    if not parts: return None
    hits = []
    for q in parts:
        c = classify_part(q)
        if c is None: return None   # class unknown: kept as a question, never assumed alien
        hits.append((q, c))
    if len({h[1][0] for h in hits}) > 1: return None
    if re.search(r'\band\b|&', note) and len({h[0].lower() for h in hits}) > 1 and len({h[1][0] for h in hits}) > 1: return None
    q0, (band, y, basis) = hits[0]
    names = list(dict.fromkeys(h[0] for h in hits))
    loc = ', '.join(names[:3])
    if band == 6 and q0.lower() == 'earth': loc = 'Earth \u2014 place not named in the wiki setting field'
    return ('low', src, 'the wiki setting gives "%s", classed by the gazetteer as band %d (%s); the stored place is an inferred placeholder, so the wiki place replaces it (owner ruling: wiki is better than placeholder)' % (note, band, basis.split(':')[0]), dict(location=loc, y=y, note=note))
def decide_date2(b, rows, old):
    usable = [r for r in rows if not N7.other_doctor(r) and ((r['setting note'] or '') or r['places stated'] or r['years stated'])]
    if not usable: return None
    src, useful = N7.src_of(usable)
    Y, RG, CE, alt = N7.date_candidates(usable)
    spans = sorted(set(RG + CE))
    # contiguous ranges merge into one (decades 2180-2189 and 2190-2199; centuries 1901-2000 and 2001-2100)
    merged = []
    for a, c in spans:
        if merged and a <= merged[-1][1] + 1: merged[-1] = (merged[-1][0], max(merged[-1][1], c))
        else: merged.append((a, c))
    pages = ' | '.join(dict.fromkeys(r['page'] for r in rows))
    if len(Y) == 0 and len(merged) == 1:
        a, c = merged[0]
        return ('low', src, '%s states the range %d to %d (a century or decade range is a valid range, contiguous ranges merged); the interpolation is replaced by the range, plotted at its midpoint (owner rulings: wiki is better than placeholder; a century is a valid range)' % (pages, a, c), dict(year=(a + c) / 2, label='%d to %d (%s setting; range, midpoint)' % (a, c, src), frm=a, to=c))
    note = ' '.join(r['setting note'] for r in useful)
    if len(Y) == 1 and not merged and re.search(r'parallel universe|alternate universe', note, re.I):
        y = next(iter(Y)); return ('low', src, '%s states %s in a parallel universe (still a year); the stored year is an interpolation, so one good source replaces it (owner ruling: wiki is better than placeholder)' % (pages, N7.lab_year(y)), dict(year=y + 0.5, label='%s (%s setting, parallel universe)' % (N7.lab_year(y), src), frm=None, to=None))
    return None
def main():
    ev = N7.load_ev(); dec = list(csv.DictReader(open(R + 'none_sweep_batch7_decisions_v1.csv', encoding='utf-8')))
    beats = {b['id']: b for fn, b in N7.cohort()}
    out = []; changed = {}
    for r in dec:
        if r['rating'] != 'none' or r['flag'] or r['applied year or range'] or r['beat id'] not in beats or r['beat id'].startswith('GL-'): continue
        b = beats[r['beat id']]; v = b['v2']; rows = N7.beat_rows(ev, b)
        if r['field'] == 'place':
            if not (v.get('locationStatus') == 'inferred' or 'inferred' in (b.get('location') or '')): continue
            d = decide_place2(b, rows)
        else:
            if not (v.get('dateStatus') == 'interpolated' or 'inferred' in (b.get('yearLabel') or '')): continue
            d = decide_date2(b, rows, r)
        if not d: continue
        rating, src, why, app = d
        out.append([r['beat id'], r['story'], r['medium'], r['field'], r['stored value (unchanged unless applied)'], rating, src, r['page'], why, '', 'follow-up (rulings 19:47, 20:28, 20:29)', app])
        changed[(r['beat id'], r['field'])] = (rating, src, why, app)
    corr, led = N7.apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    for r in dec:
        k = (r['beat id'], r['field'])
        if k in changed:
            rating, src, why, app = changed[k]; r['rating'] = rating; r['source family'] = src; r['finding'] = why; r['step'] = 'sweep follow-up'; r['applied year or range'] = json.dumps(app, ensure_ascii=True)
    with open(R + 'none_sweep_batch7_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(dec[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(dec)
    c = collections.Counter((k[1], v[3] and 'applied') for k, v in changed.items())
    print(len(changed), 'newly applied;', len(corr), 'correction rows;', dict(c))
if __name__ == '__main__': main()
