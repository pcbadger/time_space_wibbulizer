"""None sweep batch 9: the Tenth Doctor file (The Dude, 23 Dec 2026 19:33: "Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats of data/doctor_10.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Those ratings were migrated from the legacy "inferred" / "interpolated" confidence (dateRatingBasis / placeRatingBasis say "not a fresh lookup"), so none meant "never looked", and the stored values are placeholders.
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the same medium, recorded in none_sweep_batch9_tenth_evidence_v1.csv (short facts only). The two wikis count as one source family (low is what a single reading gives; medium needs a stated year equal to a year written in our label).
Owner ruling (The Dude, 23 Dec 2026 19:47): "Wiki is better than placeholder", so a clear wiki date or place replaces an inferred placeholder (a place also takes its spatial band y from the wording).
Outcomes per field: (a) a source gives a single year for a placeholder date: one good source overrides an interpolated value (decision rule 1), so year and yearLabel are replaced (old label kept in v2.yearBeforeCorrection), rated low; a single decade is entered as a range (low); (b) a source disagrees with a specific stored value: stays none, flagged, question; (c) looked and found nothing: stays none, the review note now says what was looked at; (d) a place placeholder where the wiki names a place: stays none (no spatial band y is recalculated here), the note records the place and it is listed as a candidate; a wiki setting that is only the TARDIS matches the stored vortex band and is rated low.
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch9_tenth_v1.py"""
import csv, json, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILE = 'doctor_10'; LOOKED = '23 Dec 2026'; TAG = 'None sweep batch 9, Tenth Doctor (The Dude, 23 Dec 2026)'
KEY = {'date': 'dateRating', 'place': 'placeRating'}
APPLY_MIN, APPLY_MAX = -3000, 2999   # a single wiki year is entered only inside this span; anything else is listed for a ruling
def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('\u2019', "'").replace('&', 'and')).strip()
def need(b, f): v = b['v2']; return v.get(KEY[f]) == 'none' and not v.get(KEY[f] + 'Review')
def load_evidence():
    ev = collections.defaultdict(list)
    for r in csv.DictReader(open(R + 'none_sweep_batch9_tenth_evidence_v1.csv', encoding='utf-8')): ev[(norm(r['story']), r['medium'] or '')].append(r)
    return ev
def load_audit():
    a = collections.defaultdict(list)
    for r in csv.DictReader(open(R + 'none_sweep_batch9_two_wiki_audit_v1.csv', encoding='utf-8')): a[norm(r['story'])].append(r)
    return a
def cohort():
    beats = json.load(open(os.path.join(ROOT, 'data', FILE + '.json'), encoding='utf-8'))['beats']
    return beats, [b for b in beats if need(b, 'date') or need(b, 'place')]
def years_of(rows):
    Y = set(); RG = set(); CE = set()
    for r in rows:
        Y |= {int(y) for y in r['years stated'].split(';') if y}
        for p in r['year ranges stated'].split(';'):
            if p: a, c = p.split('-', 1) if not p.startswith('-') else (p[:p.index('-', 1)], p[p.index('-', 1) + 1:]); RG.add((int(a), int(c)))
        for p in r['century ranges stated'].split(';'):
            if p: CE.add(p)
    return Y, RG, CE
def pages_of(rows, audit):
    names = [r['page'] for r in rows]
    return names
import zlib
def other_doctors(rows):
    """a page that lists another Doctor besides the Tenth (a cameo or flashback page) is not applied without a ruling"""
    for r in rows:
        ds = [d for d in (r.get('doctors on page') or '').split(';') if d]
        if ds and ds != ['10']: return True
    return False
BANDS = [  # (band, prefix, keywords): the setting wording decides; 3 = England, 4 = wider UK, 5 = Europe, 6 = global Earth (docs/build_guide_general.md spatial bands)
 (1, 'Greater London', ('london', 'croydon', 'greenwich', 'powell estate', 'chiswick', 'ealing', 'shoreditch')),
 (3, 'England', ('england', 'yorkshire', 'new forest', 'salisbury plain', 'kent', 'cornwall', 'devon', 'norfolk', 'oxford', 'cambridge')),
 (4, 'United Kingdom', ('wales', 'scotland', 'aberdeen', 'edinburgh', 'cardiff', 'llanddeusant', 'northern ireland')),
 (5, 'Europe', ('france', 'bayeux', 'paris', 'switzerland', 'geneva', 'vienna', 'austria', 'italy', 'capri', 'rome', 'germany', 'spain', 'belgium', 'greece')),
 (6, 'Earth', ('united states', 'usa', 'nevada', 'las vegas', 'memphis', 'tennessee', 'america', 'china', 'ecuador', 'japan', 'india', 'egypt', 'africa')),
]
NOISE = re.compile(r'\b(\d{3,4}s?|\d+(st|nd|rd|th) century|century|summer|winter|spring|autumn|christmas|late|early|mid|various years|year that never was|the year that never was|\d+ and \d+ december|c\.)\b|[\d]', re.I)
def band_of(setting):
    """-> (band, prefix) when every segment of the wiki setting field is one clear Earth place in one band; else None"""
    segs = [x.strip() for x in re.split(r'[;,]', setting) if x.strip()]; found = set(); generic = False
    for sg in segs:
        low = sg.lower(); rest = NOISE.sub('', low).strip(' -')
        if not rest: continue
        if re.fullmatch(r'(the )?earth( era)?', rest): generic = True; continue
        hit = [(b, p) for b, p, kws in BANDS if any(re.search(r'\b' + re.escape(k) + r'\b', low) for k in kws)]
        if not hit: return None
        found |= set(hit)
    bands = {b for b, p in found}
    if not bands: return (6, 'Earth') if generic else None
    if bands == {1, 3}: return (1, 'Greater London')
    if len(bands) > 1: return None
    return next(iter(found))
def label_is_placeholder(lab): return bool(re.search(r'inferred|interpol|placeholder|unspecified|unknown', lab or '', re.I))
def decide_date(b, rows, nsame, st):
    """-> (rating or '', source, finding, flag, new)  new = None or dict(year, label, yearFrom, yearTo)"""
    lab = b.get('yearLabel') or ''; src = ' and '.join(sorted({r['source'] for r in rows})) or 'none'
    if not rows: return ('none', 'no page', st or 'no page found', 'no page', None)
    Y, RG, CE = years_of(rows); setting = '; '.join(r['setting note'] for r in rows if r['setting note'])
    pages = ' | '.join(r['page'] for r in rows)
    if not label_is_placeholder(lab):   # a specific stored label: compare, never replace
        LY = {int(m) for m in re.findall(r'(?<![\d,.])(\d{3,4})(?![\d,])', lab)}
        if Y & LY: return ('low', src, '%s states %s, as in our stored label' % (pages, '/'.join(str(y) for y in sorted(Y & LY))), '', None)
        if Y: return ('none', src, '%s states %s, not the year in our label (%s)' % (pages, ' and '.join(str(y) for y in sorted(Y)), lab[:40]), 'wiki disagrees', None)
        return ('none', src, '%s gives no in-universe year' % pages, '', None)
    if not Y and not RG and not CE:
        return ('none', src, '%s gives %s' % (pages, 'no in-universe year (setting: %s)' % setting[:80] if setting else 'no setting field, so no year'), '', None)
    if len(Y) == 1 and (RG or CE): return ('none', src, '%s gives %d and also a decade or century for another setting; stored placeholder kept' % (pages, next(iter(Y))), 'candidate: several years', None)
    if len(Y) == 1 and nsame == 1 and other_doctors(rows): return ('none', src, '%s gives %d but the page lists another Doctor (a cameo or flashback page); stored placeholder kept' % (pages, next(iter(Y))), 'candidate: other Doctor on page', None)
    if len(Y) == 1 and nsame == 1:
        y = next(iter(Y))
        if APPLY_MIN <= y <= APPLY_MAX:
            return ('low', src, '%s gives %d as the setting year; our stored date was an interpolated placeholder' % (pages, y), '', {'year': float(y), 'label': ('%d CE' % y if y > 0 else '%d BCE' % -y) + ' (wiki setting field; replaces an inferred placeholder)'})
        return ('none', src, '%s gives %s, outside the span entered without a ruling; stored placeholder kept' % (pages, y), 'candidate: year outside span', None)
    if len(Y) == 1 and nsame > 1: return ('none', src, '%s gives %s but the story has %d beats in this file, so one year is not entered for them without a ruling; stored placeholder kept' % (pages, next(iter(Y)), nsame), 'candidate: multi-beat story', None)
    if len(Y) > 1: return ('none', src, '%s states several years (%s): a multi-setting page; stored placeholder kept' % (pages, ' and '.join(str(y) for y in sorted(Y)[:6])), 'candidate: several years', None)
    if len(RG) == 1 and not Y and nsame == 1 and not re.search(r'\b(early|late|mid)\b', setting.lower()):
        a, c = next(iter(RG))
        if 0 < c - a <= 10: return ('low', src, '%s gives the decade %d to %d; entered as a range, plotted at its midpoint' % (pages, a, c), '', {'year': (a + c) / 2.0, 'label': '%ds (wiki setting field; replaces an inferred placeholder)' % a, 'yearFrom': a, 'yearTo': c})
    return ('none', src, '%s gives only a century or vague period (%s); stored placeholder kept' % (pages, setting[:80]), 'candidate: vague period', None)
def decide_place(b, rows, st, nsame_p=1):
    src = ' and '.join(sorted({r['source'] for r in rows})) or 'none'
    if not rows: return ('none', 'no page', st or 'no page found', 'no page', '')
    setting = '; '.join(dict.fromkeys(r['setting note'] for r in rows if r['setting note'])); pages = ' | '.join(r['page'] for r in rows)
    if not setting: return ('none', src, '%s gives no setting field, so no place' % pages, '', '')
    if re.fullmatch(r"(the )?(doctor's )?tardis( interior)?[ ,a-z]*", setting.strip().lower()) and b['y'] <= -3: return ('low', src, '%s setting gives only the TARDIS, which matches the stored vortex band (wording unchanged)' % pages, '', '')
    stored_ph = re.search(r'inferred|typical placement|unknown|placeholder|unspecified', b.get('location') or '', re.I)
    bo = band_of(setting)
    if stored_ph and bo and nsame_p == 1 and not other_doctors(rows):
        band, prefix = bo; y = round(band + 0.1 + (zlib.crc32(setting.encode('utf-8')) % 80) / 100.0, 3)
        return ('low', src, '%s setting field gives %s (spatial band %d); our stored place was an inferred placeholder (owner ruling 19:47: wiki is better than placeholder)' % (pages, setting[:80], band), '', json.dumps({'location': ('Earth \u2014 place not named in the wiki setting field (%s)' % setting[:60]) if re.fullmatch(r'(the )?earth(, [^,]*)?', setting.strip().lower()) else '%s \u2014 %s' % (prefix, setting[:80]), 'y': y}))
    if stored_ph and bo and (nsame_p > 1 or other_doctors(rows)): return ('none', src, '%s names %s; not entered (%s); stored placeholder kept' % (pages, setting[:100], 'the story has several beats in this file' if nsame_p > 1 else 'the page lists another Doctor'), 'candidate: place (not applied)', '')
    if stored_ph: return ('none', src, '%s names %s; no single clear Earth place or band (unnamed or alien setting needs a human or alien call), so the stored placeholder is kept' % (pages, setting[:100]), 'candidate: place (needs a call)', setting[:130])
    return ('none', src, '%s names %s; our stored place is not a placeholder and is not changed' % (pages, setting[:100]), 'wiki disagrees' if not re.search(re.escape(setting[:12]), b.get('location') or '', re.I) else '', setting[:130])
def run():
    ev = load_evidence(); aud = load_audit(); beats, co = cohort(); out = []; cand = []
    count = collections.Counter(re.sub(r'\s*\[.*', '', x['title']).strip() for x in beats)
    for b in co:
        t = re.sub(r'\s*\[.*', '', b['title']).strip(); med = b['v2'].get('media') or ''
        rows = ev.get((norm(t), med), []); a = aud.get(norm(t), [])
        nopage = next((x['note (short facts only)'] for x in a if x['verdict'] == 'no page'), '')
        for f in ('date', 'place'):
            if not need(b, f): continue
            stored = b['yearLabel'] if f == 'date' else b['location']
            if f == 'date': r, src, why, flag, new = decide_date(b, rows, count[t], nopage); extra = ''
            else: r, src, why, flag, extra = decide_place(b, rows, nopage, count[t]); new = None
            if not rows and nopage: why = nopage
            out.append([b['id'], b['v2'].get('btId', ''), b['title'], med, f, stored[:90], r, src, why, flag, json.dumps(new) if new else (extra if extra.startswith('{"') else '')])
            if flag.startswith('candidate: place') or flag == 'wiki disagrees' and f == 'place': cand.append([b['id'], b['v2'].get('btId', ''), b['title'], med, stored[:70], extra])
    return out, cand
def step_of(r): return 'sweep'
def apply(out):
    corr = []; seen = set()
    for bid, bt, title, med, f, stored, rating, src, why, flag, new in out:
        reason = '%s: %s' % (TAG, ('Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder; ' if new else '') + why)
        key = 'v2.' + KEY[f]
        if new and f == 'place':
            n = json.loads(new)
            corr += [[bid, 'location', json.dumps(n['location']), reason], [bid, 'y', json.dumps(n['y']), reason], [bid, 'v2.locationBeforeCorrection', json.dumps(stored), reason],
                     [bid, 'v2.locationStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.locationSource', json.dumps('%s (setting field), read 23 Dec 2026' % src), reason]]
        elif new:
            n = json.loads(new)
            corr += [[bid, 'year', json.dumps(n['year']), reason], [bid, 'yearLabel', json.dumps(n['label']), reason], [bid, 'v2.yearBeforeCorrection', json.dumps(stored), reason],
                     [bid, 'v2.dateStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.dateSource', json.dumps('%s (setting field), read 23 Dec 2026' % src), reason]]
            if 'yearFrom' in n: corr += [[bid, 'v2.yearFrom', json.dumps(n['yearFrom']), reason], [bid, 'v2.yearTo', json.dumps(n['yearTo']), reason], [bid, 'v2.datePrecision', json.dumps('range'), reason]]
        if rating == 'low' and not new: how = 'rated low'
        else: how = 'rated ' + rating
        if new: note = '%s: looked at %s (one source family, so low is the most one reading gives); %s; the placeholder (%s) is replaced under the owner ruling "wiki is better than placeholder" (The Dude, 23 Dec 2026 19:47), old value kept in v2.%sBeforeCorrection. Step: sweep.' % (LOOKED, src, why, stored[:50], 'location' if f == 'place' else 'year')
        elif src == 'no page': note = '%s: looked for a page in the Tardis Wiki local dump and at TARDIS.wiki (rated none); %s; the stored value was not changed. Step: sweep.' % (LOOKED, why)
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s Step: sweep.' % (LOOKED, src, how, why, ' Flagged: the source disagrees with the stored value; listed for a ruling.' if flag == 'wiki disagrees' else '')
        corr += [[bid, key, json.dumps(rating), reason], [bid, key + 'Review', json.dumps(note), reason]]
    return corr
if __name__ == '__main__':
    out, cand = run()
    with open(R + 'none_sweep_batch9_tenth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id', 'BT ID', 'story', 'medium', 'field', 'stored value (unchanged unless replaced)', 'rating', 'source family', 'finding', 'flag', 'replacement']); w.writerows(out)
    with open(R + 'none_sweep_batch9_tenth_place_candidates_v1.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id', 'BT ID', 'story', 'medium', 'stored place (placeholder)', 'place the wiki setting field gives']); w.writerows(cand)
    corr = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerows(corr)
    c = collections.Counter((r[4], r[6], 'replaced' if r[10] else '') for r in out)
    print(len(out), 'decisions;', len(corr), 'rows;', dict(sorted(c.items())), '; flags', collections.Counter(r[9] for r in out))
