"""Sonic Sweep batch 6: the Sixth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Sixth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (167 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch6_sixth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch6_sixth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch6_sixth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_06']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
# Pass 3 (The Dude, 23 Dec 2026: "do some checks with Chas, and do not forget there is more than one wiki"): second-wiki audit. The TARDIS.wiki pages were read on 23 Dec 2026 and recorded in the evidence CSV next to the Tardis Wiki dump rows; the two wikis are one source family (medium ceiling).
# AUDIT: results the audit overturned. A field listed here is left unknown (not none) with the reason, because the second wiki shows the first reading was not a clean conflict.
AUDIT = {
 ('MD-6-COM-SOTC', 'date'): 'Supremacy of the Cybermen is a multi-setting story (Cyber-Earth 2006, Sontar in the 24th century, the end of the universe, a prehistoric Silurian Ark) on both wikis, so the 2006 on the page is one setting among several and does not contradict our 2016; left unknown, not none',
 ('NOV-6-GB03', 'place'): 'the two wikis differ: Tardis Wiki gives the planet Mandara, TARDIS.wiki gives Prydos on Gallifrey (the refugee camp Riff City), which is consistent with our Gallifrey; not a clean conflict, so left unknown, not none',
 ('YB-92-7TH', 'place'): 'the two wikis differ: only the Tardis Wiki dump names a place (the United States, mid-22nd century); TARDIS.wiki gives no location and says only that the narrator is a young American soldier of the 22nd century, who never meets the Doctor, so the soldier may not be where the Doctor is; not a clean conflict, left unknown, not none',
}
HAND = {
 ('NOV-6-SB', 'place'): ('medium', 'Chas (sourced): Something Borrowed is set on the planet Koturia, the wedding venue; the official BBC news item (Richelle Mead named as Sixth Doctor ebook author) and the Penguin publisher page both name the planet; TARDIS.wiki (read 23 Dec 2026) also gives Koturia, a Las Vegas-style wedding world; our wording (a planet with a wedding palace) is consistent and less specific'),
 ('row654', 'place'): ('low', 'Private text: the Big Finish sample transcript of Project: Twilight (6 sample tracks only, counts only, nothing quoted): Bermondsey appears once and London once, both within 25 lines of a Doctor line; 2001 and Norway never appear in the sample; so Bermondsey in London is lightly supported, the year is not checked', 'exact label not supported'),
 ('row592', 'date'): ('low', 'Private text: the Big Finish sample transcript of Point of Entry (5 sample tracks only, counts only, nothing quoted): 1590 appears once, Marlowe twice and Faustus 4 times, all within 25 lines of a Doctor line; the year 1590 and the Marlowe period are supported, the summer is not checked'),
 ('row592', 'place'): ('low', 'Private text: the Big Finish sample transcript of Point of Entry (5 sample tracks only, counts only, nothing quoted): London appears 3 times and Marlowe twice, all within 25 lines of a Doctor line; London in 1590 is supported'),
 ('row741', 'place'): ('low', 'Private text: the Big Finish sample transcript of 100BC (6 sample tracks only, counts only, nothing quoted): Rome appears twice and Roman twice, all within 25 lines of a Doctor line, Republic once and 101 once; Rome is lightly supported, the year is not checked'),
 ('139a', 'place'): ('low', "Private text: the Target novelisation of Attack of the Cybermen (counts only, nothing quoted): London appears 11 times (6 within 25 lines of a Doctor line), Telos 34 and 1985 four times, but Totter's Lane and Shoreditch never appear; so London in 1985 is supported (with the wiki page) but the address in our label is not stated", 'exact label not supported'),
 ('143b', 'place'): ('medium', 'Private text: the Target novelisation of Timelash (counts only, nothing quoted): Highlands 2 times, Scotland 4, Scottish 1 (all within 25 lines of a Doctor line) and Karfel 86; with the wiki page (Karfel and Scotland, 1885) the Scottish Highlands setting is supported; the year 1885 is not written in the text'),
 ('145a', 'place'): ('medium', "Private text: the Target novelisation of The Mysterious Planet (counts only, nothing quoted): the spelling Ravolox appears 12 times, all within 25 lines of a Doctor line, London 3 and Earth 14, and 'two million' once; with the wiki page (Ravolox, London, circa 2,000,000 AD) the planet is supported; our label spells it Ravalox"),
 ('PDA-33', 'place'): ('low', "Private text: the Past Doctor Adventure Grave Matter (counts only, nothing quoted): village appears 92 times (91 within 25 lines of a Doctor line), Sheldon 165, Folly 42 and tomb 5; England and 1985 never appear; so a village with a tomb is supported (wiki: Sheldon's Folly, Earth) but England is not stated", 'exact label not supported'),
 ('PDA-71', 'place'): ('low', 'Private text: the Past Doctor Adventure Synthespians (counts only, nothing quoted): London appears 29 times (29 within 25 lines of a Doctor line), 1960s words 20, New Earth 18 and Hollywood once; so London in the 1960s is supported, but the story also uses New Earth (wiki: New Earth Republic, 101st century), so our single place is incomplete', 'exact label not supported'),
 ('PDA-59', 'place'): ('none', 'Private text: the Past Doctor Adventure Blue Box (counts only, nothing quoted): Washington appears 18 times (15 within 25 lines of a Doctor line) and 1981 once, but London only once and 1985 never; the wiki page also says Washington DC, 1981 and 1982; so our London wording is not supported', 'source disagrees'),
 ('PDA-05', 'place'): ('medium', 'Private text: the Past Doctor Adventure Business Unusual (counts only, nothing quoted): London appears 14 times (11 within 25 lines of a Doctor line) and toy 23; with the wiki page (England, 1989) a London setting is supported; the year in the text is 1989 (88 times), not our 1986'),
 ('PDA-49a', 'place'): ('low', 'Private text: the Past Doctor Adventure The Quantum Archangel (counts only, nothing quoted): Earth appears 81 times (80 within 25 lines of a Doctor line), London 26 and 2003 three times (wiki: London, 2003); Earth is supported but our 2001 wording is not', 'exact label not supported'),
 ('PDA-49b', 'place'): ('low', 'Private text: the Past Doctor Adventure The Quantum Archangel (counts only, nothing quoted): Kronos appears 71 times (66 within 25 lines of a Doctor line) and Moon 19; so a Kronos setting is supported but the Time Vortex wording is not checked', 'exact label not supported'),
 ('PDA-64', 'place'): ('low', 'Private text: the Past Doctor Adventure Spiral Scratch (counts only, nothing quoted): Norfolk, Suffolk or Anglia 9 times (6 within 25 lines of a Doctor line), 195x years 16 (15 near), winter 5 and Carsus 59; so East Anglia in the 1950s is supported, but the story also uses Carsus, Janus 8 and Schyllus (wiki), so our single place is incomplete', 'exact label not supported'),
 ('VMA-09', 'place'): ('low', 'Private text: the Virgin Missing Adventure Time of Your Life (counts only, nothing quoted): Torrok appears 35 times (25 within 25 lines of a Doctor line) and 2191 three times (wiki: Torrok, 2191); a planet named Torrok is supported but the pleasure-world and syndicate wording is not checked', 'exact label not supported'),
 ('VMA-23', 'place'): ('low', 'Private text: the Virgin Missing Adventure Killing Ground (counts only, nothing quoted): Agora appears 64 times (57 within 25 lines of a Doctor line), Cybermen words 409, hunt 2 and preserve once; a planet Agora with Cybermen is supported but the hunting-preserve wording is not', 'exact label not supported'),
 ('VMA-27', 'place'): ('low', 'Private text: the Virgin Missing Adventure Burning Heart (counts only, nothing quoted): Adjudicator words appear 157 times (110 within 25 lines of a Doctor line), Habitat 82 (53 near), forge 7 and 3174 once (wiki: The Habitat, 3174); an Adjudicator-run habitat is supported but the forge-world wording is weak', 'exact label not supported'),
 ('PDA-08', 'place'): ('low', 'Private text: the Past Doctor Adventure Mission Impractical (counts only, nothing quoted): Veltroch appears 132 times (101 within 25 lines of a Doctor line), Jack Chance 13, Glitz 260 and heist or robbery 3; so a Veltroch-based heist is supported but the Galactic Federation wording is not checked', 'exact label not supported'),
 ('PDA-41a', 'date'): ('low', 'Private text: the Past Doctor Adventure The Shadow in the Glass (counts only, nothing quoted): 2001 appears 9 times (8 within 25 lines of a Doctor line); the year is supported, the month October is not checked'),
 ('PDA-41a', 'place'): ('none', 'Private text: the Past Doctor Adventure The Shadow in the Glass (counts only, nothing quoted): Surrey and Redhill never appear, while Turelhampton appears 47 times (36 near a Doctor line), Dorset 23 and Cornwall 6; so our Surrey wording is not supported', 'source disagrees'),
 ('PDA-41b', 'date'): ('low', 'Private text: the Past Doctor Adventure The Shadow in the Glass (counts only, nothing quoted): 1945 appears 17 times (10 within 25 lines of a Doctor line); the year is supported, the month April is not checked'),
 ('PDA-41b', 'place'): ('medium', 'Private text: the Past Doctor Adventure The Shadow in the Glass (counts only, nothing quoted): Berlin appears 34 times (21 within 25 lines of a Doctor line) and bunker 43 (34 near); so a bunker in Berlin is supported'),
 ('row589', 'place'): ('low', 'Private text: the Big Finish sample transcript of Leviathan (counts only, nothing quoted): Leviathan 18, shuttle 7 and Earth 22 within 25 lines of Doctor lines; consistent with a space setting near Earth, less specific than our wording (the wiki page puts it in the 25th century).'),
 ('S23-PLAN-1', 'place'): ('none', 'Wiki page of the audio story (read on file 23 Dec 2026) gives Blackpool, 1986; the stored place is the Vortex. Sample transcript counts (counts only): Blackpool 6, Toymaker 17, arcade 9.', 'wiki disagrees'),
 ('row593', 'place'): ('low', 'Private text: the Big Finish sample transcript of The Song of Megaptera (counts only, nothing quoted): Megaptera 14, Orcus 2 and whale 61; consistent with a space setting, no more specific.'),
 ('row609', 'place'): ('low', 'Private text: the Big Finish sample transcript of Power Play (counts only, nothing quoted): England appears and Chernobyl 2, Earth 12 within 25 lines of Doctor lines; supports an Earth setting, mid-1980s not tested.'),
 ('row741', 'date'): ('low', 'Private text: the Big Finish sample transcript of 100BC (counts only, nothing quoted): 101 appears twice, BC 4, Roman 11 and October 6, January 0; the year is supported, the months are not tested.'),
 ('row645', 'place'): ('low', 'Private text: the Big Finish sample transcript of The Holy Terror (counts only, nothing quoted): TARDIS 36, Tacitus 14 and prison 4 within 25 lines of Doctor lines; consistent with our wording.'),
 ('COM-6-VOY', 'place'): ('medium', 'Private text: the Voyager graphic novel OCR (counts only, nothing quoted): Astrolabus 10, Voyager 13, Frobisher 15 and Antarctica 1; with the wiki page (edge of the universe, Antarctica, Astrolabus, Voyager) this supports our wording.'),
 ('row690', 'place'): ('medium', 'Wiki page already on file (setting note, read 23 Dec 2026): the planet Vilag, matching our Vilag setting.'),
 ('row706', 'place'): ('medium', 'Wiki page already on file: the planet Vilag (Galen), matching our wording.'),
 ('row1539', 'place'): ('medium', 'TARDIS.wiki page of the story (read 23 Dec 2026): the planet Sonti with twin suns (Sontila), matching our Sonti.'),
 ('row205', 'place'): ('medium', 'TARDIS.wiki page of the story (read 23 Dec 2026): Space Station Zenobia orbiting the gas giant Etarho, matching our Zenobia.'),
 ('row231', 'place'): ('medium', 'TARDIS.wiki page of the story (read 23 Dec 2026): the bubble-city Atrium 10-70 (year 2527), matching our Atrium 10-70.'),
 ('row674', 'date'): ('low', 'TARDIS.wiki page of the story (read 23 Dec 2026): early 18th century, 1703 at the latest; the framing story is in Sheffield in the early 2000s. Our c.1700 is consistent but approximate.'),
 ('row674', 'place'): ('medium', 'TARDIS.wiki page of the story (read 23 Dec 2026): Caribbean Sea and the Ruby Islands, matching our wording.'),
 ('row507', 'place'): ('none', "TARDIS.wiki page of the story (read 23 Dec 2026): Los Angeles, 2009; Krontep is only the continuity of The Widow's Assassin. The stored place is Krontep.", 'wiki disagrees'),
 ('row732', 'place'): ('low', 'TARDIS.wiki page of the story (read on file): Obsoletion Valley, 32nd century; our planet-with-no-name setting is consistent but less specific.'),
 ('row847', 'place'): ('low', 'Wiki page already on file: Baikonur and the Moon; our Russia is consistent but less specific.'),
 ('row1205', 'place'): ('low', 'Wiki page already on file: the Santa Maria in the Caribbean, 12 October 1492; our Caribbean is consistent but the page is more specific.'),
 ('row1735', 'date'): ('low', 'Wiki page already on file names the Great Storm; its date (26 November 1703, Old Style) is general knowledge and not stated on the page, so only low.'),
 ('row1251', 'date'): ('low', 'Wiki page already on file: the Roanoke colony; the 1590 date is not stated on the page, so only low.'),
 ('row208', 'date'): ('low', 'Wiki page already on file: Victorian London with Jago and Litefoot; our 1890 is consistent with that era but the year is not stated.'),
 ('row226', 'date'): ('low', 'Wiki page already on file: the Terra Nova expedition; 1910 is consistent but the page gives no year, so only low.'),
 ('MD-6-COM-TTA', 'date'): ('low', 'Wiki page already on file: summary says London, 1993; our Nov 1993 matches the year only.'),
 ('COM-6-DWM17', 'place'): ('none', 'Wiki page already on file: the setting is the TARDIS; the stored place is a metamorphic colony planet.', 'wiki disagrees'),
 ('S23-PLAN-4', 'date'): ('none', 'Wiki page of the audio story on file: Hollowdean, 1980s England; the stored date is about 3745 CE.', 'wiki disagrees'),
 ('S23-PLAN-4', 'place'): ('none', 'Wiki page of the audio story on file: Hollowdean, England; the stored place is the Vortex.', 'wiki disagrees'),
 ('ANN-78-01', 'place'): ('none', 'Wiki page already on file: the abandoned planet Tuven III; the stored place is the planet Quan.', 'wiki disagrees'),
 ('YB-92-7TH', 'place'): ('none', 'Wiki page already on file: the United States in the mid-22nd century; the stored place is England.', 'wiki disagrees'),
 ('NOV-6-GB03', 'place'): ('none', 'Wiki page already on file: the planet Mandara; the stored place is Gallifrey.', 'wiki disagrees'),
 ('SS-8-TSB', 'place'): ('none', 'Wiki page already on file: Wessex in the 9th century; the stored place is a besieged colony planet.', 'wiki disagrees'),
 ('GAME-6-WAR', 'date'): ('none', 'Wiki page already on file: Quantain 2743 and Paris 1814; the stored date is about 3655 CE.', 'wiki disagrees'),
 ('GAME-6-WAR', 'place'): ('none', 'Wiki page already on file: Quantain and Paris; the stored place is deep space.', 'wiki disagrees'),
 ('NOV-6-GB01b', 'date'): ('low', 'Wiki page already on file gives the year 2056, matching our 2056 CE.'),
}
SETTING_NOTES = {
 'DEC-1-6TH': 'namesake: the wiki page Time of Your Life (novel) is a Virgin MA novel, not the Decalog short story',
 'DEC-5-3TH': 'namesake: the wiki page Time of Your Life (novel) is a Virgin MA novel, not the Decalog short story',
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

def load_evidence(path=R + 'unrated_batch6_sixth_evidence_v1.csv'):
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
            if (b['id'], field) in AUDIT: rating, flag, why = None, 'skipped: wikis differ' if 'differ' in AUDIT[(b['id'], field)] else 'skipped: multi-setting page', AUDIT[(b['id'], field)]
            if field == 'date' and rating == 'none' and ' not ' in str(why):   # a conflict is not claimed for one beat of a multi-beat story when a sibling beat of the same story carries the year the page gives
                py = {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', str(why).split(' not ')[0])}
                if any(o is not b and norm(o['title']) == norm(b['title']) and py & {int(y) for y in re.findall(r'(?<!\d)(\d{4})(?!\d)', o.get('yearLabel') or '')} for o in SIBS): rating, flag, why = None, 'skipped: multi-setting page', str(why).replace('; stored year not supported', '') + '; another beat of this story is set in that year, so no conflict is claimed for this beat'
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            t = str(r[8])
            if t.startswith('hand reading: The Dude'): r[6] = 'The Dude (owner ruling, 22 Dec 2026)'
            elif t.startswith('hand reading: Chas (sourced)'): r[6] = 'Chas (sourced, 22 Dec 2026; locator in the finding)'
            elif t.startswith('hand reading: Private text'): r[6] = 'Private story text (novel, novelisation or audio transcript sample; not committed; counts only; locator in the finding)'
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
            led.append([title, bid, field, stored, why, 'unrated batch 6 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 6, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 6, Sixth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 6 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch6_sixth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
