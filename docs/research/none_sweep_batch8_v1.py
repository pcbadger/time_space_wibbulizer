"""None sweep batch 8: the Ninth and Twelfth Doctor files (The Dude, 23 Dec 2026, 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: beats whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Most of these were migrated from the legacy "inferred" confidence and were never looked up, so none meant "unchecked". Each is now looked up once per story (Tardis Wiki local dump page, or the TARDIS.wiki setting page when the dump has no setting field), recorded in none_sweep_batch8_evidence_v1.csv (short facts only). The two wikis count as one source family (medium ceiling).
Outcomes per field: a source supports the stored value -> low or medium (rules and decide functions as unrated batch 5, which this module reuses); a source disagrees -> the rating stays none, the review note says so and the beat is listed in the owner questions (stored data is never changed here); nothing found -> the rating stays none and the review note says "looked", so none now means looked.
Writes none_sweep_batch8_decisions_v1.csv and correction rows (v2.dateRating when it changes, v2.dateRatingReview, same for place). Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch8_v1.py"""
import csv, importlib.util, json, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
_spec = importlib.util.spec_from_file_location('b5', R + 'unrated_batch5_twelfth_v1.py'); B5 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B5)
FILES = ['doctor_09', 'doctor_12']
LOOKED = '23 Dec 2026'
norm = B5.norm

def load_evidence(path=R + 'none_sweep_batch8_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def story_key(b):
    return (norm(re.sub(r'\s*\[.*', '', b['title'])), b['v2'].get('media') or '')

def cohort():
    out = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            v = b['v2']
            d = v.get('dateRating') == 'none' and not v.get('dateRatingReview')
            p = v.get('placeRating') == 'none' and not v.get('placeRatingReview')
            if d or p: out.append((fn, b, d, p))
    return out

def run():
    ev = load_evidence(); out = []
    for fn, b, d, p in cohort():
        allrows = ev.get(story_key(b), [])
        rows = [r for r in allrows if r['source'] != 'none']
        for field, want, fnc in (('date', d, B5.decide_date), ('place', p, B5.decide_place)):
            if not want: continue
            stored = b['yearLabel'] if field == 'date' else b['location']
            if b['id'].startswith('GL-'):
                out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], 'none', '', '', 'synthetic bridging beat made by the timeline migration; the build has no review-note route for it', 'skipped: synthetic beat']); continue
            if not rows:
                why = allrows[0]['setting note'] if allrows else 'no page found in the Tardis Wiki dump and no TARDIS.wiki page tried'
                out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], 'none', 'Tardis Wiki dump and TARDIS.wiki', '', why, 'looked: no page']); continue
            rating, src, why, flag = fnc(b, rows)
            if field == 'date' and rating == 'none' and flag == 'wiki disagrees':
                rp = replacement(b, rows)
                if rp:
                    REPL[b['id']] = rp
                    out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], 'low', src, rp[2], 'the stored value is a placeholder (%s); %s gives %s, so it is replaced by %s (rule 1: a placeholder is overridden by one good source)' % (stored[:60], rp[2], rp[1].split(' (')[0], rp[0]), 'replaced']); continue
            page = rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows)
            if field == 'place' and b['id'] in PLACES and re.search(r'inferred|placeholder|typical', b['location']):
                pg = rows[0]['page']; out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], 'low', rows[0]['source'], pg, 'the stored place is a placeholder (%s); %s setting field names %s, so it is replaced by %s (owner ruling: wiki is better than placeholder)' % (stored[:50], pg, rows[0]['setting note'][:60], PLACES[b['id']][0]), 'replaced']); continue
            if rating is None: out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], 'none', src, page, why, 'looked: ' + (flag or 'not judged').replace('skipped: ', '')]); continue
            out.append([b['id'], b['title'], b['v2'].get('media') or '', field, stored[:90], rating, src, page, why, flag])
    return out

MONTHS = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'], 1)}
REPL = {}
OWNER = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder'
# Placeholder places ("Unknown location (inferred ...)", spatial band -3.x) replaced by the one clear named place a wiki setting field gives (owner ruling above). Earth places only; band from docs/build_guide_general.md (0 Totter's Lane and Shoreditch, 1 Greater London, 3 England, 4 wider UK, 5 Europe, 6 global Earth); y is band + 0.5 (band-wide placement). Alien-world and multi-setting pages stay questions.
PLACES = {
 'V2-WARDOC-0079': ('Deadwood, South Dakota, USA (1882)', 6.5), 'row1151': ('East and West Berlin, Germany (1961)', 5.5), 'row1619': ('England \u2014 Southampton (1912)', 3.5),
 'P31-0504': ('Nebraska, USA (1860s)', 6.5), 'P31-1761': ("Greater London \u2014 Becky's, South London (2005)", 1.5), 'row1380': ('England \u2014 Northumberland (1986)', 3.5),
 'row1019': ('Greater London \u2014 Wash Inn, London (2006)', 1.5), 'P31-0474': ('Bembibre, Spain (1373)', 5.5), 'row1087': ('Balaklava, Crimea (1855)', 5.5),
 'P31-1772': ("Totter's Lane and Shoreditch \u2014 Shoreditch (2014)", 0.5), 'V2-TWELFT-0083': ('Greater London \u2014 Tower of London (1897)', 1.5), 'P31-0437': ('Chicago, USA (1926)', 6.5),
 'V2-TWELFT-0128': ('Hollywood, USA (1961)', 6.5), 'CM25-0021': ('New York City, USA \u2014 Guggenheim Museum (2017)', 6.5), 'CM07-0245': ('England \u2014 Blackpool (1976)', 3.5),
 'CM07-0237': ("Paris, France \u2014 Galerie d'Art de Parisiennes (1909)", 5.5), 'P31-0523': ('Memphis, Tennessee, USA', 6.5), 'P31-0523/r216Twel': ('Memphis, Tennessee, USA', 6.5),
 'P31-0495': ('Scotland \u2014 Loch Ness', 4.5), 'row1257': ("England \u2014 Merlin's Cave, Cornwall", 3.5), 'V2-TWELFT-0107': ('Karn (planet)', 12.5)}
def replacement(b, rows):
    """Decision rule 1 (The Dude, 21 Dec 2026): an interpolated or placeholder date is overridden by one good source. Only when the story has one beat in the file, the setting field is short and names exactly one year (no range, no template residue)."""
    v = b['v2']; lab = b.get('yearLabel') or ''
    if not (v.get('dateStatus') == 'interpolated' or re.search(r'inferred|INTERPOLATED|placeholder|typical', lab)): return None
    same = [x for x in BEATS.values() if norm(re.sub(r'\s*\[.*', '', x['title'])) == norm(re.sub(r'\s*\[.*', '', b['title']))]
    if len(same) != 1: return None
    good = [r for r in rows if 'page summary' not in r['source'] and r['setting note'].strip()]
    if not good: return None
    ys = set(); 
    for r in good: ys |= {int(y) for y in r['years stated'].split(';') if y}
    if len(ys) != 1 or any(r['year ranges stated'] or r['century ranges stated'] for r in good): return None
    r = good[0]; note = r['setting note']
    if '{{' in note or ';' in note or '&' in note or len(note) > 70 or len(good) > 1 and len({x['setting note'] for x in good}) > 1: return None
    y = list(ys)[0]
    if not 1000 <= y <= 2100: return None
    mon = next((m for m in MONTHS if re.search(r'\b%s\b' % m, note, re.I)), None)
    late = re.search(r'\blate\b', note, re.I); early = re.search(r'\bearly\b', note, re.I)
    frac = (MONTHS[mon] - 0.5) / 12 if mon else (0.75 if late else 0.25 if early else 0.5)
    label = ('%s %d CE' % (mon.capitalize(), y)) if mon else ('late %d CE' % y if late else 'early %d CE' % y if early else '%d CE' % y)
    return round(y + frac, 2), label + ' (%s; %s setting field)' % (note, 'TARDIS.wiki' if r['source'].startswith('TARDIS.wiki') else 'Tardis Fandom'), r['page'], ('TARDIS.wiki page ' if r['source'].startswith('TARDIS.wiki') else 'Tardis Fandom page, ') + r['page']

def question(r):
    return r[9] in ('wiki disagrees',) or r[9] == 'looked: place not matched'

def apply(out):
    corr = []; drop = {}
    for bid, title, med, field, stored, rating, src, page, why, flag in out:
        if flag == 'skipped: synthetic beat': continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        beat = BEATS[bid]
        reason = 'None sweep batch 8, Ninth and Twelfth Doctors (The Dude, 23 Dec 2026 19:33; %s): %s' % (OWNER if flag == 'replaced' else 'ladder step 1', why)
        if flag == 'replaced' and field == 'date':
            y, lab, pg, srcname = REPL[bid]
            note = '%s: looked at %s (rated low, one source family); the stored date (%s) was an interpolated placeholder, so it is replaced (owner ruling 19:47: wiki is better than placeholder): %s now gives %s; the old label is kept in v2.yearBeforeCorrection. Step: sweep.' % (LOOKED, src, stored, pg, lab.split(' (')[0])
            drop.setdefault(bid, set()).update(('year-placeholder', 'year-inferred'))
            corr += [[bid, 'year', json.dumps(y), reason], [bid, 'yearLabel', json.dumps(lab), reason], [bid, 'v2.yearBeforeCorrection', json.dumps(beat['yearLabel']), reason],
                     [bid, 'v2.dateStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.dateSource', json.dumps(('TARDIS.wiki page ' if src.startswith('TARDIS.wiki') else 'Tardis Fandom page, ') + page), reason]]
        elif flag == 'replaced':
            loc, yy = PLACES[bid]
            note = '%s: looked at %s (rated low, one source family); the stored place (%s) was a placeholder, so it is replaced (owner ruling 19:47: wiki is better than placeholder): %s; the old wording is kept in v2.locationBeforeCorrection and the spatial band follows the new place. Step: sweep.' % (LOOKED, src, stored, why.split('names ')[1].split(', so it')[0])
            drop.setdefault(bid, set()).add('placeholder-location')
            corr += [[bid, 'location', json.dumps(loc), reason], [bid, 'y', json.dumps(yy), reason], [bid, 'v2.locationBeforeCorrection', json.dumps(beat['location']), reason],
                     [bid, 'v2.locationStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.locationSource', json.dumps(('TARDIS.wiki page ' if src.startswith('TARDIS.wiki') else 'Tardis Fandom page, ') + page), reason]]
        elif flag == 'wiki disagrees':
            note = '%s: looked at %s (rated none); %s; the stored value was not changed. Flagged: the source disagrees with the stored value; listed in the owner questions.' % (LOOKED, src, why)
        elif rating == 'none':
            note = '%s: looked at %s (rated none); %s; rating stays none, the stored value was not changed.%s' % (LOOKED, src or 'the wikis', why, ' The stored place is a placeholder and the wiki names a place; not replaced here (alien, multi-setting or unclear): listed as a place candidate.' if flag == 'looked: place not matched' else '')
        else:
            note = '%s: looked at %s (%s); %s; the stored value was not changed. Step: sweep.' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why)
        if rating != 'none': corr.append([bid, k, json.dumps(rating), reason])
        corr.append([bid, k + 'Review', json.dumps(note), reason])
    for bid, rm in drop.items():
        corr.append([bid, 'flags', json.dumps([x for x in BEATS[bid]['flags'] if x not in rm]), OWNER + ' (placeholder flags cleared)'])
    return corr

BEATS = {}
for _fn in FILES:
    for _b in json.load(open(os.path.join(ROOT, 'data', _fn + '.json'), encoding='utf-8'))['beats']: BEATS[_b['id']] = _b

if __name__ == '__main__':
    out = run()
    out = [r for r in out]
    with open(R + 'none_sweep_batch8_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag']); w.writerows(out)
    corr = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    import collections
    c = collections.Counter((r[3], r[5], r[9].split(':')[0] if r[9] else '') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; questions', sum(1 for r in out if question(r)))
