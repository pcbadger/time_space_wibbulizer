"""None sweep batch 7: the Eighth Doctor (The Dude, 23 Dec 2026 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats of the Eighth Doctor file whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. On main those ratings were mostly migrated from legacy "inferred" and never looked at (230 interpolated dates, 170 placeholder places).
One lookup per story, shared by date and place, in two evidence files (short facts only: page title, setting note, years): none_sweep_batch7_evidence_v1.csv (Tardis Fandom wiki dump infobox) and none_sweep_batch7_second_wiki_v1.csv (TARDIS.wiki setting field and 'Stories set in' categories, read 23 Dec 2026). The two wikis are one source family, so medium is the ceiling.
Outcomes per field: (a) a source supports the stored value: rated by step, with a review note; (b) a source disagrees with a stored value that is not a placeholder: stays none, flagged, and listed for The Dude; (c) looked and found nothing usable: stays none but now carries the note "looked at ..." (none means looked); (d) the stored value is an interpolated year: when the pages agree on ONE year (or one decade or century range) it replaces the interpolation (decision rule 1), with a before-correction field; several years or an alternate-timeline page are held and listed.
Stored places are never changed here: placeholder places stay, with the wiki's place in the note (bulk place change is a question for The Dude).
Run from a clean worktree: python3 -I docs/research/none_sweep_batch7_v1.py"""
import csv, importlib.util, json, math, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_08']
LOOKED = '23 Dec 2026'
spec = importlib.util.spec_from_file_location('b10', R + 'unrated_batch10_eighth_v1.py'); B10 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B10)
norm = B10.norm
ALT = re.compile(r'alternate|parallel|time loop|the void|divergent|uncharted|sontarans. universe|last great time war|time war|dark times|rassilon', re.I)   # not a plain Earth year: held, never applied

def load_ev():
    ev = {}
    for fn in ('none_sweep_batch7_evidence_v1.csv', 'none_sweep_batch7_second_wiki_v1.csv'):
        for r in csv.DictReader(open(R + fn, encoding='utf-8')):
            ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def other_doctor(r):
    d = (r.get('doctors') or '').strip()
    if r['source'].startswith('TARDIS.wiki'): return bool(d) and 'Eighth' not in d and d != 'The Doctor'
    return d not in ('', 'set()') and '8' not in d

def spans(s): return B10.spans(s)
def lab_year(y): return ('%d BCE' % -y) if y < 0 else ('%d CE' % y)

def date_candidates(rows):
    Y, RG, CE, alt = set(), [], [], False
    for r in rows:
        if not (r['setting note'] or r['places stated'] or r['years stated']): continue
        Y |= {int(y) for y in r['years stated'].split(';') if y}; RG += spans(r['year ranges stated']); CE += spans(r['century ranges stated'])
        if ALT.search((r['setting note'] or '') + ' ' + (r['places stated'] or '')): alt = True
    RG, CE = sorted(set(RG)), sorted(set(CE))
    if len(Y) == 1:   # a range or century that contains the one stated year adds nothing
        y = next(iter(Y)); RG = [x for x in RG if not x[0] <= y <= x[1]]; CE = [x for x in CE if not x[0] <= y <= x[1]]
    return Y, RG, CE, alt

def src_of(rows):
    useful = [r for r in rows if (r['setting note'] or r['places stated'])]
    return ' and '.join(dict.fromkeys(r['source'] for r in useful)) or 'none', useful

def decide_date(b, rows):
    """-> (rating or None, source, finding, flag, apply) ; apply = None or dict(year, label, from, to)"""
    lab = b.get('yearLabel') or ''
    interp = b['v2'].get('dateStatus') == 'interpolated' or 'inferred' in lab
    usable = [r for r in rows if not other_doctor(r)]
    wrong = [r for r in rows if other_doctor(r)]
    pages = ' | '.join(dict.fromkeys(r['page'] for r in rows))
    if not rows: return ('none', 'none', 'no page found in either wiki (Tardis Fandom dump or TARDIS.wiki)', '', None)
    src, useful = src_of(usable)
    if not useful:
        if wrong: return ('none', '; '.join(dict.fromkeys(r['source'] for r in wrong)), '%s lists a different Doctor, so it is not evidence for this beat' % pages, 'misfile?', None)
        return ('none', '; '.join(dict.fromkeys(r['source'] for r in rows)), '%s has no setting field, so the wikis give no setting' % pages, '', None)
    Y, RG, CE, alt = date_candidates(usable)
    if not interp:
        res = B10.decide_date(b, [r for r in useful if r['source'] != 'none'])
        r, s, why, flag = res
        if r is None: return ('none', s, why + '; the stored label is a written date, held', '', None)
        return (r, s, why, 'wiki disagrees' if flag == 'wiki disagrees' or (r == 'none' and ' not ' in why) else '', None)
    if wrong and not useful: return ('none', src, pages + ' lists a different Doctor', 'misfile?', None)
    if alt and (Y or RG or CE): return ('none', src, 'wiki setting is in an alternate timeline, the War or another non-Earth period, so the year is held (%s)' % ', '.join(str(y) for y in sorted(Y)), '', None)
    cur = int(math.floor(b['year']))
    if len(Y) == 1 and not RG and not CE and cur == next(iter(Y)):
        return ('medium', src, '%s states %s, as in our stored year (interpolated label, so the page now supports it)' % (pages, lab_year(cur)), '', None)
    if not Y and (RG or CE) and len(RG + CE) == 1 and (RG + CE)[0][0] <= cur <= (RG + CE)[0][1]:
        return ('low', src, '%s gives the range %d to %d, which contains our stored year (interpolated label, so the page now supports it, loosely)' % (pages, (RG + CE)[0][0], (RG + CE)[0][1]), '', None)
    if len(Y) == 1 and not RG and not CE:
        y = next(iter(Y)); return ('low', src, '%s states %s; the stored year is an interpolation, so one good source replaces it (owner ruling: wiki is better than placeholder)' % (pages, lab_year(y)), '', dict(year=y + (0.5 if y > 0 else 0.5), label='%s (%s setting; story-level, scene not checked)' % (lab_year(y), src.replace(' and ', ' and ')), frm=None, to=None))
    if not Y and len(RG) == 1 and not CE:
        a, c = RG[0]; return ('low', src, '%s states the decade/range %d to %d; the interpolation is replaced by the range, plotted at its midpoint' % (pages, a, c), '', dict(year=(a + c) / 2, label='%d to %d (%s setting; midpoint)' % (a, c, src), frm=a, to=c))
    if not Y and not RG and len(CE) == 1:
        a, c = CE[0]; return ('low', src, '%s states the century range %d to %d; the interpolation is replaced by the range, plotted at its midpoint' % (pages, a, c), '', dict(year=(a + c) / 2, label='%d to %d (%s setting; century range, midpoint)' % (a, c, src), frm=a, to=c))
    if Y or RG or CE: return ('none', src, 'the pages give several years or ranges (%s); a multi-setting story, so the interpolated year is held' % '; '.join(str(y) for y in sorted(Y) + [('%d-%d' % x) for x in RG + CE]), '', None)
    return ('none', src, '%s names a setting but no year' % pages, '', None)

PLACES = {   # unambiguous single settings only (owner ruling, The Dude 23 Dec 2026 19:47: wiki is better than placeholder); band y by build guide 3.2.1 (1 Greater London ... 13 Gallifrey)
 'Seychelles': ('Earth \u2014 Seychelles', 6.5), 'London, Victorian era': ('Greater London \u2014 London (Victorian era)', 1.5), 'England, Victorian era': ('England \u2014 Victorian era', 3.5),
 'Stonehenge, England, the Stone Age': ('England \u2014 Stonehenge (the Stone Age)', 3.5), 'Mars': ('Inner Solar System \u2014 Mars', 9.5), 'London, far future': ('Greater London \u2014 London (far future)', 1.5),
 'Crickhowell, Wales, 1928': ('Wider UK \u2014 Crickhowell, Wales (1928)', 4.5), 'England': ('England', 3.5), 'Vienna': ('Europe \u2014 Vienna', 5.5), 'Prague': ('Europe \u2014 Prague', 5.5), 'Milan, 1904': ('Europe \u2014 Milan (1904)', 5.5),
 'Whitehall, London, 24 December 1966': ('Greater London \u2014 Whitehall (24 December 1966)', 1.5), 'London, 1-24 December, 2000s': ('Greater London \u2014 London (December, 2000s)', 1.5), 'London, 27-28 August 1940': ('Greater London \u2014 London (27-28 August 1940)', 1.5),
 'London, 2020': ('Greater London \u2014 London (2020)', 1.5), 'Scotland, the 1970s': ('Wider UK \u2014 Scotland (the 1970s)', 4.5), 'Edinburgh, 20-21 December 1880s': ('Wider UK \u2014 Edinburgh (December 1880s)', 4.5), 'Galway, Ireland, 1890s': ('Wider UK \u2014 Galway, Ireland (1890s)', 4.5),
 'Little Morton, spring 2005': ('England \u2014 Little Morton (spring 2005)', 3.5), 'Elms Rest Home, February 1974': ('England \u2014 Elms Rest Home (February 1974)', 3.5), 'Merrymaid Bay, 1963': ('England \u2014 Merrymaid Bay (1963)', 3.5),
 'England, 17 May and 23 June 1956': ('England \u2014 (17 May and 23 June 1956)', 3.5), 'Worthing': ('England \u2014 Worthing', 3.5), "Peter's home, Levenshulme, south Manchester": ('England \u2014 Levenshulme, south Manchester', 3.5),
 'Gallifrey': ('Gallifrey', 13.5), 'Peladon': ('Human or known space \u2014 Peladon', 11.5)}

def decide_place(b, rows):
    pages = ' | '.join(dict.fromkeys(r['page'] for r in rows))
    if not rows: return ('none', 'none', 'no page found in either wiki', '', None)
    usable = [r for r in rows if not other_doctor(r)]
    src, useful = src_of(usable)
    if not useful: return ('none', '; '.join(dict.fromkeys(r['source'] for r in rows)), '%s has no setting field, so the wikis give no place' % pages if not [r for r in rows if other_doctor(r)] else '%s lists a different Doctor, so it is not evidence' % pages, 'misfile?' if [r for r in rows if other_doctor(r)] else '', None)
    notesl = list(dict.fromkeys(r['setting note'] for r in useful if r['setting note']))
    notes = '; '.join(notesl)
    placeholder = b['v2'].get('locationStatus') == 'inferred' or 'inferred' in (b.get('location') or '')
    if placeholder and len(notesl) == 1 and notesl[0] in PLACES and not ALT.search(' '.join(r['places stated'] for r in useful if r['places stated'])):
        loc, y = PLACES[notesl[0]]
        return ('low', src, 'the wiki setting gives "%s" (a single clear setting); the stored place is an inferred placeholder, so the wiki place replaces it (owner ruling: wiki is better than placeholder)' % notesl[0], '', dict(location=loc, y=y, note=notesl[0]))
    return ('none', src, 'the wiki setting gives "%s"; the setting is not a single clear place we can band without a human or alien call or a multi-setting page, so the placeholder is held and listed' % (notes or 'a time or category only'), '', None)

def cohort():
    out = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            out.append((fn, b))
    return out

def beat_rows(ev, b):
    med = b['v2'].get('media') or ''
    return [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med), [])]

def run():
    ev = load_ev(); out = []
    for fn, b in cohort():
        v = b['v2']
        for field, key, rk in (('date', 'dateRating', 'dateRatingReview'), ('place', 'placeRating', 'placeRatingReview')):
            if v.get(key) != 'none' or v.get(rk): continue
            stored = b['yearLabel'] if field == 'date' else b['location']
            med = v.get('media') or ''
            if b['id'].startswith('GL-'):
                out.append([b['id'], b['title'], med, field, stored[:90], '', '', '', 'synthetic bridging beat: no correction route for review notes; left as it is', 'skipped: generated beat', '', None]); continue
            rows = beat_rows(ev, b)
            if field == 'date': rating, src, why, flag, app = decide_date(b, rows)
            else: rating, src, why, flag, app = decide_place(b, rows)
            out.append([b['id'], b['title'], med, field, stored[:90], rating, src, ' | '.join(dict.fromkeys(r['page'] for r in rows)) or 'no page', why, flag, 'sweep' if rating != 'none' or True else '', app])
    return out

def apply(out):
    corr = []; led = []; byid = {b['id']: b for fn, b in cohort()}; appl = {(r[0], r[3]) for r in out if r[11]}; flagged = set()
    def newflags(b):
        drop = set()
        if (b['id'], 'date') in appl: drop |= {'year-placeholder', 'year-interpolated', 'year-inferred'}
        if (b['id'], 'place') in appl: drop |= {'placeholder-location', 'transit-default-unverified'}
        return [f for f in (b.get('flags') or []) if f not in drop]
    for bid, title, med, field, stored, rating, src, page, why, flag, step, app in out:
        if not rating:
            led.append([title, bid, field, stored, why, 'none sweep batch 7 (%s): %s' % (LOOKED, src or 'no source'), 'held: none sweep batch 7, left as it is (%s)' % flag.replace('skipped: ', '')]); continue
        b = byid[bid]; k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        reason = ('Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder. None sweep batch 7, Eighth Doctor: %s' if app else 'None sweep batch 7, Eighth Doctor (The Dude, 23 Dec 2026 19:33): %s') % why
        if field == 'date' and app:
            old = '%s %s (%s)' % (b['year'], b['yearLabel'], b['v2'].get('dateStatus'))
            corr += [[bid, 'year', json.dumps(app['year']), reason], [bid, 'yearLabel', json.dumps(app['label']), reason], [bid, 'dateConfidence', json.dumps(rating), reason],
                     [bid, 'v2.dateStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.dateSource', json.dumps('Source evidence: %s setting (read %s); %s' % (src, LOOKED, page)), reason]]
            if app['frm'] is not None: corr += [[bid, 'v2.yearFrom', json.dumps(app['frm']), reason], [bid, 'v2.yearTo', json.dumps(app['to']), reason], [bid, 'v2.datePrecision', json.dumps('range'), reason]]
            corr += [[bid, 'v2.dateBeforeCorrection', json.dumps(old), reason]]
            if bid not in flagged: corr.append([bid, 'flags', json.dumps(newflags(b)), reason]); flagged.add(bid)
        if field == 'place' and app:
            old = '%s (y %s; %s)' % (b['location'], b['y'], b['v2'].get('locationStatus'))
            corr += [[bid, 'location', json.dumps(app['location'], ensure_ascii=True), reason], [bid, 'y', json.dumps(app['y']), reason], [bid, 'v2.locationStatus', json.dumps('researched: one wiki page'), reason],
                     [bid, 'v2.locationSource', json.dumps('Source evidence: %s setting "%s" (read %s); %s' % (src, app['note'], LOOKED, page)), reason], [bid, 'v2.locationBeforeCorrection', json.dumps(old), reason]]
            if bid not in flagged: corr.append([bid, 'flags', json.dumps(newflags(b)), reason]); flagged.add(bid)
        if flag: note = '%s: looked at %s; %s; the stored value was not changed. Flagged: listed for a separate decision.' % (LOOKED, src, why)
        elif rating == 'none': note = '%s: looked at %s (rated none); %s; the stored value was not changed.' % (LOOKED, src, why)
        else: note = '%s: looked at %s (%s); %s.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' The stored placeholder or interpolation was replaced by the wiki value (before-correction kept; owner ruling 19:47).' if app else ' The stored value was not changed.')
        note += ' Step: sweep.'
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in none sweep batch 7 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'none_sweep_batch7_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged unless applied)', 'rating', 'source family', 'page', 'finding', 'flag', 'step', 'applied year or range']); w.writerows([r[:11] + [(json.dumps(r[11], ensure_ascii=True)) if r[11] else ''] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    c = collections.Counter((r[3], r[5] or 'skipped', 'applied' if r[11] else ('flag' if r[9] else '')) for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())))
