"""Unrated review, pilot batch 1 (The Dude, 22 Dec 2026 11:44; plan: docs/unrated_confidence_plan_v1.md, cleared by Chas on PR 137).
Scope: the beats of the First, Second, Fourteenth, Fifteenth and Sixteenth Doctors, the variants and the spin-offs whose v2.dateRating or v2.placeRating is "unknown" (148 beats on main after PR 139).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_pilot_batch1_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules (the plan's decision rules; the stored value never changes):
 DATE   stated year equals the stored year             -> medium (one source family; high needs a second family or the text itself)
        stored year inside a stated range, decade or century, or within 1% of a stated c. value of 10,000 or more -> low
        a stated year differs from the stored year      -> none, and flagged "wiki disagrees" (listed for a separate decision; never rated up)
        page found, no in-universe year                 -> none
 PLACE  a specific word of our location text is in the page's setting -> medium; only a region word (London, England, Europe, Wales, Ealing) -> low
        the page gives no place                         -> none
        the page gives a place our wording does not match -> skipped: stays unknown (the match needs reading, not guessing)
 SYNTHETIC GL- BEATS (made by the editor timeline migration; corrections cannot reach them) -> skipped: stay unknown
 NO PAGE RETRIEVED (not in the dump, site error)        -> skipped: stays unknown, never rated none ("an unavailable source is not a completed lookup")
Writes unrated_pilot_batch1_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their v2.*RatingReview notes: source, page, date looked at) and ledger rows. Only fields now "unknown" are touched.
Run from a worktree on main (before the pilot rows exist): python3 -I docs/research/unrated_pilot_batch1_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_01', 'doctor_02', 'doctor_14', 'doctor_15', 'doctor_16', 'variants_apocrypha', 'spinoffs']
LOOKED = '22 Dec 2026'
GEN = set('the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def toks(s): return {t for t in re.findall(r"[a-z]{3,}", (s or '').lower().replace('’', "'")) if t not in GEN}
def spans(s): return [tuple(int(x) for x in p.split('-')) for p in s.split(';') if p]

def load_evidence(path=R + 'unrated_pilot_batch1_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def story_medium(b, sibling_media):
    return b['v2'].get('media') or sibling_media.get((b['title']))

def decide_date(b, rows):
    """-> (rating or None for skip, source text, finding, flag)"""
    S = int(math.floor(b['year'])); best = None
    for r in rows:
        Y = {int(y) for y in r['years stated'].split(';') if y}; RG = spans(r['year ranges stated']); CE = spans(r['century ranges stated'])
        if S in Y: lvl, why = 'medium', '%s states %d' % (r['page'], S)
        elif any(a <= S <= c for a, c in RG + CE): lvl, why = 'low', '%s gives a range or decade that contains %d' % (r['page'], S)
        elif any(y >= 10000 and abs(S - y) / y < 0.01 for y in Y): lvl, why = 'low', '%s gives c. %s; stored %d is within 1%%' % (r['page'], '/'.join(str(y) for y in sorted(Y)), S)
        elif len(Y) > 1: lvl, why = 'multi', '%s states several years (%s), none of them %d: probably another setting of a multi-setting story' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        elif Y: lvl, why = 'conflict', '%s states %s, not %d' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        else: lvl, why = 'noyear', '%s gives no in-universe year' % r['page']
        rank = {'medium': 3, 'low': 2, 'conflict': 1, 'multi': 0.5, 'noyear': 0}[lvl]
        if best is None or rank > best[0]: best = (rank, lvl, r['source'], why)
    rank, lvl, src, why = best
    return {'medium': ('medium', src, why, ''), 'low': ('low', src, why, ''), 'noyear': ('none', src, why, ''), 'conflict': ('none', src, why + '; stored year not supported', 'wiki disagrees'), 'multi': (None, src, why + '; left unknown for a reading', 'skipped: multi-setting page')}[lvl]

def decide_place(b, rows):
    stored = toks(re.sub(r'\(.*?\)', '', b.get('location') or '')); best = None
    for r in rows:
        txt = r['places stated'] or r['setting note']
        pt = toks(txt); ov = stored & pt
        if not pt: lvl, why = 'noplace', '%s gives no place' % r['page']
        elif ov - REG: lvl, why = 'medium', '%s setting names %s' % (r['page'], ', '.join(sorted(ov - REG)))
        elif ov: lvl, why = 'low', '%s setting matches only the region (%s)' % (r['page'], ', '.join(sorted(ov)))
        else: lvl, why = 'nomatch', '%s names a place our wording does not match' % r['page']
        rank = {'medium': 3, 'low': 2, 'nomatch': 1.5, 'noplace': 1}[lvl]
        if best is None or rank > best[0]: best = (rank, lvl, r['source'], why)
    rank, lvl, src, why = best
    return {'medium': ('medium', src, why, ''), 'low': ('low', src, why, ''), 'noplace': ('none', src, why, ''), 'nomatch': (None, src, why + '; left unknown for a reading', 'skipped: place not matched')}[lvl]

def cohort():
    beats = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            beats.append((fn, b))
    media = {}
    for fn, b in beats:
        if b['v2'].get('media'): media.setdefault((fn, b['title']), b['v2']['media'])
    return [(fn, b, story_medium(b, {b['title']: media.get((fn, b['title']))})) for fn, b in beats if b['v2'].get('dateRating') == 'unknown' or b['v2'].get('placeRating') == 'unknown']

def run(write=True):
    ev = load_evidence(); out = []
    for fn, b, med in cohort():
        rows = [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med or ''), []) if r['source'] != 'none']
        for field, key, fnc in (('date', 'dateRating', decide_date), ('place', 'placeRating', decide_place)):
            if b['v2'].get(key) != 'unknown': continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-'): out.append([b['id'], b['title'], med or '', field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; the build has no correction route for it', 'skipped: synthetic beat']); continue
            if not rows: out.append([b['id'], b['title'], med or '', field, stored, '', '', '', 'no page retrieved on 22 Dec 2026 (not in the dump, or the TARDIS.wiki page did not load)', 'skipped: no page retrieved']); continue
            rating, src, why, flag = fnc(b, rows)
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    return out

def apply(out):
    corr = []; led = []
    for bid, title, med, field, stored, rating, src, page, why, flag in out:
        if not rating:
            led.append([title, bid, field, stored, why, 'unrated pilot batch 1 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated pilot, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review pilot batch 1 (The Dude, 22 Dec 2026; plan cleared on PR 137): %s' % why
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated pilot batch 1 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_pilot_batch1_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag']); w.writerows(out)
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
