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
            out.append([b['id'], (b.get('v2') or {}).get('btId') or b.get('btId') or '', b['title'], (b.get('v2') or {}).get('media') or '', field, (stored or '')[:90], rating, 'TARDIS.wiki and Tardis Wiki dump (one source family)', ' | '.join(dict.fromkeys(r['page'] for r in rows)), finding, flag, prop, fn])
    return out

def apply(out):
    corr = []; led = []
    for bid, bt, title, med, field, stored, rating, src, page, why, flag, prop, fn in out:
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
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
