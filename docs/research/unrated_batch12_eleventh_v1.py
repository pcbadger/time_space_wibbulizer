"""Sonic Sweep batch 12: the Eleventh Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Eleventh Doctor file whose v2.dateRating or v2.placeRating is "unknown" (259 beats on main).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch12_eleventh_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch12_eleventh_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch12_eleventh_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_11']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('216a2','date'): ('medium', 'Private text: the shooting script of The Eleventh Hour (private source, not committed; counts only, nothing quoted): 47 scene headings are dated 2008 (the hospital and Leadworth scenes), 14 are dated 1996 and 5 are dated 2010; our label year 2008 is the year the script gives for these scenes'),
 ('216a3','date'): ('medium', 'Private text: the shooting script of The Eleventh Hour (private source, not committed; counts only, nothing quoted): 5 scene headings are dated 2010 (47 are dated 2008, 14 are dated 1996); our label year 2010 is the year the script gives for these scenes; the month in our label is not checked'),
}

# Third pass (The Dude, 23 Dec 2026, "do additional research on the batches"): more hand readings for the fields still unknown after the second pass. Same ceiling (medium, one wiki source family); counts only for private texts, nothing quoted or committed.
# none on a date = a completed lookup of a real page (and, where a script was read, its headings and captions) that gives no in-universe year while our label says the time is unspecified; none on a place with a flag = the page (and text) name a different place, listed for a separate decision.
def _T(t): return 'TARDIS.wiki ' + t
def _D(t): return 'Tardis Wiki dump page: ' + t
_NOYEAR = ' (a completed lookup of a real page, not a failed retrieval; our label says the time is unspecified, so the date is genuinely not given)'
HAND3 = {
 ('234a','date'): ('none', _T('setting page gives Dalek Asylum and Parliament of the Daleks and Earth in the 2010s with no year stated; Private text: the post-production script (62 scene headings) carries no year in any heading or caption (counts only)') + _NOYEAR),
 ('234b','date'): ('none', _T('setting page gives Dalek Asylum and Parliament of the Daleks with no year stated; Private text: the post-production script (62 scene headings) carries no year in any heading or caption (counts only)') + _NOYEAR),
 ('234c','date'): ('none', _T('setting page gives the Dalek Asylum with no year stated; Private text: the post-production script (62 scene headings) carries no year in any heading or caption (counts only)') + _NOYEAR),
 ('229a','date'): ('medium', 'Private text: the draft script of The Doctor\'s Wife (private source, not committed; counts only): 64 scene headings, one of them the bubble universe and 9 the void space, none carries a year; the Tardis Wiki dump page gives the setting as the bubble universe, which is our label (outside normal time)'),
 ('229b','date'): ('none', _D('setting is the bubble universe and the TARDIS with no year; Private text: the draft script (64 scene headings) carries no year in any heading (counts only)') + _NOYEAR),
 ('231.7','date'): ('none', _T('setting page gives the Two Streams Facility and the TARDIS with no year stated') + _NOYEAR),
 ('231.8a','date'): ('none', _T('setting page gives a prison ship disguised as a 1980s hotel (the disguise, not a story date) and Amy and Rory\'s London house in the 21st century, with no year for the hotel ship') + _NOYEAR),
 ('241','date'): ('none', _T('setting page gives Tiaanamat and the Sun-singers of Akhet with no year (the 2013 on the page is Clara\'s home, a different beat); Private text: the draft script (55 scene headings) puts no year on the Akhaten scenes (counts only)') + _NOYEAR),
 ('244','date'): ('none', _T('setting page gives the Doctor\'s TARDIS and the Van Baalen salvage ship with no year stated') + _NOYEAR),
 ('246','date'): ('none', _T('setting page gives Hedgewick\'s World of Wonders with no year stated; Private text: the draft script (58 scene headings) carries no year in any heading (counts only)') + _NOYEAR),
 ('247a','date'): ('none', _D('setting is the Doctor\'s tomb on Trenzalore with no year') + _NOYEAR),
 ('247b','date'): ('none', _D('setting is the Doctor\'s tomb on Trenzalore with no year; our label places the beat across all time and space') + _NOYEAR),
 ('252a1','date'): ('none', _D('setting gives Clara\'s flat on 25 December in the 21st century and Christmas on Trenzalore with no year for the Trenzalore scenes') + _NOYEAR),
 ('252a2','date'): ('none', _D('setting gives Christmas on Trenzalore, spanning centuries, with no year') + _NOYEAR),
 ('216b1','date'): ('medium', _D('Meanwhile in the TARDIS (home video) gives Leadworth, 25 June 2010; our label is June 2010')),
 ('226c1','date'): ('none', _D('Bad Night (home video) gives the Doctor\'s TARDIS with no year') + _NOYEAR),
 ('235a','date'): ('medium', 'Private text: the post-production script of Dinosaurs on a Spaceship (private source, not committed; counts only): the opening scene heading is a pyramid and its caption gives Egypt 1334 BC, which is our label'),
 ('235a','place'): ('medium', 'Private text: the post-production script of Dinosaurs on a Spaceship (private source, not committed; counts only): 1 scene heading is the pyramid and 1 caption names Egypt, which is our place'),
 ('235c','place'): ('medium', 'Private text: the post-production script of Dinosaurs on a Spaceship (private source, not committed; counts only): 2 scene headings are the African plains, which is our place; the TARDIS.wiki setting page gives Africa in the early 20th century'),
 ('215d-11','place'): ('low', _D('setting page gives Earth and Gallifrey in 2009 and 2010; our place, the crashing TARDIS console in Earth orbit, is a more specific wording of the Earth setting that the page does not itself name')),
 ('225c','place'): ('low', 'Private text: the shooting script of The Big Bang (private source, not committed; counts only): 2 scene headings are dated 1996 (Amelia\'s garden and house), none names Leadworth; the TARDIS.wiki setting page gives London in the post-Pandorica timeline for 1996, so our Leadworth is consistent with the house scenes but not named in either source'),
 ('225d','place'): ('medium', 'Private text: the shooting script of The Big Bang (private source, not committed; counts only): 4 scene headings are Leadworth (3 the village hall, 1 the church); the TARDIS.wiki setting page gives the Pond house wedding on 26 June 2010, which is our label'),
 ('232b','place'): ('medium', _T('setting page gives an aborted timeline on 22 April 2011, which is our alternate Earth on that date')),
 ('231a2','place'): ('medium', _T('setting page names the Battle of Zaruthstra in 4037, which is our place and year')),
 ('233a','place'): ('low', _T('setting page gives the Christmas Eve 1938 opening with no named place; our Earth orbit for the exploding spaceship is consistent but not named')),
 ('231.5a','place'): ('none', _T('setting page gives the Rowbarton Estate in 2011; our place names the Sandringham Estate, a different estate'), 'wiki disagrees'),
 ('231.5b','place'): ('low', _T('setting page gives the Rowbarton Estate in 2011 and does not mention the doll\'s house; our pocket universe is the doll\'s house, consistent but not named')),
 ('238b','place'): ('low', 'Private text: the post-production script of The Angels Take Manhattan (private source, not committed; counts only): 2 scene headings are the New York street in 1938 and the Winter Quay scenes are the 1938 setting; no heading or line names the Empire State Building (0 mentions); the TARDIS.wiki setting page gives New York City in 1938, so our wording is more specific than either source'),
 ('NOV-11-NSA03','place'): ('none', 'Private text: the novel The Forgotten Army (private source, not committed; counts only): 145 mentions of New York, 25 of Manhattan, 8 of Central Park, 0 of London and 0 of the British Museum; the Tardis Wiki dump page gives New York City in 2010, so our London place is a different place', 'wiki disagrees'),
 ('NOV-11-NSA05','place'): ('none', 'Private text: the novel The King\'s Dragon (private source, not committed; counts only): 121 mentions of Geath, 0 of England, 0 of castle, 0 of siege; the Tardis Wiki dump page gives Geath, so our England is a different place', 'wiki disagrees'),
 ('NOV-11-NSA06','place'): ('medium', 'Private text: the novel The Glamour Chase (private source, not committed; counts only): 18 mentions of Shalford Heights and 20 of house, 30 of 1936; the Tardis Wiki dump page gives Shalford Heights in 1936, a country house, which is our place; the stored 2010 in our wording is not checked'),
 ('NOV-11-2IN1-02B','place'): ('low', _D('setting page gives Nevada in 1861; our American Old West frontier is the wider region, consistent; the decade in our wording is not checked')),
 ('NOV-11-2IN1-02A','place'): ('none', _D('setting page gives Chicago in 2222 and Parallife; our place is London, a different place'), 'wiki disagrees'),
 ('NOV-11-2IN1-03A','place'): ('none', _D('setting page gives the planet Hydron; our place is the deep ocean of Earth, a different place'), 'wiki disagrees'),
 ('NOV-11-2IN1-03B','place'): ('none', _D('setting page gives Xirrinda; our place is a flooded English village, a different place'), 'wiki disagrees'),
 ('NOV-11-2IN1-04A','place'): ('low', _D('setting page gives the Black Horizon and the Gloriana Scattering with no year stated; our orbital web in deep space is consistent but not named')),
 ('NOV-11-NSA08','place'): ('low', _D('setting page gives Italy in 1783; our Riviera sanatorium in Europe is the wider region, consistent; the year in our wording is not checked')),
 ('NOV-11-NSA17','place'): ('low', _D('setting page gives Klimtenburg in the 19th century; our Eastern European village is the wider region, consistent')),
 ('NOV-11-NSA16','place'): ('none', _D('setting page gives Dallas on 23 November 1963 and Semtis; our place is England, a different place'), 'wiki disagrees'),
}
HAND.update(HAND3)
HAND[('NOV-11-NSA15','date')] = (None, 'two-wiki audit (23 Dec 2026): 349 is the planet Sunlight 349, not a year; neither wiki gives an in-story year, so the date is unknown again', 'skipped: no year on the page')   # corrects the earlier misread
SETTING_NOTES = {
 '237a': 'TARDIS.wiki gives the main setting as London in the Year of the Slow Invasion with no calendar year; the 1890 it states is the Savoy Hotel side scene, not this beat',
 '237b': 'TARDIS.wiki gives the main setting as London in the Year of the Slow Invasion with no calendar year; the 1890 it states is the Savoy Hotel side scene, not this beat',
 '237c': 'TARDIS.wiki gives the main setting as London in the Year of the Slow Invasion with no calendar year; the 1890 it states is the Savoy Hotel side scene, not this beat',
}
CANT_FIND = set()

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def toks(s): return {t for t in re.findall(r"[a-z]{3,}", (s or '').lower().replace('’', "'")) if t not in GEN}
def spans(s):   # signed endpoints allowed (BCE ranges are negative): -2600--2500, -1500-100, 1970-1979
    out = []
    for p in s.split(';'):
        if not p: continue
        m = re.fullmatch(r'\s*(-?\d+)\s*-\s*(-?\d+)\s*', p)
        out.append((int(m.group(1)), int(m.group(2))) if m else (None, None))
    return [t for t in out if t[0] is not None]

def load_evidence(path=R + 'unrated_batch12_eleventh_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def story_medium(b, sibling_media):
    return b['v2'].get('media') or sibling_media.get((b['title']))


def decide_date(b, rows):
    """-> (rating or None for skip, source text, finding, flag)"""
    if b['id'] in SETTING_NOTES: return (None, rows[0]['source'], SETTING_NOTES[b['id']] + '; left unknown for a reading', 'skipped: multi-setting page')
    if not any((r['setting note'] or '').strip() for r in rows): return (None, rows[0]['source'], '%s has an empty setting field, so nothing was really looked up' % rows[0]['page'], 'skipped: empty setting field')
    S = int(math.floor(b['year'])); best = None
    # the stored LABEL decides (Chas, round 481): years written in the label; the plotting year is only a fallback and can give low at most
    lab = b.get('yearLabel') or ''
    # Chas, rounds 483-487: BCE labels are parsed (negative years), 'Nth century' labels give a range, and a relative or non-numeric label has no written year, so the plotting year is not a stated year
    bce = re.search(r'\b(BCE|BC|B\.C\.)', lab) is not None
    LY = {(-1 if bce else 1) * int(m.replace(',', '')) for m in re.findall(r'(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{3,4})(?![\d,])', lab) if 100 <= int(m.replace(',', '')) <= 9999 or ',' in m}
    LC = []
    for n in re.findall(r'(\d+)(?:st|nd|rd|th)\s+century', lab, re.I):
        n = int(n); LC.append((-(n * 100), -((n - 1) * 100 + 1)) if bce else ((n - 1) * 100 + 1, n * 100))
    for dcd in re.findall(r'(?<!\d)(\d{3})0s', lab): LC.append((int(dcd) * 10, int(dcd) * 10 + 9))   # a decade written in the label (the 1970s) is a range
    relative = bool(lab) and ((not LY and not LC and not re.search(r'(?<![\d,.])\d{3,}', lab)) or 'relative' in lab.lower() or 'spanning' in lab.lower())
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*(billion|million)', b.get('yearLabel') or '', re.I):   # Chas, round 487: 'about 5 Billion' is a written label year
        LY.add((-1 if bce else 1) * int(float(m.group(1)) * {'billion': 10 ** 9, 'million': 10 ** 6}[m.group(2).lower()]))
    for r in rows:
        Y = {int(y) for y in r['years stated'].split(';') if y}; RG = spans(r['year ranges stated']); CE = spans(r['century ranges stated'])
        if LY and Y & LY: lvl, why = 'medium', '%s states %s, as in our stored label' % (r['page'], '/'.join(str(y) for y in sorted(Y & LY)))
        elif LC and any(a <= y <= c for y in Y for a, c in LC): lvl, why = 'low', '%s states %s, inside the century written in our label' % (r['page'], '/'.join(str(y) for y in sorted(Y)))
        elif S in Y and not relative: lvl, why = 'low', '%s states %d, which matches only our plotting year, not a year written in the stored label' % (r['page'], S)
        elif (LY or LC) and (any(a <= y <= c for y in LY for a, c in RG + CE) or any(a <= lc[1] and lc[0] <= c for lc in LC for a, c in RG + CE)): lvl, why = 'low', '%s gives a range or decade that overlaps the years written in our label' % r['page']   # Chas, round 491: compare source ranges with the label's own interval, never with the plotting year
        elif r.get('years approximate') == '1' and LY and not relative and any(y >= 10000 and any(abs(l - y) / y < 0.01 for l in LY if l > 0) for y in Y): lvl, why = 'low', '%s gives c. %s (approximate in the source); a year written in our label is within 1%%' % (r['page'], '/'.join(str(y) for y in sorted(Y)))   # Chas, round 492: compare label years, never the plotting year, and never for a relative label
        elif len(Y) > 1: lvl, why = 'multi', '%s states several years (%s), none of them %d: probably another setting of a multi-setting story' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        elif Y and relative: lvl, why = 'multi', '%s states %s but our label is relative or non-numeric, so there is no written year to compare' % (r['page'], ' and '.join(str(y) for y in sorted(Y)))
        elif Y: lvl, why = 'conflict', '%s states %s, not %d' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        else: lvl, why = 'noyear', '%s gives no in-universe year' % r['page']
        if 'page summary' in r['source']:   # a summary is plot text, not a setting field: medium is capped to low, and 'no year' is not a finding
            if lvl == 'medium': lvl = 'low'
            if lvl == 'noyear': lvl, why = 'summary', why + ' (only a page summary was read)'
            if lvl == 'conflict': lvl, why = 'summary', why + ' (only a page summary was read, so a different year there is not a finding without scene evidence)'
        rank = {'medium': 3, 'low': 2, 'conflict': 1, 'multi': 0.5, 'noyear': 0, 'summary': -1}[lvl]
        if best is None or rank > best[0]: best = (rank, lvl, r['source'], why)
    rank, lvl, src, why = best
    if lvl == 'noyear' and relative: return (None, src, why + '; our label has no written year, so there is nothing to compare', 'skipped: no year in label')
    return {'medium': ('medium', src, why, ''), 'low': ('low', src, why, ''), 'noyear': ('none', src, why, ''), 'summary': (None, src, why + '; left unknown for a reading', 'skipped: summary only'), 'conflict': ('none', src, why + '; stored year not supported', 'wiki disagrees'), 'multi': (None, src, why + '; left unknown for a reading', 'skipped: multi-setting page')}[lvl]

def decide_place(b, rows):
    if not any((r['setting note'] or '').strip() or (r['places stated'] or '').strip() for r in rows): return (None, rows[0]['source'], '%s has an empty setting field, so nothing was really looked up' % rows[0]['page'], 'skipped: empty setting field')
    stored = toks(re.sub(r'\(.*?\)', '', b.get('location') or '')); best = None
    for r in rows:
        txt = r['places stated'] or r['setting note']
        pt = toks(txt); ov = stored & pt
        if not pt: lvl, why = 'noplace', '%s gives no place' % r['page']
        elif ov - REG: lvl, why = 'medium', '%s setting names %s' % (r['page'], ', '.join(sorted(ov - REG)))
        elif ov: lvl, why = 'low', '%s setting matches only the region (%s)' % (r['page'], ', '.join(sorted(ov)))
        else: lvl, why = 'nomatch', '%s names a place our wording does not match' % r['page']
        if 'page summary' in r['source'] and lvl == 'medium': lvl = 'low'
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
    SIBS = [b for fn in FILES for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']]
    for fn, b, med in cohort():
        rows = [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med or ''), []) if r['source'] != 'none']
        for field, key, fnc in (('date', 'dateRating', decide_date), ('place', 'placeRating', decide_place)):
            if b['v2'].get(key) != 'unknown': continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-'): out.append([b['id'], b['title'], med or '', field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; the build has no correction route for it', 'skipped: synthetic beat']); continue
            if (b['id'], field) in HAND and not rows:
                h = HAND[(b['id'], field)]; out.append([b['id'], b['title'], med or '', field, stored[:90], h[0], 'outside source (named in the finding)', 'see finding', 'hand reading: ' + h[1], h[2] if len(h) > 2 else '']); continue
            if not rows: out.append([b['id'], b['title'], med or '', field, stored, '', '', '', 'no page retrieved on 22 Dec 2026 (not in the dump, or the TARDIS.wiki page did not load)', 'skipped: no page retrieved']); continue
            rating, src, why, flag = fnc(b, rows)
            if (rating is None or (rating == 'none' and not flag)) and (b['id'], field) in HAND:   # a hand reading may replace a skip or a plain no-year none, never a flagged disagreement
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            if field == 'date' and rating == 'none' and ' not ' in str(why):   # a conflict is not claimed for one beat of a multi-beat story when a sibling beat of the same story carries the year the page gives
                py = {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', str(why).split(' not ')[0])}
                if any(o is not b and norm(o['title']) == norm(b['title']) and py & {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', o.get('yearLabel') or '')} for o in SIBS): rating, flag, why = None, 'skipped: multi-setting page', str(why).replace('; stored year not supported', '') + '; another beat of this story is set in that year, so no conflict is claimed for this beat'
            if rating is None and (b['id'], field) in HAND and not why.startswith('hand reading'):   # a hand reading may also settle a field the sibling check released as multi-setting
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            t = str(r[8])
            if t.startswith('hand reading: The Dude'): r[6] = 'The Dude (owner ruling, 22 Dec 2026)'
            elif t.startswith('hand reading: Chas (sourced)'): r[6] = 'Chas (sourced, 22 Dec 2026; locator in the finding)'
            elif t.startswith('hand reading: Private text'): r[6] = 'Private story text (shooting script, novel or novelisation; not committed; counts only; locator in the finding)'
            elif t.startswith('hand reading: Annual OCR'): r[6] = 'Doctor Who Annual OCR text (private source, not committed; pages in the finding)'
            elif t.startswith('hand reading: Doctor Who Companion'): r[6] = 'Doctor Who Companion article (secondary; read 22 Dec 2026)'
            elif t.startswith('hand reading: TARDIS.wiki'): r[6] = 'TARDIS.wiki (setting page read 22 Dec 2026)'   # Chas, round 487: a hand reading of a wiki page keeps its wiki family; outside is only for a real outside source
            else: r[6] = 'wiki page already on file (Tardis Wiki dump or TARDIS.wiki; one source family)'
            if r[7] == 'see finding': r[7] = ('TARDIS.wiki page for ' + r[1]) if t.startswith('hand reading: TARDIS.wiki') else ('Doctor Who Companion article on Scorched Earth') if t.startswith('hand reading: Doctor Who Companion') else ('locator named in the finding') if t.startswith('hand reading: Annual OCR') else 'locator named in the finding'
    for r in out:
        if not r[5] and r[0] in CANT_FIND and r[3] == 'date': r[8] = 'The Dude (22 Dec 2026) could not find this story anywhere: suspected not real; left unknown, no rating, pending a decision on whether it stays'
    return out

def step_of(rating, src, why):
    """Which step of the ladder gave this rating (plan amended on PR 144). Workflow provenance, not evidence quality."""
    if not rating: return ''
    if src.startswith('The Dude'): return 'The Dude'
    if src.startswith('Chas'): return 'Chas (sourced)'
    if str(why).startswith('hand reading'): return 'triage 1 (wikis)' if ('wiki' in src.lower()) else 'triage 2 (wider sources)'
    return 'sweep'

def apply(out):
    corr = []; led = []
    for bid, title, med, field, stored, rating, src, page, why, flag in out:
        if not rating:
            led.append([title, bid, field, stored, why, 'unrated batch 12 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 12, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 12, Eleventh Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 12 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch12_eleventh_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
