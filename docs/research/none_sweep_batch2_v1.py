"""None sweep batch 2: the Third Doctor file (The Dude, 23 Dec 2026 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: the beats of data/doctor_03.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note (205 beats on main ae7486f). These "none"s were migrated from the
legacy "inferred" confidence and were never looked at: every one of them stores a placeholder (a date interpolated by story order, or the "typical placement" Vortex point). So this
batch looks each story up in BOTH wikis (Tardis Fandom, local dump; TARDIS.wiki, wikitext of the page read through Composio on 23 Dec 2026) and records the result in
none_sweep_batch2_evidence_v1.csv (short facts only: page title, setting field, years and places read from it).
Outcomes (decision rule 1: a placeholder is overridden by one good source; rule 2 and the ladder otherwise):
 - override: the setting field gives ONE clear period (a year, a decade, a year range) for a story with ONE beat in this file, both wikis agree (or one is silent): the placeholder date is replaced, the
   old value kept in v2.dateBeforeCorrection, rated low (two wikis are one source family). Same for a place that is exactly an existing place label of the dataset (its own y is reused).
 - looked, nothing usable (no setting field, only a century or a vague phrase, several settings, several beats for the story): value unchanged, rating stays none, the review note now says what was looked at.
 - the wikis disagree, the page belongs to another Doctor, or an owner ruling stands: value unchanged, rating stays none, the case goes to the questions file (outside this PR).
Run from a clean worktree on main: GL_REPO=$PWD python3 -I docs/research/none_sweep_batch2_v1.py"""
import csv, json, os, re, statistics, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILE = 'doctor_03'
LOOKED = '23 Dec 2026'
TAG = 'None sweep batch 2, Third Doctor (The Dude, 23 Dec 2026)'
SRC_F = 'Tardis Wiki (local dump)'
SRC_T = 'TARDIS.wiki (wikitext read 23 Dec 2026)'
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('\u2019', "'").replace('&', 'and')).strip()

def parse(setting):
    """Facts read from a setting field -> dict(years, ranges, decades, centuries, qual, approx, vague, place)."""
    s = re.split(r'See\s', setting or '')[0]
    s = re.sub(r'\{\{.*?\}\}', '', s)
    out = dict(years=set(), ranges=[], decades=[], centuries=[], qual=False, approx=False, vague=False)
    t = s
    for m in re.finditer(r'(\d{1,4})\s*(?:BC|BCE)\b', t): out['years'].add(-int(m.group(1)))
    t = re.sub(r'(\d{1,4})\s*(?:BC|BCE)\b', ' ', t)
    for m in re.finditer(r'(\d{1,2})(?:st|nd|rd|th)\s+century', t): n = int(m.group(1)); out['centuries'].append(((n - 1) * 100 + 1, n * 100))
    t = re.sub(r'(\d{1,2})(?:st|nd|rd|th)\s+century', ' ', t)
    for m in re.finditer(r'(\d{4})\s*[-\u2013]\s*(\d{4})', t): out['ranges'].append((int(m.group(1)), int(m.group(2))))
    t = re.sub(r'(\d{4})\s*[-\u2013]\s*(\d{4})', ' ', t)
    for m in re.finditer(r'((?:early|mid|late)\s+)?(?<!\d)(\d{3})0s', t):
        out['decades'].append((int(m.group(2)) * 10, int(m.group(2)) * 10 + 9))
        if m.group(1): out['qual'] = True
    t = re.sub(r'((?:early|mid|late)\s+)?(?<!\d)(\d{3})0s', ' ', t)
    for m in re.finditer(r'(?<![\d.])(?:c\.\s*)?(\d{4})(?![\d])', t):
        y = int(m.group(1))
        if 100 <= y <= 9999: out['years'].add(y)
    out['cqual'] = bool(re.search(r'\b(?:early|mid|late)\s+(?:\d{1,2})(?:st|nd|rd|th)\s+century', s, re.I)) or bool(re.search(r'century\s*(?:BC|BCE)\b', s))
    out['approx'] = bool(re.search(r'\bc\.\s*\d{4}', s))
    out['vague'] = bool(re.search(r'far future|distant past|the future|various times|Regency|millennium|ancient|\bfuture\b', s, re.I))
    n = len(out['years']) + len(out['ranges']) + len(out['decades']) + len(out['centuries'])
    out['n'] = n
    p = s
    p = re.sub(r'(\d{1,4})\s*(?:BC|BCE)\b|(\d{1,2})(?:st|nd|rd|th)\s+century|\d{4}\s*[-\u2013]\s*\d{4}|(?:(?:early|mid|late)\s+)?\d{3}0s|(?:c\.\s*)?\b\d{4}\b|\b\d{1,2}\s+(?:%s)|\b(?:%s)\b|\bthe\b(?=\s*(?:,|;|$))' % (MONTHS, MONTHS), ' ', p)
    p = re.sub(r'\b(?:summer|winter|Christmas Day|Halloween|Regency era|far future|the future|distant past|various times|third millennium|early|mid|late)\b', ' ', p, flags=re.I)
    segs = [re.sub(r'\s+', ' ', x).strip(' ,;') for x in re.split(r';', p)]
    segs = [re.sub(r'[,\s]+(the|c\.)$', '', re.sub(r'\bc\.\s*', '', x)).strip(' ,;') for x in segs]
    segs = [re.sub(r'[,\s]+and$', '', re.sub(r'\s*,(\s*,)+', ',', x)).strip(' ,;') for x in segs]
    segs = [x for x in segs if x]
    out['place_segs'] = segs
    return out

def period_of(pr):
    """-> ('year', y) | ('range', a, b) | ('century',) | ('vague',) | ('multi',) | ('none',)"""
    if pr['n'] == 0: return ('vague',) if pr['vague'] else ('none',)
    if pr['n'] > 1: return ('multi',)
    if pr['years']: return ('year', next(iter(pr['years'])))
    if pr['ranges']: a, b = pr['ranges'][0]; return ('range', a, b)
    if pr['decades']: a, b = pr['decades'][0]; return ('qualified',) if pr['qual'] else ('range', a, b)
    if pr.get('cqual'): return ('qualified',)
    if pr['vague']: return ('multi',)  # "the future" next to a century: two periods
    a, b = pr['centuries'][0]
    if b > 2000 and a == 2001: b = 2026  # 21st century: 2001 to the present (wiki_21st_century_ranges_v1.py)
    return ('range', a, b)  # a whole century is a valid range (The Dude, 23 Dec 2026 20:28), convention of wiki_century_ranges_v1.py

def cohort():
    beats = json.load(open(os.path.join(ROOT, 'data', FILE + '.json'), encoding='utf-8'))['beats']
    out = []
    for b in beats:
        v = b['v2']
        dn = v.get('dateRating') == 'none' and not v.get('dateRatingReview'); pn = v.get('placeRating') == 'none' and not v.get('placeRatingReview')
        if dn or pn: out.append((b, dn, pn))
    return beats, out

def load_evidence(path=R + 'none_sweep_batch2_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')): ev.setdefault(r['beat id'], []).append(r)
    return ev

def place_labels():
    """location label -> median y over every beat of the dataset that carries a real (non-placeholder) place"""
    import glob
    lab = {}
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        if f.endswith('manifest.json'): continue
        x = json.load(open(f, encoding='utf-8')); bs = x if isinstance(x, list) else x.get('beats', [])
        for b in bs:
            v = b.get('v2') or {}
            if v.get('locationStatus') == 'inferred' or re.search(r'inferred|placeholder|^unknown|typical placement', b.get('location') or '', re.I): continue
            lab.setdefault(norm(b['location']), []).append((b['location'], b.get('y')))
    out = {k: (sorted(v)[0][0], statistics.median(y for _, y in v if y is not None)) for k, v in lab.items() if any(y is not None for _, y in v)}
    # the dataset's own gazetteer (build guide 3.2: real places by rule, planets by the planets list), and a few real places added here with a rough latitude and longitude, placed by the same rule
    for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8-sig')):
        out.setdefault(norm(r['place']), (r['place'].title() if r['place'].islower() else r['place'], float(r['y'])))
    import importlib.util
    sp = importlib.util.spec_from_file_location('gz', os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts', 'gazetteer.py')); gz = importlib.util.module_from_spec(sp); sp.loader.exec_module(gz)
    for name, la, lo, reg in EXTRA_PLACES: out.setdefault(norm(name), (name, gz.place_earth(name, la, lo, reg)[1]))
    return out

EXTRA_PLACES = [('Northeast Scotland', 57.3, -2.5, 'uk'), ('Whitby', 54.49, -0.61, 'england'), ('Sussex', 50.95, -0.45, 'home'), ('Lancashire', 53.8, -2.6, 'england'), ('West Yorkshire', 53.75, -1.7, 'england'), ('Stonehenge', 51.18, -1.83, 'england'),
    ('Cambridge', 52.2, 0.12, 'england'), ('Saigon', 10.8, 106.7, 'world'), ('Naples', 40.85, 14.27, 'europe'), ('Bermuda Triangle', 25.0, -71.0, 'world'), ('Pacific Ocean', 0.0, -160.0, 'world'),
    ('Sakhalin Island', 50.7, 142.9, 'world'), ('Paris, New Mexico', 34.7, -95.5, 'world'), ('Covent Garden, London', 51.51, -0.12, 'london'), ('Asia', 34.0, 100.0, 'world')]
OWNER_HUMAN = ('mercator',)  # owner ruling (The Dude, 23 Dec 2026 20:49): Mercator is a human name; class human
def planet_classes():
    """planet name (lower) -> set of classes from the planets list (planets_visited_high_confidence_v5.csv) and planet_clues_v1.csv ('planets list type')"""
    pl = {}
    for r in csv.DictReader(open(os.path.join(ROOT, 'docs', 'planets_visited_high_confidence_v5.csv'), encoding='utf-8-sig')): pl.setdefault(r['Planet'].strip().lower(), set()).add(r['Type'].strip().lower())
    for r in csv.DictReader(open(D + 'planet_clues_v1.csv', encoding='utf-8-sig')):
        if r['planets list type'].strip(): pl.setdefault(r['planet'].strip().lower(), set()).add(r['planets list type'].strip().lower())
    for n in OWNER_HUMAN: pl.setdefault(n, set()).add('human')
    return pl
def planet_y(name, cls):
    import hashlib
    h = int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF; f = round(0.1 + h * 0.74, 2)
    return {'human': 11 + f, 'alien': 12 + f, 'gallifrey': 13 + f, 'pocket universe': -2 - f}[cls]
def fmt_year(y): return ('%d BCE' % -y) if y < 0 else ('%d CE' % y)

def decide(ev, beats, cohort_rows):
    LAB = place_labels(); out = []; titles = {}
    for b in beats: titles[norm(re.sub(r'\s*\[.*', '', b['title']))] = titles.get(norm(re.sub(r'\s*\[.*', '', b['title'])), 0) + 1
    for b, dn, pn in cohort_rows:
        rows = ev.get(b['id'], []); v = b['v2']; nb = titles[norm(re.sub(r'\s*\[.*', '', b['title']))]
        pages = ' | '.join(sorted({r['page'] for r in rows if r['page']})) or 'no page found'
        junk = [r for r in rows if '{{' in r['setting note'] or '|' in r['setting note']]
        srcs = [r for r in rows if r['setting note'].strip() and r not in junk]
        other_doctor = [r for r in rows if re.search(r'(First|Second|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|War) Doctor', r['page doctor']) and 'Third Doctor' not in r['page doctor']]
        names = ' and '.join(sorted({r['source'] for r in rows})) if rows else 'Tardis Wiki and TARDIS.wiki (no page found)'
        for field, on in (('date', dn), ('place', pn)):
            if not on: continue
            stored = b['yearLabel'] if field == 'date' else b['location']
            base = [b['id'], b['title'], v.get('media') or '', field, stored[:100]]
            if v.get('parkedReason'):
                out.append(base + ['', names, pages, 'parked by the owner (%s); not revisited unless explicitly raised, so nothing is applied' % v['parkedReason'][:90], 'question', '']); continue
            if field == 'date' and 'The Dude ruling' in (v.get('dateSource') or ''):
                out.append(base + ['', names, pages, 'an owner ruling set this date (%s); the wiki is not applied over it, and the rating is left for the owner to confirm' % (v.get('dateSource') or '')[:90], 'question', '']); continue
            if other_doctor:
                out.append(base + ['', names, pages, 'the page found is for another Doctor (%s): possibly a different story with the same title, or a misfiled beat' % other_doctor[0]['page doctor'], 'question', '']); continue
            if not srcs:
                out.append(base + ['', names, pages, 'looked at %s: no setting field or no page, so there is nothing to compare or apply' % names, 'looked', '']); continue
            if field == 'date':
                pe = [(r['source'], period_of(parse(r['setting note']))) for r in srcs]
                kinds = {p for _, p in pe}
                usable = [p for p in kinds if p[0] in ('year', 'range')]
                if any(p[0] == 'multi' for p in kinds): usable = []
                if len(usable) > 1: out.append(base + ['', names, pages, 'the wikis give different periods (%s)' % ' versus '.join('%s: %s' % (s, ' '.join(str(x) for x in p)) for s, p in pe), 'question', '']); continue
                if not usable:
                    k = sorted({p[0] for p in kinds})[0]
                    why = {'century': 'only a century is given, no year', 'vague': 'only a vague period is given', 'multi': 'several settings in the setting field, so one date cannot be taken for this beat', 'qualified': 'a part-decade (early, mid or late) is given', 'none': 'no period is given in the setting field'}.get(k, k)
                    out.append(base + ['', names, pages, 'looked at %s: %s (setting: %s)' % (names, why, '; '.join(sorted({r['setting note'][:90] for r in srcs}))), 'looked', '']); continue
                if nb > 1: out.append(base + ['', names, pages, 'the story has %d beats in this file, so the story-level %s cannot be put on this one beat' % (nb, ' '.join(str(x) for x in usable[0])), 'looked', '']); continue
                p = usable[0]; setting = '; '.join(sorted({r['setting note'][:100] for r in srcs}))
                out.append(base + ['low', names, pages, 'setting field "%s" gives %s; the stored date was an inferred placeholder' % (setting, ' '.join(str(x) for x in p)), 'override', json.dumps(list(p))])
            else:
                pls = []
                for r in srcs:
                    pr = parse(r['setting note']); pls.append((r['source'], pr['place_segs']))
                allsegs = [tuple(s) for _, s in pls]
                if any(len(s) != 1 for _, s in pls if s) or not any(s for _, s in pls):
                    out.append(base + ['', names, pages, 'looked at %s: %s (setting: %s)' % (names, 'several places in the setting field' if any(len(s) > 1 for _, s in pls) else 'no place given', '; '.join(sorted({r['setting note'][:90] for r in srcs}))), 'looked', '']); continue
                names1 = {norm(s[0]) for _, s in pls if s}
                import difflib
                if len(names1) > 1 and all(x in y or y in x or difflib.SequenceMatcher(None, x, y).ratio() > 0.85 for x in names1 for y in names1): names1 = {min(names1, key=len)}
                if len(names1) > 1: out.append(base + ['', names, pages, 'the wikis name different places (%s)' % ' versus '.join('%s: %s' % (src, s[0]) for src, s in pls if s), 'question', '']); continue
                nm = next(iter(names1))
                if nb > 1: out.append(base + ['', names, pages, 'the story has %d beats in this file, so the story-level place cannot be put on this one beat (setting: %s)' % (nb, nm), 'looked', '']); continue
                PC = planet_classes().get(re.sub(r'^the ', '', nm))
                if nm not in LAB and PC and len(PC) == 1 and next(iter(PC)) in ('human', 'alien', 'gallifrey', 'pocket universe'):
                    cls = next(iter(PC)); lab = next(s[0] for _, s in pls if s)
                    out.append(base + ['low', names, pages, ('setting field names the planet %s, class %s in the planets list (a planet has one class); placed by class, not guessed' % (lab, cls)) if nm not in OWNER_HUMAN else ('setting field names the planet %s; owner ruling (The Dude, 23 Dec 2026 20:49): Mercator is a human name, class human; placed by class' % lab), 'override', json.dumps([lab, round(planet_y(nm, cls), 3)])]); continue
                if nm in LAB:
                    lab, y = LAB[nm]
                    out.append(base + ['low', names, pages, 'setting field names %s; the stored place was the typical-placement Vortex placeholder' % lab, 'override', json.dumps([lab, round(y, 3)])])
                else:
                    out.append(base + ['', names, pages, 'looked at %s: the setting names "%s", which is not yet a place label of the dataset, so no coordinate is applied (proposed place only)' % (names, nm), 'looked', json.dumps([next(s[0] for _, s in pls if s)])])
    return out

def apply(out, beats):
    B = {b['id']: b for b in beats}; corr = []; led = []
    for bid, title, med, field, stored, rating, src, page, why, action, prop in out:
        b = B[bid]; k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        reason = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder. %s: %s' % (TAG, why) if action == 'override' else '%s: %s' % (TAG, why)
        if action == 'override':
            p = json.loads(prop)
            if field == 'date':
                if p[0] == 'year':
                    y = p[1]; yr = float(y); lab = '%s (%s; story-level setting)' % (fmt_year(y), 'Tardis Wiki and TARDIS.wiki setting field'); prec = 'approximate' if 'c.' in why and False else 'year'; extra = []
                else:
                    a, c = p[1], p[2]; yr = (a + c) / 2; lab = '%d to %d (%s; story-level setting, entered as a range)' % (a, c, 'Tardis Wiki and TARDIS.wiki setting field') if a != c else str(a); prec = 'range'; extra = [[bid, 'v2.yearFrom', a, reason], [bid, 'v2.yearTo', c, reason]]
                before = '%s %s' % (b['year'], b['yearLabel'])
                corr += [[bid, 'v2.yearBeforeCorrection', json.dumps(before), reason], [bid, 'year', yr if yr != int(yr) else int(yr), reason], [bid, 'yearLabel', json.dumps(lab), reason], [bid, 'dateConfidence', json.dumps('low'), reason],
                         [bid, 'v2.dateStatus', json.dumps('researched: wiki setting (none sweep)'), reason], [bid, 'v2.dateSource', json.dumps('Tardis Wiki and TARDIS.wiki setting field (none sweep batch 2, 23 Dec 2026; one source family); replaces an inferred placeholder (rule 1)'), reason], [bid, 'v2.datePrecision', json.dumps(prec), reason]] + extra
                note = '%s: looked at %s (rated low: one source family); %s; the stored placeholder (%s) was replaced (owner ruling 19:47: wiki is better than placeholder) and kept in v2.yearBeforeCorrection. Step: sweep.' % (LOOKED, src, why, before)
            else:
                lab, y = p
                before = '%s (y %s)' % (b['location'], b['y'])
                corr += [[bid, 'v2.locationBeforeCorrection', json.dumps(before), reason], [bid, 'location', json.dumps(lab), reason], [bid, 'y', y, reason],
                         [bid, 'v2.locationStatus', json.dumps('researched: wiki setting (none sweep)'), reason], [bid, 'v2.locationSource', json.dumps('Tardis Wiki and TARDIS.wiki setting field (none sweep batch 2, 23 Dec 2026; one source family); replaces the typical-placement placeholder (rule 1); coordinate reused from the dataset label'), reason]]
                note = '%s: looked at %s (rated low: one source family); %s; the stored placeholder (%s) was replaced (owner ruling 19:47: wiki is better than placeholder) and kept in v2.locationBeforeCorrection. Step: sweep.' % (LOOKED, src, why, before)
            corr += [[bid, k, json.dumps('low'), reason], [bid, k + 'Review', json.dumps(note), reason]]
            led.append([title, bid, field, stored, why, src, 'applied in none sweep batch 2 (rating low, placeholder replaced)'])
        else:
            note = '%s: %s (rated none).%s Step: sweep.' % (LOOKED, why, ' Flagged: listed for a separate decision.' if action == 'question' else '')
            corr += [[bid, k + 'Review', json.dumps(note), reason]]
            led.append([title, bid, field, stored, why, src, 'held: none sweep batch 2, ' + ('question for the owner' if action == 'question' else 'looked, nothing usable (rated none)')])
    return corr, led

if __name__ == '__main__':
    beats, cr = cohort(); ev = load_evidence(); out = decide(ev, beats, cr)
    with open(R + 'none_sweep_batch2_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (before)', 'rating', 'source family', 'page', 'finding', 'action', 'applied value (JSON)', 'step']); w.writerows([r + ['sweep'] for r in out])
    corr, led = apply(out, beats)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(collections.Counter((r[3], r[9]) for r in out).items())))
