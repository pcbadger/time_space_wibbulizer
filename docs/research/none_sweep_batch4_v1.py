"""None sweep batch 4: the Fifth and Thirteenth Doctor files (The Dude, 23 Dec 2026 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: the beats of data/doctor_05.json and data/doctor_13.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Most of these were migrated from the legacy "inferred" confidence and were never looked at, so "none" did not yet mean "looked, found nothing".
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium (recorded in none_sweep_batch4_evidence_v1.csv: short facts only). Both wikis are one source family (medium is the ceiling).
Outcomes per field (docs/build_guide_general.md and the earlier unrated batches; decide_date and decide_place are reused unchanged from unrated_batch4_thirteenth_v1.py):
 (a) the page supports the stored value: rated low or medium by the same rules as batch 4 (label years compared, region-only place match is low);
 (b) the page disagrees: the stored value is NOT changed, the rating stays none, the note records the contradiction, and the field is listed as a question;
 (c) looked and found nothing usable: the rating stays none and the note now says what was looked at, so none means looked;
 (d) the stored date is an interpolated or inferred placeholder and the page's setting field gives exactly one year, for a story with a single beat in the file: the page year replaces the placeholder (decision rule 1, as research batch 2b did), rated medium, with the old value kept in v2.dateBeforeCorrection. A place placeholder is never replaced here: the page's setting is recorded in the note and proposed for a ruling instead.
Writes none_sweep_batch4_decisions_v1.csv, none_sweep_batch4_questions_v1.csv (also copied to the questions folder), correction rows and ledger rows.
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch4_v1.py"""
import csv, importlib.util, json, math, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_05', 'doctor_13']
FN = [None]
LOOKED = '23 Dec 2026'
_s = importlib.util.spec_from_file_location('b4', R + 'unrated_batch4_thirteenth_v1.py'); B4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(B4)
B4.HAND = {}   # the batch 4 hand readings belong to its own beats; none are reused here

def norm(s): return B4.norm((s or '').replace('\u2010', '-').replace('\u2011', '-').replace('\u2013', '-'))

def load_evidence():
    ev = {}
    for r in csv.DictReader(open(R + 'none_sweep_batch4_evidence_v1.csv', encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

GAZ = {r['place'].strip().lower(): float(r['y']) for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8'))}
GENERIC = {'planet', 'unnamed planet', 'a school', 'hall', 'seaside', 'outside the tardis', 'earth', 'earth colony', 'unnamed earth colony', 'beyond', 'coda'}
DOCNUM = {'doctor_05': '5', 'doctor_13': '13'}

def wiki_place(setting, fn, rows):
    """Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder, when the wiki value is unambiguous: a single setting (no list), a page for this Doctor only (no cameo or flashback page), and a place the gazetteer knows (so its y is a consistent coordinate; 'The TARDIS' stays in the Vortex band).
    -> (new location, y or None, why-not) """
    s = re.sub(r'\s+', ' ', setting).strip()
    if not s: return None, None, 'no setting'
    if ';' in s or re.search(r'\band\b', s, re.I): return None, None, 'a list of settings, not a single clear one'
    docs = {x for r in rows for x in (r.get('doctors') or '').split(';') if x}
    if docs != {DOCNUM[fn]} and not (fn == 'doctor_13' and not docs): return None, None, 'the page does not belong to this Doctor alone (doctors on page: %s)' % (','.join(sorted(docs)) or 'none recorded')
    segs = [x.strip().lower() for x in s.split(',') if x.strip() and not re.fullmatch(r'[\d\s]*(?:st|nd|rd|th)?[\s\w-]*\d[\w\s-]*|(?:the )?(?:late |early |mid )?\d{2,4}s?(?:,? ?\d{4})?|pre-history|\d+(?:st|nd|rd|th) century', x.strip().lower())]
    if not segs or segs[0] in GENERIC: return None, None, 'the setting is generic or only a date'
    if segs[0] in ('the tardis', 'tardis'): return s, -3.91, ''
    hit = [x for x in segs if x in GAZ]
    if len(hit) > 1 or len(set(re.findall(r'(?<!\d)\d{3,4}(?!\d)', s))) > 1: return None, None, 'more than one place or year in the setting, so not a single clear setting'
    if not hit: return None, None, 'the place is not in the gazetteer, so it needs a spatial band (human or alien) call'
    return s, GAZ[hit[0]], ''

def blank_none(v, k): return v.get(k + 'Rating') == 'none' and not v.get(k + 'RatingReview')
def ph_date(b):
    lab = (b.get('yearLabel') or '').lower()
    return b['v2'].get('dateStatus') in ('interpolated', 'inferred') or any(w in lab for w in ('inferred', 'interpolated', 'not a story date', 'placeholder'))
def ph_place(b):
    loc = (b.get('location') or '').lower()
    return loc.startswith('unknown') or '(inferred' in loc or 'typical placement' in loc or 'placeholder' in loc

def cohort():
    out = []
    for fn in FILES:
        beats = json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']
        media = {}
        for b in beats:
            if b['v2'].get('media'): media.setdefault(b['title'], b['v2']['media'])
        cnt = collections.Counter(norm(re.sub(r'\s*\[.*', '', b['title'])) for b in beats)
        for b in beats:
            if blank_none(b['v2'], 'date') or blank_none(b['v2'], 'place'):
                out.append((fn, b, b['v2'].get('media') or media.get(b['title']), cnt[norm(re.sub(r'\s*\[.*', '', b['title']))]))
    return out

def good_rows(rows): return [r for r in rows if 'page summary' not in r['source']]

def date_outcome(b, rows, nbeats):
    """-> (kind, rating, src, why, flag)  kind in rated / looked / flagged / replaced"""
    src = rows[0]['source'] if rows else ''
    if ph_date(b):
        g = good_rows(rows)
        years = {int(y) for r in g for y in r['years stated'].split(';') if y}
        rng = [r for r in g if r['year ranges stated'] or r['century ranges stated']]
        if len(years) == 1 and not rng and nbeats == 1 and abs(next(iter(years))) >= 100:
            return ('replaced', 'medium', g[0]['source'], '%s setting "%s"' % (g[0]['page'], g[0]['setting note']), '', next(iter(years)), g[0])
        if len(years) > 1 or rng: return ('looked', 'none', src, '%s gives %s; our date is a placeholder and the page has more than one year or a range, so nothing is replaced' % (g[0]['page'], ' / '.join(str(y) for y in sorted(years)) or 'a range'), '')
        if len(years) == 1: return ('looked', 'none', src, '%s gives %s; our date is a placeholder, but the story has %d beats in the file, so the single year is not applied to one of them without a ruling' % (g[0]['page'], next(iter(years)), nbeats), '')
        return ('looked', 'none', src, ('%s gives no in-universe year' % rows[0]['page']) if rows else 'no page found on either wiki', '')
    rating, src2, why, flag = B4.decide_date(b, rows)
    if rating in ('low', 'medium'): return ('rated', rating, src2, why, '')
    if rating == 'none' and flag: return ('flagged', 'none', src2, why, flag)
    return ('looked', 'none', src2, why, flag)

def place_outcome(b, rows):
    src = rows[0]['source'] if rows else ''
    if ph_place(b):
        g = good_rows(rows)
        st = ' | '.join(r['places stated'] or r['setting note'] for r in g if (r['places stated'] or r['setting note']).strip())
        if re.search(r'[A-Za-z]{4,}', re.sub(r'\b(?:BCE?|CE|AD|century|centuries|year|years)\b', '', st)):
            nl, ny, why_not = wiki_place(g[0]['setting note'], FN[0], g)
            if nl: return ('replaced_place', 'low', g[0]['source'], '%s setting field "%s"; replaces the placeholder place (%s)' % (g[0]['page'], nl[:140], (b['location'] or '')[:50]), '', nl, ny)
            return ('proposed', 'none', g[0]['source'], '%s setting field says "%s"; not applied: %s (placeholder: %s)' % (g[0]['page'], st[:140], why_not, (b['location'] or '')[:50]), '')
        if False: return ('proposed', 'none', g[0]['source'], '%s setting field says "%s"; our place is a placeholder (%s)' % (g[0]['page'], st[:160], (b['location'] or '')[:60]), '')
        return ('looked', 'none', src, ('%s gives no setting field' % rows[0]['page']) if rows else 'no page found on either wiki', '')
    rating, src2, why, flag = B4.decide_place(b, rows)
    if rating in ('low', 'medium'): return ('rated', rating, src2, why, '')
    if rating is None and 'not matched' in (flag or ''): return ('flagged', 'none', src2, why, 'place not matched')
    return ('looked', 'none', src2, why, flag)

def run():
    ev = load_evidence(); out = []
    for fn, b, med, n in cohort():
        FN[0] = fn
        t = norm(re.sub(r'\s*\[.*', '', b['title']))
        rows = [r for r in ev.get((t, med or ''), []) if r['source'] != 'none'] or [r for (k, m), v in ev.items() if k == t for r in v]
        if b['id'].startswith('GL-'): continue
        for field, fnc in (('date', lambda: date_outcome(b, rows, n)), ('place', lambda: place_outcome(b, rows))):
            if not blank_none(b['v2'], field): continue
            stored = b['yearLabel'] if field == 'date' else b['location']
            o = fnc() if rows else (('looked', 'none', 'Tardis Wiki local dump and TARDIS.wiki', 'no page found on either wiki (not in the dump; TARDIS.wiki search and direct page URLs gave no page, status 404)', '') if field == 'place' or not ph_date(b) else ('looked', 'none', 'Tardis Wiki local dump and TARDIS.wiki', 'no page found on either wiki (not in the dump; TARDIS.wiki search and direct page URLs gave no page, status 404)', ''))
            out.append([b['id'], b['title'], med or '', field, stored, o, fn])
    return out

def step_of(kind, rating):
    return 'sweep' if kind in ('rated', 'replaced') else 'sweep (looked, none)'

def apply(out):
    corr = []; led = []; dec = []; qs = []; props = []
    beats = {}
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']: beats[b['id']] = (fn, b)
    for bid, title, med, field, stored, o, fn in out:
        kind, rating, src, why, flag = o[:5]
        b = beats[bid][1]; k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        reason = 'None sweep batch 4, Fifth and Thirteenth Doctors (The Dude, 23 Dec 2026 19:33): %s' % why
        if kind == 'replaced':
            Y, r0 = o[5], o[6]; keep = math.floor(float(b['year'])) == Y
            before = '%s %s (%s)' % (b['year'], b['yearLabel'], b['v2'].get('dateStatus'))
            setting = r0['setting note'][:150]
            vals = ([] if keep else [('year', Y)]) + [('yearLabel', '%d CE (Tardis Wiki infobox setting: %s; story-level)' % (Y, setting)) if Y > 0 else ('yearLabel', '%d BCE (Tardis Wiki infobox setting: %s; story-level)' % (-Y, setting)), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: one wiki page'),
                ('v2.dateSource', 'Tardis Wiki infobox setting "%s" (single setting, one explicit year); replaces a placeholder date (decision rule 1; none sweep batch 4, 23 Dec 2026)' % setting), ('v2.datePrecision', 'year'), ('v2.dateBeforeCorrection', before)]
            for f_, v_ in vals: corr.append([bid, f_, json.dumps(v_) if isinstance(v_, str) else v_, reason])
            note = '%s: looked at %s (one source family, so medium is the most it can give); %s; this replaces the placeholder date (was %s). Step: sweep.' % (LOOKED, src, why, before[:80])
            corr += [[bid, k, json.dumps('medium'), reason], [bid, k + 'Review', json.dumps(note), reason]]
            led.append([title, bid, field, stored, why, src, 'applied in none sweep batch 4 (placeholder date replaced, rating medium)'])
            dec.append([bid, title, med, field, stored[:90], 'medium', src, 'replaced', why, '', 'sweep']); continue
        if kind == 'replaced_place':
            nl, ny = o[5], o[6]; why2 = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder; %s' % why
            before = '%s | y=%s' % (b['location'], b['y'])
            for f_, v_ in [('location', nl), ('y', ny), ('v2.locationStatus', 'researched: one wiki page'), ('v2.locationSource', 'Tardis Wiki infobox setting "%s" (single setting, this Doctor only); replaces a placeholder place (owner ruling 23 Dec 2026 19:47; none sweep batch 4)' % nl[:120]), ('v2.locationBeforeCorrection', before)]:
                corr.append([bid, f_, json.dumps(v_) if isinstance(v_, str) else v_, why2])
            note = '%s: looked at %s (one source family, rated low); %s; replaces the placeholder place under the owner ruling "wiki is better than placeholder" (The Dude, 19:47; was %s). Step: sweep.' % (LOOKED, src, why, before[:70])
            corr += [[bid, k, json.dumps('low'), why2], [bid, k + 'Review', json.dumps(note), why2]]
            led.append([title, bid, field, stored, why, src, 'applied in none sweep batch 4 (placeholder place replaced, rating low)'])
            dec.append([bid, title, med, field, stored[:90], 'low', src, 'replaced', why, '', 'sweep']); continue
        if kind == 'rated':
            note = '%s: looked at %s (%s); %s; the stored value was not changed. Step: sweep.' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why)
        elif kind == 'flagged':
            note = '%s: looked at %s (rated none); %s; the stored value was not changed. Flagged: listed as a question for The Dude. Step: sweep.' % (LOOKED, src, why)
        elif kind == 'proposed':
            note = '%s: looked at %s (rated none); %s; the stored value was not changed. The page setting is kept in the batch proposals file for a ruling, not applied. Step: sweep.' % (LOOKED, src, why)
        else:
            note = '%s: looked at %s (rated none); %s; the stored value was not changed. Step: sweep.' % (LOOKED, src or 'Tardis Wiki local dump and TARDIS.wiki', why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: question for The Dude (rating none, flagged)' if kind == 'flagged' else ('held: wiki setting proposed for a ruling (rating none)' if kind == 'proposed' else 'applied in none sweep batch 4 (rating %s)' % rating))])
        dec.append([bid, title, med, field, stored[:90], rating, src, kind, why, flag, step_of(kind, rating)])
        if kind == 'proposed':
            props.append([bid, title, med, b['location'], why])
        if kind == 'flagged':
            qs.append([0, 'Doctor file ' + ('05' if beats[bid][0] == 'doctor_05' else '13'), b['v2'].get('btId') or b.get('btId') or '', bid, title, field, b['location'] if field == 'place' else '', b['yearLabel'] if field == 'date' else '', ('Wiki disagrees with the stored value: ' if kind == 'flagged' else 'Placeholder place; the wiki gives a setting: ') + why[:400], 'none sweep batch 4 (Clive, 23 Dec)'])
    return corr, led, dec, qs, props

if __name__ == '__main__':
    out = run(); corr, led, dec, qs, props = apply(out)
    with open(R + 'none_sweep_batch4_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged unless replaced)', 'rating', 'source family', 'outcome', 'finding', 'flag', 'step']); w.writerows(dec)
    with open(R + 'none_sweep_batch4_questions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['PR', 'Doctor file', 'BT ID', 'legacy beat id', 'title', 'field', 'stored place', 'stored date label', 'question or finding', 'raised by']); w.writerows(qs)
    with open(R + 'none_sweep_batch4_place_proposals_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'stored place (placeholder, unchanged)', 'what the wiki setting field says']); w.writerows(props)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    c = collections.Counter((r[3], r[7], r[5]) for r in dec)
    print(len(dec), 'decisions;', len(corr), 'correction rows;', len(qs), 'questions;', dict(sorted(c.items())))
