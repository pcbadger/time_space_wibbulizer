"""Sonic Sweep batch 5: the Twelfth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Twelfth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (167 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch5_twelfth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch5_twelfth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch5_twelfth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_12']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('256d', 'place'): ('low', 'Private text: the shooting script of Listen (private source, not committed; counts only, nothing quoted): 4 of 81 scene headings name orson from our wording, no heading names the ship, and 0 headings carry all the words of the place; TARDIS.wiki puts the end-of-the-universe scene on a planet the page does not name; the place is supported at scene-heading level only', 'exact label not supported'),
 ('259b', 'place'): ('low', 'Private text: the shooting script of Kill the Moon (private source, not committed; counts only, nothing quoted): 1 of 38 scene headings names the beach from our wording, 0 headings name the shoreline; TARDIS.wiki gives the Moon, 2049; the Earth beach is supported at scene-heading level only', 'exact label not supported'),
 ('267a', 'place'): ('medium', 'Private text: the shooting script of The Girl Who Died (private source, not committed; counts only, nothing quoted): 13 of 53 scene headings name the village from our wording, 0 headings say Viking; the Tardis Wiki dump page gives the 9th century and Norway; the village is supported at scene-heading level plus the wiki'),
 ('267b1', 'place'): ('low', 'Private text: the shooting script of The Woman Who Lived (private source, not committed; counts only, nothing quoted): 7 of 50 scene headings name the road from our wording and 16 of 50 name Hounslow Heath or Tyburn, 0 name the West Country; TARDIS.wiki gives London, 1651, Tyburn, and Hounslow per the writer; the road is supported, the region West Country is not', 'exact label not supported'),
 ('278a', 'place'): ('low', "Private text: the shooting script of Extremis (private source, not committed; counts only, nothing quoted): 3 of 45 scene headings name a university from our wording and 0 name St. Luke's; TARDIS.wiki gives a simulated Shadow Earth in 2017", 'exact label not supported'),
 ('278b', 'place'): ('medium', 'Private text: the shooting script of Extremis (private source, not committed; counts only, nothing quoted): 1 of 45 scene headings names the Vatican; TARDIS.wiki gives a simulated Shadow Earth in 2017, which our label records as a simulation; supported at scene-heading level'),
 ('278c', 'place'): ('medium', 'Private text: the shooting script of Extremis (private source, not committed; counts only, nothing quoted): 2 of 45 scene headings name CERN; TARDIS.wiki gives a simulated Shadow Earth in 2017, which our label records as a simulation; supported at scene-heading level'),
 ('278d', 'place'): ('medium', 'Private text: the shooting script of Extremis (private source, not committed; counts only, nothing quoted): 2 of 45 scene headings name the Pentagon; TARDIS.wiki gives a simulated Shadow Earth in 2017, which our label records as a simulation; supported at scene-heading level'),
 ('274b2', 'place'): ('low', 'TARDIS.wiki setting page for The Return of Doctor Mysterio (read 22 Dec 2026): lists the orbit above Earth among the settings, consistent with Earth orbit but not naming the ship'),
 ('282a1', 'place'): ('low', 'Tardis Wiki dump page for Twice Upon a Time (TV story): gives Antarctica, December 1986, consistent with the South Pole but less specific than our wording'),
 ('282a4', 'place'): ('low', 'Tardis Wiki dump page for Twice Upon a Time (TV story): gives Antarctica, December 1986, consistent with the South Pole but less specific than our wording'),
 ('COM-12-DWM04', 'date'): ('medium', 'TARDIS.wiki setting page for Blood and Ice (comic story) (read 23 Dec 2026): states 2048 (the Doctor says so), as in our stored label'),
 ('COM-12-DWM04', 'place'): ('none', 'TARDIS.wiki setting page for Blood and Ice (comic story) (read 23 Dec 2026): names Snowcap University, Antarctica (Earth), not a frozen ice colony world'),
 ('COM-12-DWM06', 'date'): ('medium', "TARDIS.wiki setting page for The Highgate Horror (comic story) (read 23 Dec 2026): states 1972 (the story's current setting), as in our stored label"),
 ('COM-12-DWM07', 'date'): ('none', 'TARDIS.wiki setting page for The Dragon Lord (comic story) (read 23 Dec 2026): main setting names an alien medieval world and gives no year, so nothing supports ~2610'),
 ('COM-12-DWM08', 'date'): ('medium', 'TARDIS.wiki setting page for Theatre of the Mind (comic story) (read 23 Dec 2026): states New York City, 1925, as in our stored label'),
 ('COM-12-DWM08', 'place'): ('none', 'TARDIS.wiki setting page for Theatre of the Mind (comic story) (read 23 Dec 2026): names New York City, not the Vortex and Dimensions'),
 ('COM-12-DWM09', 'date'): ('low', 'TARDIS.wiki setting page for Witch Hunt (comic story) (read 23 Dec 2026): gives the seventeenth century (Matthew Hopkins), inside the century of our label year 1645, but not the year itself'),
 ('COM-12-DWM09', 'place'): ('low', 'TARDIS.wiki setting page for Witch Hunt (comic story) (read 23 Dec 2026): gives the Coal Hill School Halloween fair, a forest and a lake in the past with the witchfinder Hopkins, consistent with 17th-century England but not naming it'),
 ('COM-12-DWM10', 'date'): ('low', 'TARDIS.wiki setting page for The Stockbridge Showdown (comic story) (read 23 Dec 2026): lists Stockbridge, Autumn 2016, and Intra-Venus, Inc. in the 82nd century; the 82nd century matches the century written in our label, the 2016 scene is another setting'),
 ('COM-12-DWM10', 'place'): ('medium', 'TARDIS.wiki setting page for The Stockbridge Showdown (comic story) (read 23 Dec 2026): main setting names Stockbridge, as in our label'),
 ('COM-12-DWM11', 'date'): ('medium', 'TARDIS.wiki setting page for The Pestilent Heart (comic story) (read 23 Dec 2026): main setting London, 1972, as in our stored label'),
 ('COM-12-DWM11', 'place'): ('low', 'TARDIS.wiki setting page for The Pestilent Heart (comic story) (read 23 Dec 2026): main setting London, consistent with our Greater London label but naming no more specific place'),
 ('COM-12-DWM12', 'place'): ('medium', 'TARDIS.wiki setting page for Moving In (comic story) (read 23 Dec 2026): names the Collins family home where the Doctor is staying, as in our label (the page gives no setting year)'),
 ('COM-12-DWM15', 'date'): ('medium', 'TARDIS.wiki setting page for Doorway to Hell (comic story) (read 23 Dec 2026): main setting London and another planet the page does not name, year 1973, as in our stored label'),
 ('COM-12-DWM15', 'place'): ('low', 'TARDIS.wiki setting page for Doorway to Hell (comic story) (read 23 Dec 2026): main setting London and another planet the page does not name, consistent with our London label but naming no more specific place'),
 ('COM-12-DWM16', 'date'): ('none', 'TARDIS.wiki setting page for The Soul Garden (comic story) (read 23 Dec 2026): main setting the Garden on Titan, no in-story year, so nothing supports ~3860'),
 ('COM-12-DWM20', 'date'): ('medium', 'TARDIS.wiki setting page for The Clockwise War (comic story) (read 23 Dec 2026): gives the main action in 2018 London, as in our stored label'),
 ('COM-12-DWM18', 'place'): ('none', 'TARDIS.wiki setting page for Matildus (comic story) (read 23 Dec 2026): names the Renath Archive in the spaceport of Cornucopia, not a planet called Matildus'),
 ('COM-12-DWM19', 'place'): ('none', 'TARDIS.wiki setting page for The Phantom Piper (comic story) (read 23 Dec 2026): main setting Athenia, a human colony on the Moon, not Hamelin in Europe'),
 ('CM01-0454', 'place'): ('medium', 'TARDIS.wiki setting page for Terrorformer (comic story) (read 23 Dec 2026): main setting lists Isen VI (25th century), as in our label'),
 ('CM01-0465', 'date'): ('low', 'TARDIS.wiki setting page for Clara Oswald and the School of Death (comic story) (read 23 Dec 2026): lists 2242 for the starliner bar scene and 2015 for the underwater scene; our label year 2242 is one of the years the page gives, but not the main setting', 'exact label not supported'),
 ('NOV-12-NSA02', 'date'): ('low', 'TARDIS.wiki setting page for Silhouette (novel) (read 23 Dec 2026): infobox gives London, January 1890s, a decade range that overlaps our 1894'),
 ('NOV-12-NSA05', 'date'): ('medium', 'TARDIS.wiki setting page for Big Bang Generation (novel) (read 23 Dec 2026): lists Sydney, December 2015, as in our stored label'),
 ('NOV-12-NSA05', 'place'): ('medium', 'TARDIS.wiki setting page for Big Bang Generation (novel) (read 23 Dec 2026): lists Sydney, as in our label'),
 ('NOV-12-NSA04', 'date'): ('none', 'TARDIS.wiki setting page for Royal Blood (novel) (read 23 Dec 2026): gives no calendar date (a quasi-medieval city-state Varuz), so nothing supports 1245'),
 ('NOV-12-NSA06', 'date'): ('none', 'TARDIS.wiki setting page for Deep Time (novel) (read 23 Dec 2026): main setting the Alexandria in the far future with no year, so nothing supports ~3880'),
 ('NOV-12-NSA08', 'place'): ('low', 'Tardis Wiki dump page for Diamond Dogs (novel): gives Kollo-Zarnista, 51st century, consistent with a diamond-mining colony world but not naming it'),
 ('row1427', 'date'): ('medium', 'TARDIS.wiki setting page for Death Among the Stars (audio story) (read 23 Dec 2026): states 2060, as in our stored label'),
 ('row1088', 'place'): ('medium', 'TARDIS.wiki setting page for War Wounds (audio story) (read 23 Dec 2026): starts at Coal Hill Secondary School and then an alien jungle (the planet is not named), as in our label (London is not stated)'),
 ('SHORT-12-BY', 'place'): ('none', "Tardis Wiki dump page for Behind You (short story): gives the Palace Theatre (24 December 2014) and Bishop's Palace (1902), not the TARDIS console"),
 ('NOV-12-LD01', 'date'): ('none', 'TARDIS.wiki setting page for The Terror of the Umpty Ums (short story) (read 23 Dec 2026): gives Earth in the 21st century, not 1996', 'wiki disagrees'),
 ('NOV-12-TLFT', 'date'): ('none', 'TARDIS.wiki setting page for The Gingerbread Trap (short story) (read 23 Dec 2026): gives no in-story date (only release dates), so nothing supports 2015'),
 ('row1746', 'place'): ('low', 'TARDIS.wiki setting page for R&J (audio story) (read 23 Dec 2026): lists Darillium among the settings in its continuity notes, consistent with our owner-listed planet, with no single setting stated'),
}
SETTING_NOTES = {}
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

def load_evidence(path=R + 'unrated_batch5_twelfth_evidence_v1.csv'):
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
    lab = re.sub(r'(?i)\b(floor|level|deck|sector|issue|vol(?:ume)?\.?|no\.?|part|episode|chapter|series|#)\s*\d+', ' ', lab)   # Chas, 23 Dec 2026: a floor, issue or part number in the label is not a year (The Doctor Falls: 'Floor 507')
    # Chas, rounds 483-487: BCE labels are parsed (negative years), 'Nth century' labels give a range, and a relative or non-numeric label has no written year, so the plotting year is not a stated year
    bce = re.search(r'\b(BCE|BC|B\.C\.)', lab) is not None
    LY = {(-1 if bce else 1) * int(m.replace(',', '')) for m in re.findall(r'(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{3,4})(?![\d,])', lab) if 100 <= int(m.replace(',', '')) <= 9999 or ',' in m}
    LC = []
    for n in re.findall(r'(\d+)(?:st|nd|rd|th)\s+century', lab, re.I):
        n = int(n); LC.append((-(n * 100), -((n - 1) * 100 + 1)) if bce else ((n - 1) * 100 + 1, n * 100))
    for dcd in re.findall(r'(?<!\d)(\d{3})0s', lab): LC.append((int(dcd) * 10, int(dcd) * 10 + 9))   # a decade written in the label (the 1970s) is a range
    relative = bool(lab) and (re.search(r'far future|distant future|unspecified|end of (the )?universe|outside normal time', lab, re.I) is not None) or bool(lab) and ((not LY and not LC and not re.search(r'(?<![\d,.])\d{3,}', lab)) or 'relative' in lab.lower())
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
            if rating is None and (b['id'], field) in HAND:
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            if field == 'date' and rating == 'none' and ' not ' in str(why):   # a conflict is not claimed for one beat of a multi-beat story when a sibling beat of the same story carries the year the page gives
                py = {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', str(why).split(' not ')[0])}
                if any(o is not b and norm(o['title']) == norm(b['title']) and py & {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', o.get('yearLabel') or '')} for o in SIBS): rating, flag, why = None, 'skipped: multi-setting page', str(why).replace('; stored year not supported', '') + '; another beat of this story is set in that year, so no conflict is claimed for this beat'
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    # Pass 3 two-wiki audit (23 Dec 2026): a rating from pass 1 that the second wiki does not support is withdrawn
    AUDIT_WITHDRAW = {('281b', 'date'): 'Two-wiki audit (23 Dec 2026): the "507" matched was the floor number (Floor 507 Solar Farm), not a year; Tardis Fandom and TARDIS.wiki both give no in-universe year; the label is Far Future; withdrawn, left unknown'}
    for r in out:
        if (r[0], r[3]) in AUDIT_WITHDRAW and r[5]: r[5], r[8], r[9] = '', AUDIT_WITHDRAW[(r[0], r[3])], 'withdrawn: two-wiki audit'
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            t = str(r[8])
            if t.startswith('hand reading: The Dude'): r[6] = 'The Dude (owner ruling, 22 Dec 2026)'
            elif t.startswith('hand reading: Chas (sourced)'): r[6] = 'Chas (sourced, 22 Dec 2026; locator in the finding)'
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
        looked = '23 Dec 2026' if '23 Dec 2026' in str(why) else LOOKED   # second pass (The Dude away; more research on 23 Dec 2026) is dated by its own finding
        if not rating:
            led.append([title, bid, field, stored, why, 'unrated batch 5 (%s): %s' % (looked, src or 'no source'), 'held: unrated batch 5, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (looked, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (looked, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (looked, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (looked, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 5, Twelfth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 5 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch5_twelfth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
