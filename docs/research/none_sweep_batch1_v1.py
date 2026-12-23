"""None sweep batch 1: the First, Second, Fourteenth, Fifteenth and Sixteenth Doctor files (The Dude, 23 Dec 2026, 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: the beats whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Those "none"s were migrated from the legacy "inferred" confidence and were never looked at.
Sources, both wikis (one source family): TARDIS.wiki (MediaWiki API wikitext read 23 Dec 2026 through the Composio proxy: infobox setting and "Stories set in" categories) and the Tardis Wiki local dump. Evidence, short facts only, is in none_sweep_batch1_evidence_v1.csv.
Rules: stored data is never changed here. A source that gives a value for an inferred placeholder, or disagrees with a stored value, leaves the rating none, says so in the review note and is listed as a question for The Dude (questions are collected into one PR, not this one). A stored value the page agrees with is rated low (one source family). Nothing found: stays none, and the review note now says it was looked at.
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch1_v1.py"""
import csv, json, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = [('doctor_01', 'First Doctor'), ('doctor_02', 'Second Doctor'), ('doctor_14', 'Fourteenth Doctor'), ('doctor_15', 'Fifteenth Doctor'), ('doctor_16', 'Sixteenth Doctor')]
LOOKED = '23 Dec 2026'
PLACEHOLDER_DATE = re.compile(r'inferred, not a story date|interpolated|inferred: same year|placeholder', re.I)
PLACEHOLDER_PLACE = re.compile(r'^Unknown location \(inferred|^Alien world / space \(unnamed\)|^Outer solar system$|^Int$|^Unnamed planet', re.I)
GEN = set('the and planet unnamed earth space station base city world england london greater doctor tardis orbit alien north west'.split())

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def toks(s): return {t for t in re.findall(r"[a-z]{3,}", (s or '').lower().replace('’', "'")) if t not in GEN}
def base(t): return re.sub(r'\s*\([^()]*\)\s*$', '', t).strip()

def load_pages(path=R + 'none_sweep_batch1_evidence_v1.csv'):
    ev = collections.defaultdict(list)
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev[norm(r['story'])].append(r)
    return ev

def cohort():
    out = []
    for fn, doc in FILES:
        p = os.path.join(ROOT, 'data', fn + '.json')
        if not os.path.exists(p): continue
        x = json.load(open(p, encoding='utf-8')); bs = x if isinstance(x, list) else x['beats']
        for b in bs:
            v = b.get('v2') or {}
            d = v.get('dateRating') == 'none' and not v.get('dateRatingReview'); pl = v.get('placeRating') == 'none' and not v.get('placeRatingReview')
            if d or pl: out.append((fn, doc, b, d, pl))
    return out

def pick(rows, doc):
    """rows of one story title: prefer the page whose Doctor matches the file's Doctor; return (rows, doctor_mismatch)"""
    if not rows: return [], False
    m = [r for r in rows if r['doctor'] and doc.split()[0] in r['doctor']]
    if m: return m, False
    nodoc = [r for r in rows if not r['doctor']]
    if nodoc and len(rows) == len(nodoc): return rows, False
    return rows, True

def year_note(r):
    bits = []
    if r['years stated']: bits.append('year(s) ' + r['years stated'].replace(';', ', '))
    if r['century ranges stated']: bits.append('century ' + r['century ranges stated'].replace(';', ', '))
    return ' and '.join(bits)

def decide(b, field, rows, mismatch, doc):
    r = decide0(b, field, rows, mismatch, doc)
    if mismatch and rows:
        ld = ' / '.join(dict.fromkeys(x['doctor'] for x in rows if x['doctor']))
        r = (r[0], '[the page lists %s, while this beat sits in the %s file: a cameo or flashback portion, or misfiled?] ' % (ld, doc) + r[1], (r[2] + '; ' if r[2] else '') + 'doctor mismatch', r[3])
    return r

def decide0(b, field, rows, mismatch, doc):
    """-> (rating, finding, flag, proposed)"""
    lab = b.get('yearLabel') or '' if field == 'date' else b.get('location') or ''
    ph = bool(PLACEHOLDER_DATE.search(lab)) if field == 'date' else bool(PLACEHOLDER_PLACE.search(lab))
    srcs = ' and '.join(sorted({r['source'].split(' (')[0] for r in rows}))
    pages = ' | '.join(dict.fromkeys(r['page'] for r in rows))
    if not rows: return ('none', 'no page found under this title (TARDIS.wiki API reported the title missing for the suffixes tried; no Tardis Wiki dump page)', '', '')
    if field == 'date':
        yrs = sorted({y for r in rows for y in r['years stated'].split(';') if y}); cen = sorted({c for r in rows for c in r['century ranges stated'].split(';') if c})
        if not yrs and not cen: return ('none', '%s gives no in-universe date' % pages, '', '')
        stated = ' and '.join(([ 'year(s) ' + ', '.join(yrs)] if yrs else []) + (['century ' + ', '.join(cen)] if cen else []))
        if ph: return ('none', '%s gives %s; our stored date is an inferred placeholder, not a story date, so it is not supported' % (pages, stated), 'wiki gives a value', stated)
        return ('none', '%s gives %s; our stored label %s is not a year the page states' % (pages, stated, lab[:60]), 'wiki differs', stated)
    pl = '; '.join(dict.fromkeys(x.strip() for r in rows if r['places stated'] for x in re.split(r';', r['places stated']) if x.strip()))
    if not pl: return ('none', '%s gives no setting place' % pages, '', '')
    if ph: return ('none', '%s names %s; our stored place is an inferred placeholder, not supported' % (pages, pl[:140]), 'wiki gives a value', pl[:140])
    ov = toks(re.sub(r'\(.*?\)', '', lab)) & toks(pl)
    if ov: return ('low', '%s setting names %s, consistent with our stored place; one source family, so low' % (pages, ', '.join(sorted(ov))), '', '')
    return ('none', '%s names %s; our wording (%s) does not match' % (pages, pl[:120], lab[:50]), 'wiki differs', pl[:140])


# OWNER RULING (The Dude, 23 Dec 2026 19:47): "Wiki is better than placeholder". Where a page gives an unambiguous date or place and the stored value is an inferred placeholder, the page value is applied as a correction (before-correction fields keep the old value) and the field is rated low (one source family).
# Unambiguous = one clear setting, not a multi-setting page, not a cameo/flashback page that lists another Doctor, no band call needed. Everything else stays a question.
# date: (year, from, to, label basis);  range = a century or decade written on the page (plotting year = midpoint, as in the century-range convention)
DATE_APPLY = {
 'BT-000597': (1450.5, 1401, 1500, 'the 15th century', 'category "Stories set in the 15th century"'),
 'BT-000799': (2114.5, None, None, '2114 CE', 'infobox setting "Tiestus, July 2114"'),
 'BT-000800': (2114.5, None, None, '2114 CE', 'infobox setting "Tiestus, July 2114"'),
 'BT-001186': (2009.0, None, None, '2009 CE', 'infobox setting "London, 2009"'),
 'BT-001203': (2150.5, 2101, 2200, 'early 22nd century', 'infobox setting "Space Station Artemis, early 22nd century"'),
 'BT-001238': (1963.0, None, None, '1963 CE', 'infobox setting "Simulated Earth, 1963"'),
 'BT-001239': (1963.45, None, None, '1963 CE', 'infobox setting "Simulated Earth, 1963" (June)'),
 'BT-001240': (1963.0, None, None, '1963 CE', 'infobox setting "England, 1963"'),
 'BT-001097': (1974.5, 1970, 1979, 'the 1970s', 'infobox setting "England, 1970s"'),
 'BT-006700': (2023.0, None, None, '2023 CE', 'infobox setting "London, 2023"'),
 'BT-006729': (1937.0, None, None, '1937 CE', 'infobox setting "Syracuse University, New York, USA, 1937"'),
 'BT-006732': (2050.5, 2001, 2100, 'the 21st century', 'infobox setting "Olympic National Park, Washington state, 21st century"'),
 'BT-006750': (1963.0, None, None, '1963 CE', 'infobox setting "London, 1963, Abbey Road Studios"'),
 'BT-006792': (1977.0, None, None, '1977 CE', 'infobox setting "New York, 1977"'),
 'BT-006798': (1928.33, None, None, '30 April 1928 CE', 'infobox setting "Montmartre, Paris, France, 30 April 1928"'),
 'BT-006799': (2025.39, None, None, '24 May 2025 CE', 'infobox setting "London, 24 May 2025"'),
 'BT-006760': (1850.5, 1801, 1900, 'the 19th century', 'infobox setting "Copenhagen and the Faroe Islands, June 19th century"'),
}
# place: (location text, token used to find the band coordinate y of beats already placed in the same place, basis)
PLACE_APPLY = {
 'BT-000624': ('Gallifrey', 'Gallifrey', 'infobox setting "Gallifrey"'),
 'BT-001014': ('England \u2014 an English village', 'England', 'infobox setting "English village"'),
 'BT-001081': ('USA \u2014 Summer Park Mall (1986)', 'USA', 'infobox setting "Summer Park Mall, USA, 1986"'),
 'BT-001224': ('England', 'England', 'infobox setting "England, 1877 and 1951"'),
 'BT-001377': ('Cornwall, England \u2014 an unnamed island', 'England', 'infobox setting "An unnamed island in Cornwall, 1957"'),
 'BT-006729': ('New York, USA \u2014 Syracuse University', 'USA', 'infobox setting "Syracuse University, New York, USA, 1937"'),
 'BT-006750': ('London, England \u2014 Abbey Road Studios', 'London', 'infobox setting "London, 1963, Abbey Road Studios"'),
 'BT-006751': ('Brighton, England', 'Brighton', 'infobox setting "Brighton"'),
 'BT-006792': ('New York, USA', 'USA', 'infobox setting "New York, 1977"'),
 'BT-006797': ('London, England \u2014 BBC Television Centre', 'London', 'infobox setting "BBC Television Centre, 1979"'),
 'BT-000822': ('Truro, Cornwall, England \u2014 Research Base Truro', 'England', 'infobox setting "Research Base Truro"'),
}
RULING = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder'

def band_y(token, beats):
    """median y of the beats already placed at the same place (Earth bands, 0 <= y < 3; Gallifrey 13 to 14), as the build's own bandBasis does"""
    ys = sorted(b['y'] for b in beats if token.lower() in (b.get('location') or '').lower() and isinstance(b.get('y'), (int, float)) and ((token == 'Gallifrey' and 13 <= b['y'] < 14) or (token != 'Gallifrey' and 0 <= b['y'] < 3)))
    return (round(ys[len(ys) // 2], 3), len(ys)) if ys else (None, 0)

HAND = {}   # (beat id, field) -> (rating, finding, flag)

def run():
    ev = load_pages(); out = []
    for fn, doc, b, d, pl in cohort():
        t = re.sub(r'\s*\[.*', '', b['title']).strip()
        bm = (b.get('v2') or {}).get('media')
        cand = [r for r in ev.get(norm(t), []) if not bm or not r['medium'] or bm == r['medium'] or bm in ('Prose', 'Other', 'Interactive') or r['medium'] == 'Prose']
        rows, mm = pick(cand, doc)
        for field, on in (('date', d), ('place', pl)):
            if not on: continue
            stored = b.get('yearLabel') if field == 'date' else b.get('location')
            if (b['id'], field) in HAND:
                rating, finding, flag = HAND[(b['id'], field)]; prop = ''
            else:
                rating, finding, flag, prop = decide(b, field, rows, mm, doc)
            btid = (b.get('v2') or {}).get('btId') or b.get('btId') or ''
            if rating == 'none' and 'wiki gives a value' in flag and 'doctor mismatch' not in flag and ((field == 'date' and btid in DATE_APPLY) or (field == 'place' and btid in PLACE_APPLY)):
                rating, flag = 'low', 'applied'; finding = 'page value applied over an inferred placeholder (owner ruling 23 Dec 2026 19:47): ' + finding.split('; our stored')[0]
            out.append([b['id'], (b.get('v2') or {}).get('btId') or b.get('btId') or '', b['title'], (b.get('v2') or {}).get('media') or '', field, (stored or '')[:90], rating, 'TARDIS.wiki and Tardis Wiki dump (one source family)', ' | '.join(dict.fromkeys(r['page'] for r in rows)), finding, flag, prop, fn])
    return out

def all_beats():
    bs = []
    for fn in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        if fn.endswith('.json') and fn != 'manifest.json': bs += json.load(open(os.path.join(ROOT, 'data', fn), encoding='utf-8'))['beats']
    return bs

def apply(out):
    corr = []; led = []; ALL = all_beats(); BY = {b['id']: b for b in ALL}
    for bid, bt, title, med, field, stored, rating, src, page, why, flag, prop, fn in out:
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if flag == 'applied':
            b = BY[bid]; v = b['v2']; R = RULING + '; ' + why; add = []
            if field == 'date':
                yr, a, z, lab, basis = DATE_APPLY[bt]
                newlab = '%s (TARDIS.wiki %s%s)' % (lab, basis, '; range %d to %d, midpoint %s' % (a, z, yr) if a else '')
                add += [[bid, 'year', json.dumps(yr), R], [bid, 'yearLabel', json.dumps(newlab), R], [bid, 'v2.yearBeforeCorrection', json.dumps(b.get('yearLabel')), R], [bid, 'v2.dateStatus', json.dumps('wiki: owner ruling "wiki is better than placeholder" (The Dude 23 Dec 2026)'), R]]
                if a: add += [[bid, 'v2.yearFrom', json.dumps(a), R], [bid, 'v2.yearTo', json.dumps(z), R], [bid, 'v2.datePrecision', json.dumps('range'), R]]
                what = 'the stored inferred date (%s) is replaced by %s' % ((b.get('yearLabel') or '')[:40], newlab)
            else:
                loc, tok, basis = PLACE_APPLY[bt]; y, n = band_y(tok, ALL)
                add += [[bid, 'location', json.dumps(loc), R], [bid, 'v2.locationBeforeCorrection', json.dumps(b.get('location')), R], [bid, 'y', json.dumps(y), R], [bid, 'v2.locationStatus', json.dumps('wiki: owner ruling "wiki is better than placeholder" (The Dude 23 Dec 2026)'), R]]
                what = 'the stored inferred place (%s) is replaced by %s, band coordinate y %s (median of %d beats already placed at %s)' % ((b.get('location') or '')[:40], loc, y, n, tok)
            note = '%s: looked at TARDIS.wiki and the Tardis Wiki local dump (one source family, so low is the most it can give); %s; applied under the owner ruling "wiki is better than placeholder" (The Dude, 19:47). The earlier value is kept in the before-correction field. Step: none sweep (wikis).' % (LOOKED, what)
            add += [[bid, k, json.dumps('low'), R], [bid, k + 'Review', json.dumps(note), R]]
            corr += add; led.append([title, bid, field, stored, why, src, 'none sweep batch 1 (applied, rating low)']); continue
        note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, 'TARDIS.wiki and the Tardis Wiki local dump', 'one source family, so low is the most it can give' if rating == 'low' else 'rated none', why, ' Flagged: listed as a question for The Dude (separate PR).' if flag else '')
        note += ' Step: none sweep (wikis).'
        reason = 'None sweep batch 1, First/Second/Fourteenth/Fifteenth Doctors (The Dude, 23 Dec 2026, "run through the sources"): %s' % why
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, 'none sweep batch 1 (rating %s)' % rating])
    return corr, led

if __name__ == '__main__':
    out = run()
    H = ['beat id', 'BT ID', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'proposed value from the page', 'file']
    with open(R + 'none_sweep_batch1_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(H); w.writerows(out)
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    c = collections.Counter((r[4], r[6], bool(r[10])) for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())))
