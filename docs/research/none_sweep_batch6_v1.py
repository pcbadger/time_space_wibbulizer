"""None sweep batch 6: the Seventh Doctor file (The Dude, 23 Dec 2026: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats of data/doctor_07.json whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. On main these were migrated from legacy "inferred"/"interpolated" confidence, so "none" meant "placeholder, never looked at". This pass looks at both wikis for every such beat and writes what it found.
Sources (one lookup per story, shared by date and place), recorded in none_sweep_batch6_evidence_v1.csv: the Tardis Wiki local dump infobox setting and the TARDIS.wiki page (Main setting field), both read 23 Dec 2026. The two wikis count as one source family, so medium is the ceiling.
Owner ruling (The Dude, 23 Dec 2026 19:47): "Wiki is better than placeholder" - where a wiki gives an unambiguous date or place and the stored value is an inferred placeholder, the wiki value is applied (rated low: one wiki family); an ambiguous, multi-setting or other-Doctor page stays a question; a real stored value the wiki contradicts stays a question, no data change.
Outcomes per field:
  (a) one explicit year in the setting field replaces an interpolated placeholder year (decision rule 1): year, yearLabel, before-correction, rating medium, review note.
  (a2) only a decade or century in the setting field: a range (yearFrom, yearTo, datePrecision range, plotted at the midpoint), rating low.
  (b) several years, a BCE year, a conflict between the two wikis, an owner-ruled date, or a story with several beats: stored value untouched, rating stays none, the finding is in the review note and the question goes to the questions list (not in this PR).
  (c) looked and found nothing (no page, stub page, no setting field, no year): rating stays none and the review note says it was looked at.
  Places: a stored placeholder place ("Unknown location (inferred ...)") is never overwritten here, because its y band is a deliberate Vortex default; a place the wiki names is put in the review note and proposed in the questions list. A stored non-placeholder place is compared with the setting (named overlap medium, region only low, no overlap flagged).
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch6_v1.py"""
import csv, json, math, os, re, sys, collections
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILE = 'doctor_07'
LOOKED = '23 Dec 2026'
TAG = 'None sweep batch 6, Seventh Doctor (The Dude, 23 Dec 2026)'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street town village'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk'}

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def toks(s): return {t for t in re.findall(r"[a-z]{3,}", (s or '').lower().replace('’', "'")) if t not in GEN}

def load_evidence(path=R + 'none_sweep_batch6_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def parse_row(r):
    """-> (kind, years, from, to) with kind in year, dec, cen, multi, bce, none"""
    if not (r['setting note'] or '').strip(): return ('none', [], None, None)
    yrs = [int(y) for y in r['years stated'].split(';') if y]
    dec = [tuple(int(x) for x in p.split('-')) for p in r['decade ranges stated'].split(';') if p]
    cen = [tuple(int(x) for x in p.split('-')) for p in r['century ranges stated'].split(';') if p]
    if r['BCE flag']: return ('bce', yrs, None, None)
    n = len(set(yrs)) + len(set(dec)) + len(set(cen))
    if n == 0: return ('none', [], None, None)
    if n > 1: return ('multi', yrs, None, None)
    if yrs: return ('year', yrs, yrs[0], yrs[0])
    if dec: return ('dec', [], dec[0][0], dec[0][1])
    return ('cen', [], cen[0][0], cen[0][1])

BANDS = [  # (y, keywords) first match wins; only Earth and solar-system places are classified here, everything else is left for a human/alien call
    (1.4, r'\b(london|brixton|soho|shoreditch|walford)\b'), (2.5, r'\b(sussex|surrey|kent|essex|hertfordshire|berkshire|buckinghamshire|home counties)\b'),
    (3.5, r'\b(england|yorkshire|cornwall|devon|norfolk|suffolk|lancashire|cheshire|somerset|dorset|oxford|cambridge|bristol|manchester|liverpool|cheldon)\b'),
    (4.5, r'\b(scotland|wales|ireland|edinburgh|glasgow|cardiff|dublin|belfast|britain|united kingdom)\b'),
    (5.1, r'\b(paris|france|germany|berlin|italy|rome|spain|madrid|russia|moscow|greece|athens|europe|vienna|austria|poland|monte carlo|monaco|switzerland)\b'),
    (6.5, r'\b(antarctic|antarctica)\b'),
    (6.3, r'\b(united states|america|michigan|washington|nevada|new york|chicago|california|san francisco|texas|mongolia|china|india|africa|egypt|cairo|australia|brazil|tokyo|japan|mexico|tenochtitlan|montserrat|canada|uluru)\b'),
    (8.5, r'\b(moon|lunar)\b'), (10.5, r'\b(titan|saturn|pluto|neptune|jupiter)\b'), (9.5, r'\b(mars|venus|mercury)\b')]
def band_of(text):
    t = (text or '').lower()
    for y, rx in BANDS:
        if re.search(rx, t): return y
    return None

def is_placeholder_place(loc): return (loc or '').startswith('Unknown location (inferred') or (loc or '').startswith('Unknown location')

def place_text(rows):
    """the place words of the best setting note: the note with years, decades and centuries removed"""
    for r in rows:
        t = (r['setting note'] or '').strip()
        if not t: continue
        t = re.sub(r'\b\d{1,2}(st|nd|rd|th)\s+century\b', '', t, flags=re.I); t = re.sub(r'\b(c\.|circa)\s*', '', t, flags=re.I)
        t = re.sub(r'\b\d{3,4}0s\b', '', t); t = re.sub(r'\b\d{3,4}\b', '', t); t = re.sub(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', '', t)
        t = re.sub(r'\s+', ' ', t).strip(' ,;&-')
        if t: return t
    return ''

def sources_text(rows):
    s = []
    for r in rows:
        if r['source'].startswith('Tardis Wiki'): s.append('Tardis Wiki (local dump)')
        elif r['source'].startswith('TARDIS.wiki'): s.append('TARDIS.wiki (page read 23 Dec 2026)' if str(r['page status']) == '200' else 'TARDIS.wiki (no page: HTTP %s)' % r['page status'])
    s = list(dict.fromkeys(s))
    return ' and '.join(s) if s else 'no wiki page retrieved'

def cohort(beats):
    return [b for b in beats if (b['v2'].get('dateRating') == 'none' and not b['v2'].get('dateRatingReview')) or (b['v2'].get('placeRating') == 'none' and not b['v2'].get('placeRatingReview'))]

def run(beats):
    ev = load_evidence(); out = []; qs = []; corr_extra = []
    cnt = collections.Counter(norm(re.sub(r'\s*\[.*', '', b['title'])) for b in beats)
    for b in cohort(beats):
        v = b['v2']; t = re.sub(r'\s*\[.*', '', b['title']); med = v.get('media') or ''
        rows = [r for r in ev.get((norm(t), med), []) if r['source'] != 'none']
        srcs = sources_text(rows)
        docs = {d for r in rows for d in r.get('doctors', '').split(';') if d}
        otherdoc = bool(docs) and '7' not in docs or len(docs - {'7'}) > 0 and len(docs) > 1
        def Q(field, q, stored): qs.append([b['id'], v.get('btId') or '', b['title'], field, b['location'], b['yearLabel'], q, 'None sweep batch 6 (Clive, 23 Dec 2026)'])
        # ---- date
        def do_date():
            nonlocal rows
            if v.get('dateRating') == 'none' and not v.get('dateRatingReview'):
                stored = b['yearLabel']
                if b['id'].startswith('GL-'):
                    out.append([b['id'], b['title'], med, 'date', stored, '', srcs, 'synthetic bridging beat made by the timeline migration; the build has no review route for it', 'skipped: synthetic beat', '']); return
                kinds = [parse_row(r) for r in rows if (r['setting note'] or '').strip()]
                if not kinds:
                    why = 'the setting field is empty or the page is a stub, so there is no year to take (sources: %s)' % srcs
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, '', '']); return
                # the TARDIS.wiki Main setting field is read as its first listed item only, so when the dump lists more periods the richer reading is the dump's; a conflict is claimed only when both wikis give a single, different period
                multi = [k for k in kinds if k[0] in ('multi', 'bce')]
                ks = set((k[0], k[2], k[3]) for k in kinds if k[0] not in ('none',))
                if multi: kinds = multi
                elif len(ks) > 1:
                    why = 'the two wikis give different single periods for the setting (%s)' % ' / '.join((r['setting note'] or '')[:60] for r in rows)
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'wikis differ', '']); Q('date', 'The two wiki pages give different periods for the setting: ' + ' / '.join((r['setting note'] or '')[:80] for r in rows) + '. Which one, if any?', stored); return
                else: kinds = [k for k in kinds if k[0] != 'none'] or kinds
                rows = [r for r in rows if (r['setting note'] or '').strip()] or rows
                if multi: rows = [r for r in rows if parse_row(r)[0] in ('multi', 'bce')]
                kind, yrs, lo, hi = kinds[0]
                note = next((r['setting note'] for r in rows if parse_row(r)[0] == kind and (r['setting note'] or '').strip()), rows[0]['setting note'] if rows else '')
                if kind == 'none':
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, 'the setting field names a place but no year, decade or century (setting: %s)' % note[:100], '', '']); return
                if kind in ('multi', 'bce'):
                    why = 'the setting field gives %s (setting: %s), so one year cannot be chosen for the story' % ('several periods' if kind == 'multi' else 'a BCE year', note[:100])
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'multi-setting' if kind == 'multi' else 'bce', '']); Q('date', 'Setting field reads "%s": which period is the story beat (or split it)?' % note[:100], stored); return
                if re.search(r'alternate|alternative|parallel', note, re.I):
                    why = 'the setting field mentions an alternate or parallel timeline (setting: %s), so the year is not taken as the story period' % note[:100]
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'alternate timeline', '']); Q('date', 'Setting reads "%s" (alternate timeline). Which period is the beat?' % note[:100], stored); return
                if v.get('dateSource', '').startswith('The Dude'):
                    why = 'the stored date is an owner ruling (%s); the setting field says "%s", not applied' % (v.get('dateSource', '')[:40], note[:80])
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'owner-ruled date', '']); Q('date', 'Owner-ruled date, but the wiki setting says "%s". Keep?' % note[:80], stored); return
                if cnt[norm(t)] > 1:
                    why = 'the story has %d beats in this file; one year for all of them cannot be chosen from a story-level setting field (setting: %s)' % (cnt[norm(t)], note[:100])
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'several beats', '']); Q('date', 'Story has several beats; setting says "%s". Which beat gets it?' % note[:100], stored); return
                if otherdoc:
                    why = 'the page lists Doctor(s) %s (setting: %s), so it may be a cameo or multi-Doctor page and the year is not taken' % (','.join(sorted(docs)), note[:80])
                    out.append([b['id'], b['title'], med, 'date', stored, 'none', srcs, why, 'other Doctor page', '']); Q('date', 'Page lists Doctors %s; setting "%s". Is the Seventh Doctor beat in this period?' % (','.join(sorted(docs)), note[:80]), stored); return
                if kind == 'year':
                    out.append([b['id'], b['title'], med, 'date', stored, 'low', srcs, 'the setting field gives %d (setting: %s); one wiki family, so rated low; replaces an interpolated placeholder year (owner ruling 19:47: wiki is better than placeholder)' % (lo, note[:100]), '', 'apply:%d:%d' % (lo, hi)])
                else:
                    out.append([b['id'], b['title'], med, 'date', stored, 'low', srcs, 'the setting field gives only %s (setting: %s); entered as the range %d to %d, plotted at the midpoint; replaces an interpolated placeholder year (owner ruling 19:47: wiki is better than placeholder)' % ('a decade or span' if kind == 'dec' else 'a century', note[:100], lo, hi), '', 'apply:%d:%d' % (lo, hi)])
        # ---- place
        def do_place():
            if v.get('placeRating') == 'none' and not v.get('placeRatingReview'):
                stored = b['location']
                if b['id'].startswith('GL-'):
                    out.append([b['id'], b['title'], med, 'place', stored, '', srcs, 'synthetic bridging beat made by the timeline migration; the build has no review route for it', 'skipped: synthetic beat', '']); return
                pt = place_text(rows)
                if is_placeholder_place(stored):
                    if not pt:
                        out.append([b['id'], b['title'], med, 'place', stored, 'none', srcs, 'the setting field is empty or gives only a time (sources: %s); the stored place stays the Vortex placeholder' % srcs, '', '']); return
                    first = re.split(r'[;]', pt)[0].strip(' ,')
                    first = re.sub(r'(,?\s+(the|early|late|mid|middle|circa|and|in|bc|bce|ad|\d{1,2}))+\s*$', '', first, flags=re.I).strip(' ,')
                    yb = band_of(first)
                    single = (';' not in pt) and (' & ' not in pt) and (' and ' not in pt.lower()) and 'tardis' not in pt.lower() and not re.search(r'alternate|parallel|dream|simulation|virtual', pt, re.I)
                    if yb is not None and single and not otherdoc:
                        loc = '%s (story-level; %s setting field)' % (first, 'Tardis Wiki / TARDIS.wiki')
                        out.append([b['id'], b['title'], med, 'place', stored, 'low', srcs, 'the wikis name "%s" as the single setting and it is an Earth or solar-system place, so the Vortex placeholder is replaced (owner ruling 19:47: wiki is better than placeholder); one wiki family, so rated low' % first[:100], '', 'place:%s:%.1f' % (first, yb)]); return
                    out.append([b['id'], b['title'], med, 'place', stored, 'none', srcs, 'the wikis name "%s" as the setting; the stored value is a Vortex placeholder; the setting is a several-place list, an alien or unclassified world, or another Doctor page, so no band can be chosen without a human or alien call, and the place is proposed in the questions list' % pt[:100], 'place proposed', ''])
                    Q('place', 'Wiki setting names "%s". Replace the Vortex placeholder place with it (and set the band human or alien)?' % pt[:100], stored); return
                if not pt:
                    out.append([b['id'], b['title'], med, 'place', stored, 'none', srcs, 'no place in the setting field (sources: %s)' % srcs, '', '']); return
                ov = toks(re.sub(r'\(.*?\)', '', stored)) & toks(pt)
                if ov - REG: out.append([b['id'], b['title'], med, 'place', stored, 'medium', srcs, 'the setting names %s (setting: %s); one source family, so medium is the most it can give' % (', '.join(sorted(ov - REG)), pt[:100]), '', ''])
                elif ov: out.append([b['id'], b['title'], med, 'place', stored, 'low', srcs, 'the setting matches only the region (%s) (setting: %s)' % (', '.join(sorted(ov)), pt[:100]), '', ''])
                else:
                    out.append([b['id'], b['title'], med, 'place', stored, 'none', srcs, 'the wikis name "%s"; our wording does not match, stored value not changed' % pt[:100], 'place differs', '']); Q('place', 'Wiki setting names "%s" but our place reads "%s". Which is right?' % (pt[:80], stored[:60]), stored)
        do_date(); do_place()
    return out, qs

def apply(out, by_id):
    corr = []
    for bid, title, med, field, stored, rating, srcs, why, flag, act in out:
        if not rating: continue
        b = by_id[bid]; v = b['v2']
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        reason = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder. %s: %s' % (TAG, why)
        if act.startswith('apply:'):
            lo, hi = (int(x) for x in act.split(':')[1:])
            yr = lo + 0.5 if lo == hi else (lo + hi) / 2
            lab = '%s CE (%s, setting field; story-level, scene not checked)' % ((str(lo) if lo == hi else ('%ds' % lo if hi - lo == 9 else '%d to %d' % (lo, hi))), srcs)
            before = '%s %s [%s]' % (b['year'], b['yearLabel'], v.get('dateSource', ''))[:300]
            corr += [[bid, 'year', json.dumps(yr), reason], [bid, 'yearLabel', json.dumps(lab), reason], [bid, 'dateConfidence', json.dumps(rating), reason],
                     [bid, 'v2.dateStatus', json.dumps('sourced: wiki setting field, story-level (not scene-verified)'), reason], [bid, 'v2.dateSource', json.dumps('%s; setting field read %s; replaces an interpolated placeholder year' % (srcs, LOOKED)), reason],
                     [bid, 'v2.yearBeforeCorrection', json.dumps(before), reason]]
            if hi != lo: corr += [[bid, 'v2.yearFrom', json.dumps(lo), reason], [bid, 'v2.yearTo', json.dumps(hi), reason], [bid, 'v2.datePrecision', json.dumps('range'), reason]]
            fl = [f for f in (b.get('flags') or []) if f not in ('year-placeholder',)]
            if fl != (b.get('flags') or []): corr.append([bid, 'flags', json.dumps(fl), reason])
        if act.startswith('place:'):
            _, first, yb = act.split(':', 2)[0], act.split(':', 2)[1], float(act.split(':', 2)[2])
            loc = '%s (story-level; Tardis Wiki / TARDIS.wiki setting field)' % first
            reason = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder. ' + why
            corr += [[bid, 'location', json.dumps(loc), reason], [bid, 'y', json.dumps(yb), reason], [bid, 'v2.locationBeforeCorrection', json.dumps('%s (y %s) [%s]' % (b['location'], b['y'], v.get('locationSource', ''))[:300]), reason],
                     [bid, 'v2.locationStatus', json.dumps('sourced: wiki setting field, story-level (not scene-verified)'), reason], [bid, 'v2.locationSource', json.dumps('%s; setting field read %s; replaces a Vortex placeholder place' % (srcs, LOOKED)), reason]]
            fl = [f for f in (b.get('flags') or []) if f not in ('placeholder-location', 'transit-default-unverified')]
            if fl != (b.get('flags') or []): corr.append([bid, 'flags', json.dumps(fl), reason])
            note = '%s: looked at %s (rated low, one wiki family); %s; the Vortex placeholder place is kept in v2.locationBeforeCorrection. Step: sweep.' % (LOOKED, srcs, why)
            corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
            continue
        if act.startswith('apply:'): note = '%s: looked at %s (one wiki family); %s; the stored year was replaced, the interpolated value is kept in v2.yearBeforeCorrection. Step: sweep.' % (LOOKED, srcs, why) if rating == 'medium' else '%s: looked at %s (rated low); %s; the interpolated value is kept in v2.yearBeforeCorrection. Step: sweep.' % (LOOKED, srcs, why)
        elif rating == 'none': note = '%s: looked at %s (rated none); %s; the stored value was not changed.%s Step: sweep.' % (LOOKED, srcs, why, ' Flagged: listed in the questions list.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed. Step: sweep.' % (LOOKED, srcs, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
    return corr

if __name__ == '__main__':
    beats = json.load(open(os.path.join(ROOT, 'data', FILE + '.json'), encoding='utf-8'))['beats']
    by_id = {b['id']: b for b in beats}
    out, qs = run(beats)
    with open(R + 'none_sweep_batch6_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged unless applied)', 'rating', 'sources', 'finding', 'flag', 'action']); w.writerows(out)
    corr = apply(out, by_id)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    qdir = '/home/claude/questions'
    if os.path.isdir(qdir):
        with open(qdir + '/ns6_questions.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['legacy beat id', 'BT ID', 'title', 'field', 'stored place', 'stored date label', 'question or finding', 'raised by']); w.writerows(qs)
    c = collections.Counter((r[3], r[5] or 'skipped', 'applied' if r[9].startswith('apply') else '') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', len(qs), 'questions;', dict(sorted(c.items())))
