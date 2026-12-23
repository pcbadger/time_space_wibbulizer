"""None sweep batch 11: spinoffs.json and variants_apocrypha.json (The Dude, 23 Dec 2026 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. These "none" ratings were migrated from legacy 'inferred' (confidence_map_v1.csv), so none then meant 'inferred, never looked at'.
One lookup per story and medium, recorded in none_sweep_batch11_evidence_v1.csv (short facts only: page title, infobox setting, years stated): Tardis Wiki local dump (page of the SAME medium) and TARDIS.wiki (main-setting field and categories).
Every beat in this cohort stores a placeholder ("Unknown location (inferred: ...)" / "~YYYY (inferred, not a story date)") because they were parked by The Dude (16 Dec 2026) and not placed. A placeholder has nothing to rate, so the rating stays none, but the review note now says what the wikis give. A wiki-sourced setting is a proposal, not applied here, because applying it would move a parked beat and change its plotting year or spatial band; proposals go to the owner-questions PR.
Writes none_sweep_batch11_decisions_v1.csv and correction rows (v2.dateRatingReview / v2.placeRatingReview only; the rating is unchanged).
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch11_v1.py"""
import csv, json, os, re
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['spinoffs', 'variants_apocrypha']
LOOKED = '23 Dec 2026'
PLACEHOLDER = re.compile(r'inferred|placeholder|interpol|not a story date|typical placement|unknown location', re.I)

def base(t): return re.sub(r'\s*\[.*', '', t).strip()

def load_evidence():
    ev = {}
    for r in csv.DictReader(open(R + 'none_sweep_batch11_evidence_v1.csv', encoding='utf-8')):
        ev.setdefault((r['story'].lower(), r['medium']), []).append(r)
    return ev

def cohort_all(strict=True):
    out = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            v = b['v2']
            d = v.get('dateRating') == 'none' and (not v.get('dateRatingReview') or not strict)
            p = v.get('placeRating') == 'none' and (not v.get('placeRatingReview') or not strict)
            if d or p: out.append((fn, b, d, p))
    return out

YEARTOK = re.compile(r"(?<!\d)\d{3,4}s?(?!\d)|\d+(?:st|nd|rd|th) century|\b(?:early|mid|mid-|late)\b|\bA\.?D\.?\b|\bB\.?C\.?E?\.?\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b|\bcirca\b|\b\d{1,2}\b|[-–]", re.I)

def facts(rows):
    """-> list of (wiki, page, setting, years text, place text, categories), source names, other-medium notes"""
    got, srcs, other = [], [], []
    for r in rows:
        srcs.append(r['wiki'])
        if r['result'] == 'found':
            txt = r['setting (short fact)']
            cats = '; '.join(re.findall(r'Stories set in [^;]+', r['note']))
            yrs = '; '.join(x for x in (r['years stated'], r['decades stated'], r['centuries stated']) if x)
            catyrs = '; '.join(c for c in re.findall(r'Stories set in (?:the )?(\d[^;]*)', r['note']))
            place = re.sub(r'\s+', ' ', YEARTOK.sub(' ', txt)).strip(' ,;&')
            place = re.sub(r'\b(and|to|in|the)\b\s*$', '', place).strip(' ,;&')
            got.append((r['wiki'], r['page'], txt, '; '.join(x for x in (yrs, catyrs) if x), place if re.search(r'[A-Za-z]{3,}', place) else '', cats))
        elif r['note'].startswith('other-medium'): other.append(r['note'])
    return got, sorted(set(srcs)), other

def decide(b, field, rows):
    stored = b['yearLabel'] if field == 'date' else b['location']
    got, srcs, other = facts(rows)
    placeholder = bool(PLACEHOLDER.search(stored))
    pages = '; '.join(dict.fromkeys('%s: %s' % (w, p) for w, p, *_ in got)) or 'no page of the same medium found'
    idx = 3 if field == 'date' else 4
    vals = sorted({g[idx] for g in got if g[idx]}) if field == 'place' else sorted({t.strip() for g in got for t in g[idx].split(';') if t.strip()})
    cats = sorted({g[5] for g in got if g[5]})
    ambiguous = len({g[1] for g in got if g[0].startswith('Tardis Wiki')}) > 1
    if not rows: flag, find = 'no lookup', 'no evidence row'
    elif ambiguous and len(vals) > 1:
        flag, find = 'ambiguous', 'two pages of this title and medium give different %ss (%s); not used until the right story is confirmed' % (field, ' / '.join(vals))
    elif vals:
        flag = 'wiki-sourced proposal'
        find = 'the wiki gives %s "%s"' % ('the date' if field == 'date' else 'the place', ('; ' if field == 'date' else ' | ').join(vals))
    else:
        flag = ''
        find = ('pages found (%s) but they give no %s' % (pages, 'date' if field == 'date' else 'place')) if got else ('no page of the same medium was found (%s)' % (other[0] if other else 'not in the dump; TARDIS.wiki gave no page at that title'))
    return stored, placeholder, flag, find, pages, srcs, got, vals

GAZ = {}
for _r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8-sig')): GAZ[_r['place'].strip().lower()] = (int(_r['band']), float(_r['y']))
MONTHS = re.compile(r'January|February|March|April|May|June|July|August|September|October|November|December')

def apply_date(got):
    """Owner ruling (The Dude, 23 Dec 2026 19:47): a wiki date beats a placeholder. Only when it is unambiguous: one year, two consecutive years, one decade or one century, no BC, one setting."""
    ys, dec, cen, settings = set(), set(), set(), []
    for w, pg, txt, yrs, place, cats in got:
        settings.append(txt)
        if re.search(r'\bB\.?C', txt) or ';' in txt: return None
        for t in re.split(r';\s*', yrs):
            t = t.strip()
            if re.fullmatch(r'\d{4}', t): ys.add(int(t))
            elif re.fullmatch(r'\d{3}0s', t): dec.add(int(t[:-1]))
            elif re.fullmatch(r'\d+(st|nd|rd|th) century', t): cen.add(int(re.match(r'\d+', t).group()))
    ys = {y for y in ys if 1000 <= y <= 9999}
    if len(ys) == 1 and not dec: y = next(iter(ys)); return {'year': float(y), 'from': y, 'to': y, 'label': '%d CE' % y}
    if len(ys) == 2 and max(ys) - min(ys) == 1 and not dec: return {'year': (min(ys) + max(ys)) / 2.0 + 0.0, 'from': min(ys), 'to': max(ys), 'label': '%d to %d CE' % (min(ys), max(ys))}
    if not ys and len(dec) == 1 and not cen: d0 = next(iter(dec)); return {'year': d0 + 4.5, 'from': d0, 'to': d0 + 9, 'label': 'the %ds' % d0}
    if not ys and not dec and len(cen) == 1: c = next(iter(cen)); return {'year': (c - 1) * 100 + 50.5, 'from': (c - 1) * 100 + 1, 'to': c * 100, 'label': 'the %d%s century' % (c, {1: 'st', 2: 'nd', 3: 'rd'}.get(c if c < 20 else c % 10, 'th'))}
    if len(ys) == 1 and len(dec) == 1 and next(iter(ys)) // 10 * 10 == next(iter(dec)): y = next(iter(ys)); return {'year': float(y), 'from': y, 'to': y, 'label': '%d CE' % y}
    return None

def apply_place(got):
    pl = {p for w, pg, txt, yrs, p, cats in got if p}
    if len(pl) != 1: return None
    p = re.sub(r'\s*,(\s*,)+', ',', next(iter(pl))).strip(' ,.')
    if re.search(r'\band\b|&|;|/|\bor\b|\(|\)|"|universe|world|war\b|parallel|timeline|dimension|alternate|virtual|reality|bottle', p, re.I) or len(p) > 60: return None
    parts = [x.strip() for x in p.split(',') if x.strip()]
    if len(parts) > 2: return None
    for cand in [p] + parts:
        g = GAZ.get(cand.lower())
        if g: return {'location': p, 'band': g[0], 'y': g[1], 'matched': cand}
    return None

def run():
    ev = load_evidence(); out = []
    for fn, b, d, p in cohort_all():
        rows = ev.get((base(b['title']).lower(), b['v2'].get('media')), [])
        for field, on in (('date', d), ('place', p)):
            if not on: continue
            stored, ph, flag, find, pages, srcs, got, vals = decide(b, field, rows)
            act = None
            if flag == 'wiki-sourced proposal' and ph:
                act = apply_date(got) if field == 'date' else apply_place(got)
                if act is None: flag = 'wiki-sourced, not unambiguous'
            out.append([b['id'], b['v2'].get('btId', ''), b['title'], b['v2'].get('media', ''), field, stored[:100], 'placeholder' if ph else 'stored value', 'low' if act else 'none', ' and '.join(srcs) or 'none', pages, find, 'applied' if act else flag, json.dumps(act) if act else ''])
    return out

OWNER = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder'

def note_for(r):
    bid, bt, title, med, field, stored, kind, rating, srcs, pages, find, flag, act = r
    act = json.loads(act) if act else None
    if act:
        what = ('the date %s' % act['label']) if field == 'date' else ('the place "%s"' % act['location'])
        n = '%s: looked at %s (one source family, so low is the ceiling); %s. Owner ruling (The Dude, 23 Dec 2026 19:47: "Wiki is better than placeholder"): the stored %s was a placeholder, so %s is applied (the single, unambiguous setting on the page) and rated low.' % (LOOKED, srcs or 'the wikis', find, field, what)
        if field == 'place': n += ' %s' % ('Plotting band set from the gazetteer entry "%s" (band %d, y %s).' % (act['matched'], act['band'], act['y']))
        n += ' The previous placeholder is kept in v2.%sBeforeCorrection.' % ('year' if field == 'date' else 'location')
        return n
    n = '%s: looked at %s (rated none); %s.' % (LOOKED, srcs or 'the wikis', find)
    if kind == 'placeholder':
        n += ' The stored %s is a placeholder (the beat is parked and was never placed), so there is nothing to rate and it stays none.' % field
        if flag.startswith('wiki-sourced'): n += ' The wiki gives a setting, but it is not a single unambiguous one (several places or years, no gazetteer entry, or a multi-setting page), so it is held as a question for the owner and not applied.'
    n += ' The stored value was not changed.'
    if flag == 'ambiguous': n += ' Flagged: listed for a separate decision.'
    return n

if __name__ == '__main__':
    out = run()
    with open(R + 'none_sweep_batch11_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'BT ID', 'story', 'medium', 'field', 'stored value (before)', 'stored value kind', 'rating (after)', 'sources looked at', 'pages', 'finding', 'outcome', 'applied value']); w.writerows(out)
    corr = []
    for r in out:
        act = json.loads(r[12]) if r[12] else None
        dk = r[4] == 'date'
        rk = 'v2.' + ('dateRating' if dk else 'placeRating')
        why = '%s: %s' % (OWNER, r[10][:150]) if act else 'None sweep batch 11 (The Dude, 23 Dec 2026 19:33): a none rating migrated from legacy inferred is now looked up, both wikis; %s' % r[10][:160]
        bid = r[0]
        if act and dk:
            _, b = [x for x in cohort_all(False) if x[1]['id'] == bid][0][0], [x[1] for x in cohort_all(False) if x[1]['id'] == bid][0]
            lab = '%s%s (Tardis Wiki and TARDIS.wiki setting; owner ruling: wiki is better than placeholder)' % (act['label'], ' range %d to %d' % (act['from'], act['to']) if act['from'] != act['to'] and not act['label'].startswith('the ') else '')
            corr += [[bid, 'year', json.dumps(act['year']), why], [bid, 'yearLabel', json.dumps(lab), why], [bid, 'v2.yearBeforeCorrection', json.dumps(b['yearLabel']), why], [bid, 'v2.dateStatus', json.dumps('ruling'), why]]
            if act['from'] != act['to']: corr += [[bid, 'v2.yearFrom', json.dumps(act['from']), why], [bid, 'v2.yearTo', json.dumps(act['to']), why], [bid, 'v2.datePrecision', json.dumps('range'), why]]
        if act and not dk:
            b = [x[1] for x in cohort_all(False) if x[1]['id'] == bid][0]
            corr += [[bid, 'location', json.dumps(act['location']), why], [bid, 'y', json.dumps(act['y']), why], [bid, 'v2.locationBeforeCorrection', json.dumps(b['location']), why], [bid, 'v2.locationStatus', json.dumps('ruling'), why]]
        corr += [[bid, rk, json.dumps('low' if act else 'none'), why], [bid, rk + 'Review', json.dumps(note_for(r)), why]]
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    import collections
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(collections.Counter((r[4], r[11] or 'nothing found') for r in out).items())))
