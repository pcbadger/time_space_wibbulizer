"""Sonic Sweep batch 8: the Fourth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Fourth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch8_fourth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch8_fourth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch8_fourth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_04']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('77a','place'): ('medium', 'Private text: the Target novelisation of Robot, The Giant Robot (private source, not committed; counts only, nothing quoted): UNIT 45 times'),
 ('77c','place'): ('medium', 'Private text: the Target novelisation of Robot, The Giant Robot (private source, not committed; counts only, nothing quoted): UNIT 45 times and Thinktank 58 times'),
 ('84a','place'): ('low', 'Private text: the Target novelisation of Pyramids of Mars (private source, not committed; counts only, nothing quoted): Priory 17 times and Scarman 117 times, but nothing on the future UNIT headquarters part of our wording', 'exact label not supported'),
 ('84c','place'): ('medium', 'Private text: the Target novelisation of Pyramids of Mars (private source, not committed; counts only, nothing quoted): Priory 17 times, Scarman 117 times and 1911 twice'),
 ('84e','place'): ('medium', 'Private text: the Target novelisation of Pyramids of Mars (private source, not committed; counts only, nothing quoted): Priory 17 times, Scarman 117 times and 1911 twice'),
 ('88','place'): ('medium', 'Private text: the Target novelisation of The Masque of Mandragora (private source, not committed; counts only, nothing quoted): San Martino 18 times and Italy 6 times'),
 ('100a','place'): ('low', 'Private text: the Target novelisation of The Ribos Operation (private source, not committed; counts only, nothing quoted): the White Guardian named 17 times, but the novelisation gives no setting for the Vortex part of our wording'),
 ('105b','place'): ('low', 'Private text: the Target novelisation of The Armageddon Factor (private source, not committed; counts only, nothing quoted): Shadow named 114 times (it is also a character), Citadel not named'),
 ('109b','place'): ('medium', 'Private text: the Target novelisation of Nightmare of Eden (private source, not committed; counts only, nothing quoted): Mandrel 66 times, jungle 27 times and Eden 40 times'),
 ('110b','place'): ('medium', 'Private text: the Target novelisation of The Horns of Nimon (private source, not committed; counts only, nothing quoted): Crinoth 16 times and Skonnos 52 times'),
 ('111a','place'): ('low', 'Private text: the Target novelisation of The Leisure Hive (private source, not committed; counts only, nothing quoted): Brighton 7 times, Argolis 100 times; the Brighton Beach scene is not separately counted'),
 ('114','place'): ('low', 'Private text: the Target novelisation of State of Decay (private source, not committed; counts only, nothing quoted): Hydrax 10 times; "pocket universe" only once'),
 ('116b','place'): ('low', 'Private text: the Target novelisation of The Keeper of Traken (private source, not committed; counts only, nothing quoted): clock 6 times, Grandfather not named'),
 ('80b','place'): ('low', 'Private text: the Target novelisation of Genesis of the Daleks (private source, not committed; counts only, nothing quoted): Time Ring 14 times, Nerva not named'),
 # Second research round (Clive, 23 Dec 2026, while The Dude was away): fresh TARDIS.wiki reads and private subtitles, novelisations and novels, counts only
 ('82', 'place'): ('medium', 'Private text: the episode subtitles of Terror of the Zygons (private source, not committed; counts only, nothing quoted): Loch Ness 9 times and Scottish twice; no Target novelisation in the private set'),
 ('83', 'date'): ('medium', 'Private text: the Target novelisation of Planet of Evil (private source, not committed; counts only, nothing quoted): the year 37,166 stated once (the subtitles never give a year); matches the stored label 37,166 CE'),
 ('84b', 'place'): ('low', 'Private text: the Target novelisation of Pyramids of Mars (private source, not committed; counts only, nothing quoted): "devastated" once and no wider description of a parallel Earth; consistent with, but less specific than, "Parallel Earth, devastated 1980"'),
 ('95', 'date'): ('none', 'TARDIS.wiki (read 23 Dec 2026) page for The Invisible Enemy has no infobox and gives no setting year (3922 and 4920 appear only in notes about other stories); the subtitles and the Target novelisation (private, counts only) never say 5000; nothing supports the stored 5000 CE (not a contradiction)'),
 ('96', 'date'): ('low', 'TARDIS.wiki (read 23 Dec 2026) page for Image of the Fendahl says no year is given on screen but a trailer for the previous story gave 1977; the stored label is Oct 1977 (the month is not sourced), so low'),
 ('101b', 'date'): ('none', 'TARDIS.wiki (read 23 Dec 2026) page for The Pirate Planet gives no date or year for the setting (only Zanak and Calufrax as places); the subtitles (private, counts only) never say 3300; nothing supports the stored ~3300 CE (not a contradiction)'),
 ('101c', 'date'): ('none', 'TARDIS.wiki (read 23 Dec 2026) page for The Pirate Planet gives no date or year for the setting (only Zanak and Calufrax as places); the subtitles (private, counts only) never say 3300; nothing supports the stored ~3300 CE (not a contradiction)'),
 ('107d', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) City of Death infobox lists Earth, the distant past, and the page says about 400 million years BC for the prologue and the return trip; the subtitles (private, counts only) say 400 million six times'),
 ('107d', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) City of Death page: the Doctor and Romana travel back to primordial Earth about 400 million years ago; matches "Earth, primordial, 400 Million BC"'),
 ('GAME-4-FASA5', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) page for City of Gold (game) gives the main setting as Manoa, Venezuela, in 1543; "Earth, South American El Dorado" is consistent but less specific. Flagged separately: our year 1532 differs from the 1543 on the page, so the date stays unknown'),
 ('COM-3-TVA07', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) page for The Dalek Revenge (Fourth Doctor, TV Comic 1251 to 1258, with Sarah Jane Smith) names the planet Ercos as the main setting; "Planet, Dalek assault outpost" is consistent but less specific. The stored label names TV Action #92-96 (a Third Doctor run), which the page does not support; listed for The Dude'),
 ('PDA-35', 'place'): ('low', 'Private text: the Past Doctor Adventures novel Asylum (private source, not committed; counts only, nothing quoted): asylum 22 times, sanctuary 4, planet 30, the year 3488 twice; no named planet and "psychiatric" never appears, so less specific than our wording'),
 ('PDA-31', 'place'): ('low', 'Private text: the Past Doctor Adventures novel Festival of Death (private source, not committed; counts only, nothing quoted): the years 2815 and 3012 each five or six times, loop 18, Infinite 7 and spaceport once; matches a time-looped place only broadly'),
 ('PDA-07a', 'place'): ('low', 'Private text: the Past Doctor Adventures novel Eye of Heaven (private source, not committed; counts only, nothing quoted): Peru 22 times but Andes never; Easter Island 10, Rapa Nui 29 and Portsmouth 23 times; the stored "Peruvian Andes expedition" is only partly supported'),
 ('PDA-07b', 'place'): ('low', 'Private text: the Past Doctor Adventures novel Eye of Heaven (private source, not committed; counts only, nothing quoted): England 10 times and Portsmouth 23, Victorian never; supports England only broadly'),
 ('NOV-3-GS', 'place'): ('medium', 'Private text: the Telos novella Ghost Ship (private source, not committed; counts only, nothing quoted): Queen Mary 9 times, liner 3, ocean 13, haunted 4, Southampton twice and New York 6; matches "haunted ocean liner"'),
 ('row486', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Stealers from Saiph: main setting Antibes, summer 1929 (publisher summary also 1929)'),
 ('row86', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Darkness of Glass: infobox Britain, 15 November 1907; the publisher summary says "It is 1907"'),
 ('row86', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Darkness of Glass: infobox Britain, 15 November 1907 (an English island with a castle)'),
 ('row108', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Movellan Grave: main setting London, 1980'),
 ('row108', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Movellan Grave: main setting London, 1980'),
 ('row604', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Valley of Death: settings 1873 Amazon rainforest, 1977 London and the Amazon, 1979 West London and the Luron mothership; matches London and Brazil'),
 ('row100', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Pursuit of History: main setting Yorkshire 1859 (train robbery 15 November 1859); a second setting is 2059 (space platform 237)'),
 ('row1267', 'date'): ('low', 'TARDIS.wiki (read 23 Dec 2026) The Ghosts of Gralstead: Gralstead House and London in October 1860 and April 1861 and the Congo in April 1861; the stored 1860 matches the first year only'),
 ('row1270', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Helm of Awe: main setting Bothness (a remote Shetland isle), 1977'),
 ('row65', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Wrath of the Iceni: main setting the year 60, Norfolk and Camulodunum (Colchester)'),
 ('OL-AG-HN3', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Circus of Doom: main settings Blandford in June 1832 and Nest Cottage on 24 December 2010; the stored 1832 matches the first'),
 ('OL-AG-DQ2', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Demon of Paris: main setting Paris in June 1894'),
 ('OL-AG-DQ3', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) A Shard of Ice: infobox The Murgin Pass, 1847'),
 ('row74', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) Phantoms of the Deep: infobox Mariana Trench, 2040'),
 ('row1269', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Genesis Chamber: no year; the place is a human colony world (a city and a commune outside it)'),
 ('row83', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) The Abandoned: main setting the Doctor\'s TARDIS, no year; the stored "Vortex" is consistent but less specific'),
 ('row1551', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) The Wondrous Box: main setting St Thomas, Ontario, 15 September 1885; the stored "Earth" is consistent but less specific'),
 ('row1560', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Old Rogue: main setting London, a cafe called the Old Rogue in Catford; no exact year'),
 ('row490', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Pyralis Effect: main setting The Myriad, a starship; no year (2009 is the release date)'),
 ('OL-AG-HN5', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) Hive of Horror (Tardis Wiki dump): Nest Cottage, 24 December 2010; Sussex is not on the page, so the stored "Sussex, England" is only partly supported'),
 ('row64', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) The Renaissance Man: Morovanian Museum on the planet Morovania Minor; no year'),
 ('row1321', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) Waiting for Gadot: main setting Erindra; no year'),
 ('row1673', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) Plague World: main setting Publius; no year'),
 ('row1537', 'place'): ('low', 'TARDIS.wiki (read 23 Dec 2026) Chain Reaction: main setting England, no year (2011 is the release date); the stored "Earth" is consistent but less specific'),
 ('row1215', 'place'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) Exploration Earth: The Time Machine: main setting Earth, the distant past; the plot sends the TARDIS back about 4,500 million years'),
 ('row82', 'date'): ('none', 'TARDIS.wiki (read 23 Dec 2026) Destroy the Infinite: names the colony planet Delafoss and gives no in-story year; nothing supports the stored ~1981 placeholder year (not a contradiction)'),
 ('NOV-4-COL', 'date'): ('medium', 'TARDIS.wiki (read 23 Dec 2026) page for The Cabinet of Light (novel) sets the story in London in 1949; the Telos novella text (private, counts only) gives 1949 once; matches the stored 1949 CE'),
 ('NOV-4-COL', 'place'): ('low', 'Private text: the Telos novella The Cabinet of Light (private source, not committed; counts only, nothing quoted): London 46 times, Berlin twice, Europe and "parallel" never; TARDIS.wiki gives London 1949; the stored "parallel timeline, 1949 Europe" is only partly supported'),
 ('VMA-02', 'place'): ('low', 'Private text: the Virgin Missing Adventures novel Evolution (private source, not committed; counts only, nothing quoted): England 5 times, Victorian 6, London 11 and Darwin once; supports England and the Victorian period only broadly'),
 ('VMA-15', 'place'): ('low', 'Private text: the Virgin Missing Adventures novel The English Way of Death (private source, not committed; counts only, nothing quoted): London 49 times, England 5 and the year 1930 four times; "country house" never; supports England in the 1930s only broadly'),
 ('VMA-25a', 'place'): ('medium', 'Private text: the Virgin Missing Adventures novel The Shadow of Weng-Chiang (private source, not committed; counts only, nothing quoted): Shanghai 41 times and Weng-Chiang 69'),
 ('VMA-25b', 'place'): ('medium', 'Private text: the Virgin Missing Adventures novel The Shadow of Weng-Chiang (private source, not committed; counts only, nothing quoted): London 20 times and Weng-Chiang 69'),
 ('100a', 'date'): ('none', 'tardis.guide (read 23 Dec 2026) story page for The Ribos Operation gives no year or era (the planet Ribos, opening scene inside the TARDIS); the subtitles and the Target novelisation (private, counts only) never say 1978; nothing supports the stored ~1978 CE (not a contradiction)'),
 ('GAME-4-FASA4', 'place'): ('low', 'tardis.guide (read 23 Dec 2026) story page for The Legions of Death (FASA module) gives the location as United Kingdom, England, with a Roman army and emperor lured into a trap by British tribesmen, and no year; "Europe, Roman frontier and alien incursion" is consistent but less specific'),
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

def load_evidence(path=R + 'unrated_batch8_fourth_evidence_v1.csv'):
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
    relative = bool(lab) and ((not LY and not LC and not re.search(r'(?<![\d,.])\d{3,}', lab)) or 'relative' in lab.lower())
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
            led.append([title, bid, field, stored, why, 'unrated batch 8 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 8, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 8, Fourth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 8 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch8_fourth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
