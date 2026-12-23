"""None sweep batch 9, follow-up (Tenth Doctor file). Owner rulings, The Dude, 23 Dec 2026: 19:47 "Wiki is better than placeholder"; 20:28 "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests."; 20:29 "Also parallel universe is a valid band".
Re-visits the rows batch 9 held as candidates: (1) a century or decade named by the wiki setting field is entered as a range (convention: docs/research/wiki_century_ranges_v1.py and wiki_21st_century_ranges_v1.py; plain 21st century = 2001 to 2026, plotted at the midpoint), rated low; (2) a named place is classed by docs/eyespider_combined_list/gazetteer_v1.csv (which holds the planets list classes and the wiki planet-page clues, built by gazetteer.py), never defaulted to alien; a place with no entry, or whose wiki clue is 'unknown', stays a question; parallel Earths take band -1 and pocket universes band -2.
Only single-beat stories whose stored value is still an inferred placeholder and whose page does not list another Doctor are entered. Reads only the files already in the repo; no new fetches. Run from a clean worktree after a build: python3 -I docs/research/none_sweep_batch9_followup_v1.py"""
import csv, json, os, re, collections, importlib.util
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
spec = importlib.util.spec_from_file_location('b9', R + 'none_sweep_batch9_tenth_v1.py'); b9 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b9)
TAG = 'None sweep batch 9 follow-up, Tenth Doctor (The Dude, 23 Dec 2026 20:28)'
OWNER = 'Owner rulings (The Dude, 23 Dec 2026): 19:47 wiki is better than placeholder; 20:28 a century is a valid range and a planet is not assumed alien; 20:29 parallel universe is a valid band'
import unicodedata
def norm(x): return b9.norm(''.join(ch for ch in unicodedata.normalize('NFD', x or '') if unicodedata.category(ch) != 'Mn'))
def ordinal_century(n): return (n - 1) * 100 + 1, n * 100
def parse_period(setting):
    """-> (from, to, text) for ONE clear century or decade in the setting field, else None. Plain 21st century = 2001 to 2026 (The Dude, 22 Dec); late = second half; early = first half."""
    low = setting.lower()
    cs = re.findall(r'\b(early |late |mid )?(\d{1,2})(?:st|nd|rd|th) century\b', low)
    ds = re.findall(r'\b(early |late )?(?:the )?(\d{3,4})0s\b', low)
    if len(cs) + len(ds) != 1: return None
    if cs:
        q, n = cs[0]; n = int(n); a, c = ordinal_century(n)
        if n == 21 and not q: c = 2026
        if q.strip() == 'late': a = a + 50 if n != 21 else 2051; c = ordinal_century(n)[1]
        if q.strip() == 'early': c = a + 49 if n != 21 else 2026
        suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
        return a, c, '%s%d%s century' % (q or '', n, suf)
    q, y = ds[0]; a = int(y) * 10; c = a + 9
    if q.strip() == 'late': a += 5
    if q.strip() == 'early': c = a + 4
    return a, c, '%s%ds' % (q or '', (int(y) * 10))
GAZ = {}
for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8')): GAZ[norm(r['place'])] = r
NOISE = re.compile(r'\b(c\.|\d{1,2}(st|nd|rd|th) century|early|late|mid|century|summer|winter|spring|autumn|christmas( day)?|december|january|february|march|april|may|june|july|august|september|october|november|january|various years|year that never was|the|\d{1,2}|\d{3,4}s?|through|to|and|of the)\b')
EARTH = {  # clear real-world places the gazetteer lacks: (band, prefix)
 'belgium': (5, 'Europe'), 'forest of mormal': (5, 'Europe'), 'france': (5, 'Europe'), 'bayeux': (5, 'Europe'), 'norway': (5, 'Europe'), 'cambodia': (6, 'Earth'), 'peru': (6, 'Earth'), 'machu picchu': (6, 'Earth'),
 'china': (6, 'Earth'), 'qin dynasty': (6, 'Earth'), 'galapagos islands': (6, 'Earth'), 'ecuador': (6, 'Earth'), 'nevada': (6, 'Earth'), 'manhattan': (6, 'Earth'), 'bermuda triangle': (6, 'Earth'), 'arctic circle': (6, 'Earth'),
 'scotland': (4, 'United Kingdom'), 'ayrshire': (4, 'United Kingdom'), 'england': (3, 'England'), 'kent': (3, 'England'), 'liverpool': (3, 'England'), 'birmingham': (3, 'England'), 'scunthorpe': (3, 'England'), 'london': (1, 'Greater London'), 'sydenham': (1, 'Greater London'), 'earth': (6, 'Earth'),
}
def seg_class(seg):
    """-> ('band', band, y or None, label) / ('unknown',) for one wiki setting segment"""
    s = norm(re.sub(r'\s+', ' ', NOISE.sub(' ', norm(seg)))).strip(' -,')
    if not s: return ('noise',)
    if re.search(r'parallel (earth|universe)|alternate universe|pete.s world', s): return ('band', -1, None, 'Parallel Earth')
    if s in GAZ:
        g = GAZ[s]; return ('band', int(float(g['band'])), float(g['y']), g['place'])
    s2 = re.sub(r', earth$', '', s)
    if s2 in GAZ: g = GAZ[s2]; return ('band', int(float(g['band'])), float(g['y']), g['place'])
    if s in EARTH: return ('band', EARTH[s][0], None, s)
    return ('unknown', s)
def place_decision(setting):
    if re.search(r'year that never was', setting.lower()): return None
    cl = []
    for clause in [x for x in setting.split(';') if x.strip()]:
        cs = [seg_class(p) for p in clause.split(',') if p.strip()]; cs = [c for c in cs if c[0] != 'noise']
        for i, c in enumerate(cs):   # an unnamed sub-location is accepted only when a later segment of the same clause is a resolved Earth place (X, Belgium)
            if c[0] == 'unknown' and re.search(r'proclamation|tardis|space|station|ship|planet|moon|orbit|galaxy|nebula|asteroid|system|ring|empire|dimension|universe', c[1]): return None
            if c[0] == 'unknown' and not any(d[0] == 'band' and d[1] <= 6 for d in cs[i + 1:]): return None
        cl += [c for c in cs if c[0] == 'band']
    if not cl: return None
    bands = {c[1] for c in cl}
    if len(bands) != 1: return None
    return cl
PREFIX = {-3: 'Vortex and dimensions', -2: 'Pocket universe', -1: 'Parallel Earth', 1: 'Greater London', 2: 'Home Counties', 3: 'England', 4: 'United Kingdom', 5: 'Europe', 6: 'Earth', 7: 'Earth orbit', 8: 'Moon', 11: 'Known space (human)', 12: 'Alien world', 13: 'Gallifrey'}
def main():
    ev = b9.load_evidence(); beats = json.load(open(ROOT + '/data/doctor_10.json', encoding='utf-8'))['beats']
    count = collections.Counter(re.sub(r'\s*\[.*', '', x['title']).strip() for x in beats)
    dec = list(csv.DictReader(open(R + 'none_sweep_batch9_tenth_decisions_v1.csv', encoding='utf-8')))
    B = {b['id']: b for b in beats}; corr = []; log = []
    for d in dec:
        b = B[d['beat id']]; v = b['v2']; f = d['field']; key = 'dateRating' if f == 'date' else 'placeRating'
        if v.get(key) != 'none' or not (d['flag'].startswith('candidate')): continue
        t = re.sub(r'\s*\[.*', '', b['title']).strip(); rows = ev.get((norm(t), b['v2'].get('media') or ''), [])
        if not rows or b9.other_doctors(rows) or count[t] != 1: continue
        setting = '; '.join(dict.fromkeys(r['setting note'] for r in rows if r['setting note'])); src = ' and '.join(sorted({r['source'] for r in rows})); pages = ' | '.join(r['page'] for r in rows)
        reason = '%s: %s' % (TAG, OWNER)
        if f == 'date' and b9.label_is_placeholder(b['yearLabel']) and d['flag'] == 'candidate: vague period':
            p = parse_period(setting)
            if not p: continue
            a, c, txt = p; y = (a + c) / 2.0
            label = '%d to %d (%s, wiki setting field; midpoint; replaces an inferred placeholder)' % (a, c, txt)
            note = '23 Dec 2026 (follow-up): looked at %s; %s gives the setting "%s", entered as the range %d to %d (a century or decade is a valid range; owner rulings 19:47 and 20:28), plotted at the midpoint %s, rated low (one wiki family). The placeholder (%s) is replaced and kept in v2.yearBeforeCorrection. Step: sweep.' % (src, pages, setting[:100], a, c, y, b['yearLabel'])
            corr += [[b['id'], 'year', json.dumps(y), reason], [b['id'], 'yearLabel', json.dumps(label), reason], [b['id'], 'v2.yearBeforeCorrection', json.dumps(b['yearLabel']), reason],
                     [b['id'], 'v2.yearFrom', json.dumps(a), reason], [b['id'], 'v2.yearTo', json.dumps(c), reason], [b['id'], 'v2.datePrecision', json.dumps('range'), reason],
                     [b['id'], 'v2.dateStatus', json.dumps('researched: one wiki page'), reason], [b['id'], 'v2.dateSource', json.dumps('%s (setting field), read 23 Dec 2026' % src), reason],
                     [b['id'], 'v2.dateRating', json.dumps('low'), reason], [b['id'], 'v2.dateRatingReview', json.dumps(note), reason]]
            log.append([b['id'], b['v2'].get('btId', ''), b['title'], 'date', setting[:100], 'range %d to %d' % (a, c)])
        elif f == 'place' and re.search(r'inferred|typical placement|unknown|placeholder|unspecified', b.get('location') or '', re.I):
            cl = place_decision(setting)
            if not cl: continue
            band = cl[0][1]; names = list(dict.fromkeys(c[3] for c in cl)); ys = [c[2] for c in cl if c[2] is not None]
            import zlib
            y = ys[0] if ys else round(band + 0.1 + (zlib.crc32(setting.encode('utf-8')) % 80) / 100.0, 3)
            names = list(dict.fromkeys(re.sub(r'\s+', ' ', re.sub(r'\b(c\.|\d{3,4}s?|\d{1,2}(st|nd|rd|th) century)\b', '', p)).strip(' ,-') for cl_ in setting.split(';') for p in cl_.split(',') if seg_class(p)[0] != 'noise'))
            pre = PREFIX.get(band, 'Band %d' % band)
            body = ', '.join(n for n in names if n)
            loc = ('%s (wiki setting field)' % pre) if norm(body) == norm(pre) or not body else '%s \u2014 %s (wiki setting field)' % (pre, body)
            note = '23 Dec 2026 (follow-up): looked at %s; %s gives the setting "%s", classed by the gazetteer (planets list and wiki planet-page clues) as band %d; entered under the owner rulings 19:47 and 20:28, rated low (one wiki family). The placeholder (%s) is replaced and kept in v2.locationBeforeCorrection. Step: sweep.' % (src, pages, setting[:100], band, (b['location'] or '')[:60])
            corr += [[b['id'], 'location', json.dumps(loc), reason], [b['id'], 'y', json.dumps(y), reason], [b['id'], 'v2.locationBeforeCorrection', json.dumps(b['location']), reason],
                     [b['id'], 'v2.locationStatus', json.dumps('researched: one wiki page'), reason], [b['id'], 'v2.locationSource', json.dumps('%s (setting field), read 23 Dec 2026' % src), reason],
                     [b['id'], 'v2.placeRating', json.dumps('low'), reason], [b['id'], 'v2.placeRatingReview', json.dumps(note), reason]]
            log.append([b['id'], b['v2'].get('btId', ''), b['title'], 'place', setting[:100], 'band %d: %s' % (band, loc)])
    with open(R + 'none_sweep_batch9_followup_decisions_v1.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id', 'BT ID', 'story', 'field', 'wiki setting field', 'entered as']); w.writerows(log)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerows(corr)
    print(len(log), 'entered;', collections.Counter(l[3] for l in log), len(corr), 'rows')
if __name__ == '__main__': main()
