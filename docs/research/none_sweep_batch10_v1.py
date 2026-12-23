"""None sweep batch 10: the Eleventh Doctor (The Dude, 23 Dec 2026, 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: the beats of data/doctor_11.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Those "none" ratings were migrated from the legacy "inferred" confidence and were never looked at (the value is a placeholder or interpolation). This pass does the lookup and records it.
Sources: the Tardis Wiki local dump (infobox setting field) and TARDIS.wiki (infobox setting read through its MediaWiki API on 23 Dec 2026), both recorded as short facts in none_sweep_batch10_evidence_v1.csv. The two wikis are one source family (ceiling medium).
Outcomes per field: (a) a page supports the stored value: rated low or medium, review note says so; (b) a page disagrees with a stored value that was a real value: stays none, the contradiction is in the review note (and goes to the owner questions file, not this PR); (c) looked and nothing usable: stays none, the review note now says it was looked at (none = looked, found nothing); (d) the stored date is an interpolation and a page gives one plain year for the story: the date is replaced (before-value kept in v2.yearBeforeCorrection) and rated low (owner ruling 23 Dec 19:47: the wiki is better than a placeholder); (p) the same for a placeholder place when the page gives one clear Earth or TARDIS place (location and band coordinate set, before-value kept in v2.locationBeforeCorrection, rated low).
Places that are placeholders and not one clear Earth or TARDIS place (planets, ships, stations, several places) stay as they are; the wiki place is in the review note and the decisions file for a separate ruling.
Run from a clean worktree on main: GL_REPO=$PWD python3 -I docs/research/none_sweep_batch10_v1.py"""
import csv, importlib.util, json, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_11']
TAG = 'none_sweep_batch10'
LOOKED = '23 Dec 2026'
spec = importlib.util.spec_from_file_location('b12', R + 'unrated_batch12_eleventh_v1.py'); B12 = importlib.util.module_from_spec(spec); spec.loader.exec_module(B12)
norm, toks = B12.norm, B12.toks
INFER = re.compile(r'inferred|interpolat|placeholder|unspecified|typical placement|not a story date|\bTBC\b', re.I)
PLACEHOLDER = re.compile(r'^Unknown location|\(inferred|typical placement', re.I)

LON = ('london', 'hackney', 'whitechapel', 'scotland yard', 'parliament hill', 'albert square')
ENG = ('england', 'leeds', 'birmingham', 'leadworth', 'hampshire', 'sutton mallet', 'skelsdale')
UKO = ('scotland', 'wales', 'edinburgh', 'britain', 'united kingdom', 'barry island', 'uk hospital')
EUR = ('france', 'denmark', 'italy', 'alps', 'mediterranean')
ERT = ('new york', 'texas', 'egypt', 'australia', 'casablanca', 'detroit', 'los angeles', 'memphis', 'dubai', 'japan', 'peru', 'arctic', 'antarctica', 'sahara', 'deadwood', 'california', 'united states', 'babylon', 'amazon', 'north pole')

def classify(rows):
    """One clear Earth or TARDIS place from the wiki setting, else None: (location text, y). Anything with several places, a planet, ship or station, or an unknown place is not classified (owner ruling 19:47: only when unambiguous)."""
    items = set()
    for r in rows:
        for it in re.split(r';\s*', r['places stated'] or ''):
            it = re.sub(r'^(the|a)\s+', '', it.strip(), flags=re.I)
            it = re.sub(r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\b', '', it, flags=re.I).strip()
            if it and it.lower() not in ('earth', 'tardis', 'the tardis', 'christmas', 'halloween', 'july', 'september', 'epcount = 1', 'november', 'january', 'february', 'march', 'april', 'may', 'june'): items.add(it)
    if len({norm(i) for i in items}) > 1: return None
    txt = ' '.join(r['setting note'] for r in rows).lower()
    if not items:
        return ('The TARDIS (Vortex)', None) if re.search(r"doctor's tardis|^the tardis|\btardis\b", txt) and len(rows) and not re.search(r'earth|london|planet', txt) else None
    it = next(iter(items)); lo = it.lower()
    if any(k in lo for k in LON): return (it + ', London, England' if 'london' not in lo else it, 1.5)
    if any(k in lo for k in ENG): return (it + (', England' if 'england' not in lo else ''), 3.5)
    if any(k in lo for k in UKO): return (it, 4.5)
    if any(k in lo for k in EUR): return (it, 5.5)
    if any(k in lo for k in ERT): return (it + (', Earth' if lo not in ('earth',) else ''), 6.5)
    return None

def evidence():
    ev = {}
    for r in csv.DictReader(open(R + TAG + '_evidence_v1.csv', encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def cohort():
    out = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            v = b['v2']
            f = [k for k, rk in (('date', 'dateRating'), ('place', 'placeRating')) if v.get(rk) == 'none' and not v.get(rk + 'Review')]
            if f: out.append((fn, b, f))
    return out

def wiki_names(rows):
    s = []
    for r in rows:
        n = 'Tardis Wiki (local dump)' if r['source'].startswith('Tardis') else 'TARDIS.wiki'
        if n not in s: s.append(n)
    return ' and '.join(s)

def decide(b, field, rows):
    """-> (outcome, rating, source, finding, override) ; outcome a/b/c/d"""
    allrows = rows; rows = [r for r in rows if (r['setting note'] or '').strip()]
    if not rows:
        if allrows: return ('c', 'none', 'Tardis Wiki (local dump)', '%s has no setting field in the infobox and TARDIS.wiki gave no setting for this title, so there was nothing to compare' % ' | '.join(dict.fromkeys(r['page'] for r in allrows)), None)
        return ('c', 'none', 'Tardis Wiki (local dump) and TARDIS.wiki', 'no page found: not in the dump, and TARDIS.wiki has no page with a setting under the usual title suffixes for this medium (its MediaWiki API reports those titles missing or the setting field empty)', None)
    src = wiki_names(rows)
    pages = ' | '.join(dict.fromkeys(r['page'] for r in rows))
    if field == 'date':
        lab = b.get('yearLabel') or ''
        if INFER.search(lab):
            ys = {int(y) for r in rows for y in r['years stated'].split(';') if y}
            rg = [r for r in rows if r['year ranges stated'] or r['century ranges stated']]
            if len(ys) == 1 and not rg and not any('page summary' in r['source'] for r in rows):
                y = ys.pop(); return ('d', 'low', src, '%s gives %d for the story; our stored date was an interpolation (%s), and the wiki is better than a placeholder (The Dude, 19:47), so the page replaces it' % (pages, y, lab[:40]), y)
            if not ys and len(rg) == 1 and len(set(r['year ranges stated'] + '|' + r['century ranges stated'] for r in rows)) == 1:
                a, c = [int(x) for x in (rg[0]['year ranges stated'] or rg[0]['century ranges stated']).split(';')[0].split('-')]
                if (a, c) != (2001, 2100) and c - a in (9, 99): return ('e', 'low', src, '%s gives the range %d to %d for the story; our stored date was an interpolation, so the page replaces it as a range, plotted at the midpoint (decision rule 1; ranges from a valid source raise confidence, The Dude 21 Dec)' % (pages, a, c), (a, c))
            if ys or rg: return ('c', 'none', src, '%s gives %s; our stored date is an interpolation, left unchanged because the page gives several years or a range (not one plain year)' % (pages, ' / '.join(str(y) for y in sorted(ys)) or 'a range'), None)
            return ('c', 'none', src, '%s gives no in-universe year; our stored date is an interpolation' % pages, None)
        rating, s2, why, flag = B12.decide_date(b, rows)
        if rating in ('medium', 'low'): return ('a', rating, src, why, None)
        if flag == 'wiki disagrees': return ('b', 'none', src, why, None)
        if rating == 'none': return ('c', 'none', src, why, None)
        return ('c', 'none', src, why + '; not decided (the page gives several settings or only a summary)', None)
    # place
    loc = b.get('location') or ''
    rating, s2, why, flag = B12.decide_place(b, rows)
    if rating in ('medium', 'low'): return ('a', rating, src, why, None)
    if rating == 'none': return ('c', 'none', src, why, None)
    places = '; '.join(dict.fromkeys(r['places stated'] or r['setting note'] for r in rows))[:160]
    if PLACEHOLDER.search(loc):
        cl = classify(rows)
        if cl and cl[0] != 'The TARDIS (Vortex)': return ('p', 'low', src, '%s gives %s as the single clear setting; our stored place is a placeholder, and the wiki is better than a placeholder (The Dude, 19:47), so the page replaces it' % (pages, cl[0]), cl)
        if cl: return ('p', 'low', src, '%s gives the TARDIS as the only setting; our stored place is a placeholder in the Vortex band, replaced by the wiki wording (The Dude, 19:47), band unchanged' % pages, (cl[0], None))
        return ('c', 'none', src, '%s gives %s; our stored place is a placeholder, so it is left unchanged: the page gives several places, or a planet, ship or place we cannot place in a band without a human or alien call; listed for a separate ruling' % (pages, places), None)
    return ('b', 'none', src, '%s gives %s, which our stored place wording does not match' % (pages, places), None)

def run():
    ev = evidence(); out = []
    for fn, b, fields in cohort():
        med = b['v2'].get('media') or ''
        base = norm(re.sub(r'\s*\[.*', '', b['title']))
        rows = ev.get((base, med), [])
        for field in fields:
            stored = b.get('yearLabel') if field == 'date' else b.get('location')
            if b['id'].startswith('GL-'):
                out.append([b['id'], b['title'], med, field, (stored or '')[:90], 'c', 'none', '', 'synthetic bridging beat made by the timeline migration: no correction route for review notes, left as it is', '', None]); continue
            o, rt, src, why, ov = decide(b, field, rows)
            out.append([b['id'], b['title'], med, field, (stored or '')[:90], o, rt, src, why, '' if o != 'b' else 'wiki disagrees', ov])
    return out

def step_of(o): return 'sweep' if o in ('a', 'd', 'e', 'p') else 'sweep (looked)'

def note(row):
    bid, title, med, field, stored, o, rt, src, why, flag, ov = row
    k = 'dateRating' if field == 'date' else 'placeRating'
    srcs = src or 'the Tardis Wiki local dump and TARDIS.wiki'
    if o in ('a', 'd', 'e', 'p'): t = '%s: looked at %s (%s); %s; %s' % (LOOKED, srcs, 'one source family, so medium is the most it can give' if rt == 'medium' else 'rated ' + rt, why, 'the stored value was replaced and the earlier value kept in v2.%sBeforeCorrection.' % ('location' if o == 'p' else 'year') if o in ('d', 'e', 'p') else 'the stored value was not changed.')
    elif o == 'b': t = '%s: looked at %s (rated none); %s; the stored value was not changed. Flagged: the source disagrees with the stored value, listed for the owner.' % (LOOKED, srcs, why)
    else: t = '%s: looked at %s (rated none); %s; the stored value was not changed.' % (LOOKED, srcs, why)
    return t + ' Step: %s.' % step_of(o)

def apply(out):
    corr = []
    for row in out:
        bid, title, med, field, stored, o, rt, src, why, flag, ov = row
        if bid.startswith('GL-'): continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        reason = 'None sweep batch 10, Eleventh Doctor (The Dude, 23 Dec 2026, 19:33; ladder amended on PR 144)%s: %s' % ('; owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder' if o in ('d', 'p') else '', why)
        if o == 'p':
            b = BEATS[bid]; loc, yy = ov
            corr += [[bid, 'v2.locationBeforeCorrection', json.dumps(b.get('location')), reason], [bid, 'location', json.dumps(loc), reason]]
            if yy is not None: corr += [[bid, 'y', json.dumps(float(yy)), reason]]
            corr += [[bid, 'v2.locationSource', json.dumps('%s infobox setting, read 23 Dec 2026 (none sweep batch 10)' % src), reason]]
        if o == 'e':
            b = BEATS[bid]; a, c = ov; mid = (a + c) / 2
            lab = '%d to %d (%s setting: "%s"; midpoint)' % (a, c, 'TARDIS.wiki / Tardis Wiki' if 'and' in src else src, ROWSET.get(bid, ''))
            corr += [[bid, 'v2.yearBeforeCorrection', json.dumps(b.get('yearLabel')), reason], [bid, 'v2.yearFrom', json.dumps(a), reason], [bid, 'v2.yearTo', json.dumps(c), reason], [bid, 'v2.datePrecision', json.dumps('range'), reason], [bid, 'year', json.dumps(float(mid)), reason], [bid, 'yearLabel', json.dumps(lab), reason],
                     [bid, 'v2.dateStatus', json.dumps('pass 2: fan wiki'), reason], [bid, 'v2.dateSource', json.dumps('%s infobox setting, read 23 Dec 2026 (none sweep batch 10)' % src), reason]]
        if o == 'd':
            b = BEATS[bid]
            lab = '%d CE (%s setting: "%s"; story-level, scene not checked)' % (ov, 'TARDIS.wiki / Tardis Wiki' if 'and' in src else src, ROWSET.get(bid, ''))
            corr += [[bid, 'v2.yearBeforeCorrection', json.dumps(b.get('yearLabel')), reason], [bid, 'year', json.dumps(float(ov)), reason], [bid, 'yearLabel', json.dumps(lab), reason],
                     [bid, 'v2.dateStatus', json.dumps('pass 2: fan wiki'), reason], [bid, 'v2.dateSource', json.dumps('%s infobox setting, read 23 Dec 2026 (none sweep batch 10)' % src), reason]]
        corr += [[bid, k, json.dumps(rt), reason], [bid, k + 'Review', json.dumps(note(row)), reason]]
    return corr

BEATS = {}; ROWSET = {}
def prep():
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']: BEATS[b['id']] = b
    ev = evidence()
    for fn, b, f in cohort():
        rows = ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), b['v2'].get('media') or ''), [])
        ROWSET[b['id']] = ' | '.join(dict.fromkeys(r['setting note'][:90] for r in rows if r['setting note']))[:160].replace('"', "'")

if __name__ == '__main__':
    prep(); out = run()
    with open(R + TAG + '_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged unless outcome d)', 'outcome (a supported, b disagrees, c looked nothing usable, d interpolation replaced)', 'rating', 'source family', 'finding', 'flag', 'new value (outcome d year, e range, p place and y)', 'step'])
        w.writerows([r[:10] + ['' if r[10] is None else (r[10] if not isinstance(r[10], tuple) else '%s | %s' % r[10]), step_of(r[5])] for r in out])
    corr = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    import collections
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(collections.Counter((r[3], r[5], r[6]) for r in out).items())))
