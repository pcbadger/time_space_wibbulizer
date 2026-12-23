"""Sonic Sweep batch 9: the Seventh Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Seventh Doctor file whose v2.dateRating or v2.placeRating is "unknown" (290 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch9_seventh_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch9_seventh_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch9_seventh_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_07']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('150b','place'): ('medium', 'Private text: the Target novelisation of Dragonfire (private source, not committed; counts only, nothing quoted): the starship name appears 24 times; a named place in the text; the word starship is not itself in the book', 'exact label not supported'),
 ('154b','place'): ('medium', 'Private text: the Target novelisation of The Greatest Show in the Galaxy (private source, not committed; counts only, nothing quoted): the gods appear 41 times and Ragnarok 22 times; the realm of the gods is supported; the exact word realm is not in the book', 'exact label not supported'),
 ('PDA-19','place'): ('medium', 'Private text: the novel of The Hollow Men (private source, not committed; counts only, nothing quoted): village appears 133 times and scarecrow 41 times; the village setting is supported; the word anomaly is not in the book', 'exact label not supported'),
 ('NOV-5-COD','place'): ('low', 'Private text: the novel of Citadel of Dreams (private source, not committed; counts only, nothing quoted): citadel appears 20 times; supports a citadel only, not the whole label'),
 ('VNA-11','place'): ('medium', 'Private text: the novel of The Highest Science (private source, not committed; counts only, nothing quoted): Sakkrat appears 55 times; the planet is named throughout'),
 ('VNA-14','place'): ('medium', 'Private text: the novel of Lucifer Rising (private source, not committed; counts only, nothing quoted): Eden appears 53 times; the planet is named throughout'),
 ('VNA-18','place'): ('medium', 'Private text: the novel of Iceberg (private source, not committed; counts only, nothing quoted): Antarctic appears 47 times and iceberg 47 times; the Antarctic setting is supported'),
 ('VNA-28b','place'): ('medium', 'Private text: the novel of Blood Harvest (private source, not committed; counts only, nothing quoted): Chicago appears 115 times and Prohibition 10 times; the Prohibition-era Chicago setting is supported'),
 ('VNA-28a','place'): ('low', 'Private text: the novel of Blood Harvest (private source, not committed; counts only, nothing quoted): vampire appears 65 times and E-space 3 times; the phrase pocket universe is not in the book; the setting is only partly supported', 'exact label not supported'),
 ('VNA-52','place'): ('medium', 'Private text: the novel of Christmas on a Rational Planet (private source, not committed; counts only, nothing quoted): New York appears 20 times; the city is named repeatedly'),
 ('VNA-58','place'): ('low', 'Private text: the novel of Eternity Weeps (private source, not committed; counts only, nothing quoted): moon appears 41 times and lunar 12 times; the phrase lunar base is not in the book', 'exact label not supported'),
 ('PDA-23','place'): ('medium', 'Private text: the novel of Bullet Time (private source, not committed; counts only, nothing quoted): Hong Kong appears 40 times; Macau does not appear; Hong Kong is supported, Macau is not', 'exact label not supported'),
 ('VNA-55','place'): ('low', 'Private text: the novel of Damaged Goods (private source, not committed; counts only, nothing quoted): London appears 12 times and housing 11 times; a London housing setting is only lightly supported'),
 ('PDA-38','place'): ('none', 'Private text: the novel of Storm Harvest (private source, not committed; counts only, nothing quoted): Coralee appears 77 times and planet 41 times; Delphon, the name in our label, appears 0 times; the book sets it on a different named colony planet', 'place disagrees'),
 ('PDA-46','place'): ('low', 'Private text: the novel of Prime Time (private source, not committed; counts only, nothing quoted): Blinni-Gaar appears 31 times, studio 73 and broadcast 4; satellite and intergalactic appear 0 times; the broadcast setting is supported, the satellite is not', 'exact label not supported'),
 ('PDA-45','place'): ('low', 'Private text: the novel of Heritage (private source, not committed; counts only, nothing quoted): Heritage appears 135 times, planet 39 and Earth 37; excavation and archaeology appear 0 times; a planet named Heritage is supported, the excavation wording is not', 'exact label not supported'),
 ('PDA-61','place'): ('low', 'Private text: the novel of The Algebra of Ice (private source, not committed; counts only, nothing quoted): ice appears 177 times, Earth 33 and Cambridge 2; Arctic and Antarctic appear 0 times; an Earth setting is supported, the Arctic is not', 'exact label not supported'),
 ('VNA-10','place'): ('low', 'Private text: the novel of Transit (private source, not committed; counts only, nothing quoted): Transit appears 45 times, station 131, Pluto 23 and solar system 4; KTE appears 0 times; an outer solar system station is supported, the name KTE is not', 'exact label not supported'),
 ('VNA-12','place'): ('low', 'Private text: the novel of The Pit (private source, not committed; counts only, nothing quoted): the Pit appears 14 times, Althosian 20 and planet 153; the title place is named, nothing more is confirmed about it'),
 ('VNA-20b','place'): ('medium', 'Private text: the novel of The Dimension Riders (private source, not committed; counts only, nothing quoted): Q4 appears 40 times, space station 8 and survey 30; the station is named repeatedly'),
 ('VNA-30','place'): ('low', 'Private text: the novel of First Frontier (private source, not committed; counts only, nothing quoted): New Mexico appears 9 times, Nevada 6 and Earth 89; Roswell appears 0 times; an American Earth setting is supported, Roswell by name is not', 'exact label not supported'),
 ('VNA-33','place'): ('low', 'Private text: the novel of Parasite (private source, not committed; counts only, nothing quoted): the Artifact appears 152 times and sphere 9; Dyson appears 0 times; a vast space construct is supported, the phrase Dyson sphere is not', 'exact label not supported'),
 ('VNA-39','place'): ('medium', 'Private text: the novel of Original Sin (private source, not committed; counts only, nothing quoted): Earth Empire appears 12 times, Empire 80 and Earth 173; the Earth Empire setting is supported'),
 ('VNA-42b','place'): ('low', 'Private text: the novel of Toy Soldiers (private source, not committed; counts only, nothing quoted): England appears 7 times, London 11 and 1995 4 times; Septangy appears 16 times for the other setting; an English setting is only lightly supported', 'exact label not supported'),
 ('VNA-45','place'): ('low', 'Private text: the novel of Shakedown (private source, not committed; counts only, nothing quoted): Rutan appears 140 times, Sontaran 188, Sentarion 76 and Megerra 16; outer solar appears 0 times; the Sontaran-Rutan war is supported, an outer solar system location is not', 'exact label not supported'),
 ('VNA-53','place'): ('medium', 'Private text: the novel of Return of the Living Dad (private source, not committed; counts only, nothing quoted): Caldwell appears 38 times, village 10 and 1983 3 times; England appears once; the village setting is supported'),
 ('VNA-56','place'): ('low', "Private text: the novel of So Vile a Sin (private source, not committed; counts only, nothing quoted): Empire appears 49 times, Cassandra 19 and homeworld 3; Earth Empire appears 0 times; Roz's homeworld is only partly supported", 'exact label not supported'),
 ('VNA-07','place'): ('medium', "Private text: the novel of Cat's Cradle: Witch Mark (private source, not committed; counts only, nothing quoted): Tír na appears 70 times, Llanfer 37 and Wales 13; the other-world setting named in our label is supported"),
 ('VNA-06','place'): ('low', "Private text: the novel of Cat's Cradle: Warhead (private source, not committed; counts only, nothing quoted): London appears 15 times and Earth 15; an Earth setting is supported; the label gives no more than the region"),
 ('VNA-31','place'): ('none', "Private text: the novel of St Anthony's Fire (private source, not committed; counts only, nothing quoted): Betrushia appears 73 times and Massatoris 30; Pharos, the name in our label, appears 0 times; the book names a different planet", 'place disagrees'),
 ('VNA-16','place'): ('none', 'Private text: the novel of Shadowmind (private source, not committed; counts only, nothing quoted): Tairngire appears 37 times and Arden 101; Magla, the name in our label, appears 0 times; the book names different worlds', 'place disagrees'),
 ('VNA-36','place'): ('none', 'Private text: the novel of Infinite Requiem (private source, not committed; counts only, nothing quoted): Gadrell appears 47 times and Taprid 3; Lethe, the name in our label, appears 0 times; the book names a different planet', 'place disagrees'),
 ('VNA-17b','place'): ('none', 'Private text: the novel of Birthright (private source, not committed; counts only, nothing quoted): Antykhon appears 37 times and London 50; Antimar, the name in our label, appears 0 times; the book names a different planet', 'place disagrees'),
 ('VNA-43','place'): ('none', 'Private text: the novel of Head Games (private source, not committed; counts only, nothing quoted): Detrios appears 54 times and Avalone 14; Draconia, the name in our label, appears 0 times; the book names different planets', 'place disagrees'),
 ('VNA-48','place'): ('none', 'Private text: the novel of Sleepy (private source, not committed; counts only, nothing quoted): Dione appears 30 times and Yemaya 26; Tersurus, the name in our label, appears 0 times; the book names different places', 'place disagrees'),
 ('VNA-49','place'): ('none', 'Private text: the novel of Death and Diplomacy (private source, not committed; counts only, nothing quoted): Moriel appears 31 times and Dagellan 9; Dellah, the name in our label, appears 0 times; the book names different places', 'place disagrees'),
 ('VNA-47','place'): ('none', 'Private text: the novel of Warchild (private source, not committed; counts only, nothing quoted): London appears 29 times; Tarsis, the name in our label, appears 0 times; the book is set in London, not on a planet of that name', 'place disagrees'),
 ('VNA-58','date'): ('low', 'Private text: the novel of Eternity Weeps (private source, not committed; counts only, nothing quoted): 2003 appears twice and 1996 three times; our 2003 is stated, but only twice, so it is not a firm reading'),
 ('VNA-21b','date'): ('low', 'Private text: the novel of The Left-Handed Hummingbird (private source, not committed; counts only, nothing quoted): 1519 appears twice, 1487 six times, Tenochtitlan 32 times and Aztec 52; our 1519 is stated but is not the only year used'),
 ('162','date'): ('medium', 'Private text: the broadcast subtitles of the TV Movie (private source, not committed; counts only, nothing quoted): December appears 3 times, 1999 3 times and 30th once; the stated day and year are supported'),
 ('162','place'): ('medium', 'Private text: the broadcast subtitles of the TV Movie (private source, not committed; counts only, nothing quoted): San Francisco appears twice; the city is named'),
 ('155','date'): ('low', 'Private text: the broadcast subtitles of Battlefield (private source, not committed; counts only, nothing quoted): the year 1997 appears 0 times and the future 4 times; the Tardis Wiki dump setting for the novelisation reads late 1990s, which is consistent with our approximate year but not a firm reading'),
 ('SS-6-SW','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the story text puts the Doctor and Mel in wartime England (Pax Lucis, German planes and soldiers); our label says a Dalek weapons proving ground on a planet', 'place disagrees'),
 ('COM-7-DWM08','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Mekrom; our label names a Mogor industrial world', 'place disagrees'),
 ('COM-7-DWM09','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Tojana; our label says Earth, a coastal lighthouse', 'place disagrees'),
 ('COM-7-DWM06','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Ryos; our label says the Time Vortex', 'place disagrees'),
 ('COM-7-DWM14','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the library world of Catalog; our label says a cosmic void and a star-eater', 'place disagrees'),
 ('COM-7-DWM23','place'): ('none', "Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the inside of the Doctor's TARDIS; our label says a shape-shifter colony planet", 'place disagrees'),
 ('COM-7-DWM22','place'): ('none', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is England in the 1970s (the Doctor retells a Sea Devils crisis); our label says an orbital station in deep space', 'place disagrees'),
 ('COM-7-DWM12','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Hell, which the Daleks have conquered; our label says a planet at the Dalek warfront, so only the kind of place matches', 'exact label not supported'),
 ('COM-7-DWM26','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Sorsha; our label says a planet, a mourning citadel, so only the kind of place matches', 'exact label not supported'),
 ('COM-7-YB95','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the planet Jaxus; our label says a planet with an evolving biosphere, so only the kind of place matches', 'exact label not supported'),
 ('COM-7-DWM24','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is 1950s Nevada, United States; our label says Earth, a wartime frontline, so only the region matches', 'exact label not supported'),
 ('COM-7-DWM16','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is Britain in the 5th or 8th century; our label says England, so only the region matches', 'exact label not supported'),
 ('COM-7-DWM28','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is Westmouth, with the war memorial central to the summary; our label names a war memorial on Earth'),
 ('COM-7-DWM33','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is Lifton, England, 1855; our label says the English countryside'),
 ('row257','place'): ('low', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the mining colony Brightedge; our label names a different, generic planet, so only the kind of place matches', 'exact label not supported'),
 ('row739','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is Antarctica, 2012; our label says the Antarctic'),
 ('row770','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is Ranulph Fiennes Base, 2045, in Antarctica; our owner list says Antarctica'),
 ('row791','place'): ('medium', "Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is a moonbase, 2044, in an alternate timeline; our label says the Reich's moon base"),
 ('row328','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting is the Capitol; our label says Gallifrey, the Capitol and the Academy'),
 ('row1207','date'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting list gives Tarsus Six, 49th century and the Obscura, 49th century; our label says the 49th century'),
 ('row1207','place'): ('medium', 'Tardis Wiki dump (setting and summary read 23 Dec 2026): the setting list gives Tarsus Six; our label names Tarsus Six'),
 ('DCTT-7TH-1','place'): ('medium', 'TARDIS.wiki (setting page read 23 Dec 2026): the Death Comes to Time page lists Santiny among its main settings; our label names the planet Santiny'),
 ('DCTT-7TH-2','place'): ('medium', 'TARDIS.wiki (setting page read 23 Dec 2026): the Death Comes to Time page lists Alpha Canis One among its main settings; our label names the planet Alpha Canis One'),
 ('P31-1783','place'): ('none', 'TARDIS.wiki (setting page read 23 Dec 2026): the Davros (short story) page, printed in DWPM 1 (1994), gives no story location and no year (its summary is marked to be added); the generic planet and Skaro in our label are not supported by it'),
 ('COM-7-TITAN','date'): ('medium', 'TARDIS.wiki (setting page read 23 Dec 2026): the Operation Volcano page lists Maralinga, Australia, 14 to 21 May 1967 and French Guiana, 16 April 2029; our label says 1967 for the main setting'),
 ('COM-7-TITAN','place'): ('low', 'TARDIS.wiki (setting page read 23 Dec 2026): the Operation Volcano page lists Maralinga, Australia and French Guiana; our label says Earth, so only the region matches', 'exact label not supported'),
 ('TLV-7TH-01','date'): ('low', 'TARDIS.wiki (setting page read 23 Dec 2026): the page gives no year but places the story in the Dark Times (Ancient Days); our label says Dark Times, so the era matches and the number of years is not supported'),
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

def load_evidence(path=R + 'unrated_batch9_seventh_evidence_v1.csv'):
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
            if (rating is None or (rating == 'none' and not flag)) and (b['id'], field) in HAND:   # a hand reading may replace a skip or a plain no-year none, never a flagged disagreement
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
            led.append([title, bid, field, stored, why, 'unrated batch 9 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 9, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 9, Seventh Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 9 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch9_seventh_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
