"""Sonic Sweep batch 3: the Third Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Third Doctor file whose v2.dateRating or v2.placeRating is "unknown" (167 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch3_third_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch3_third_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch3_third_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_03']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('COM-3-CD06','place'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the place; no further reading given'),
 ('COM-3-TVA08','place'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the place; no further reading given'),
 ('62.5a','date'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the date'),
 ('62.5b','date'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the date'),
 ('66b','date'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the date (he pointed to the novelisation, which we have). Private text: the Target novelisation of The Time Monster (counts only, nothing quoted) states 1972 twice and 1944 once and names Jo Grant 157 times and the Brigadier 126 times, so it fits the UNIT era only loosely; the stored label is Ancient Atlantis, not a year'),
 ('SS-3-FREE','place'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low: England, and there should be only one place beat for this story (see the duplicate question for BT-001494 and BT-001495)'),
 ('ST-BBC-8TH-01','place'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low: England; the stored San Francisco location belongs to the Eighth Doctor TV movie, so this beat looks like a duplicate of BT-001494 and is listed for a catalogue decision', 'exact label not supported'),
 ('COM-3-TITAN','date'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the date after his correction to 1973; the stored value was corrected in this PR on his instruction'),
 ('PDA-01b','place'): ('none', 'Private text: the Past Doctor Adventure The Devil Goblins from Neptune (counts only, nothing quoted): Cuba appears 0 times and Havana 0, the Cuban Missile Crisis is not named (one stray "missile" line), Neptune 22; our label (Cuba, October 1962) is not supported by the text', 'source disagrees'),
 ('57','place'): ('low', 'Private text: the Target novelisation of Terror of the Autons (counts only, nothing quoted): UNIT is named 48 times and 43 of those lines are within 25 lines of a Doctor line, a radio telescope 13 times, and no Home Counties name appears (one county name, England six times); so a UNIT base in England is supported but the Home Counties wording is not stated', 'exact label not supported'),
 ('62','place'): ('low', 'Private text: the Target novelisation of Day of the Daleks (counts only, nothing quoted): Sir Reginald Styles appears 55 times and a house 21 times, 20 of them within 25 lines of a Doctor line, and UNIT 42 times; so a country house of Styles\'s with the Doctor is supported, but the name Auderly House and the Home Counties wording are not stated', 'exact label not supported'),
 ('VMA-17a','place'): ('medium', 'Private text: the Missing Adventures novel The Eye of the Giant (counts only, nothing quoted): island appears 86 times (70 within 25 lines of a Doctor or Jo line), Pacific 12 times (9 near), sea or ocean 43 (33 near) and no year is written; so a remote Pacific island is supported by the story text and scenes with the Doctor'),
 ('NOV-3-ND','place'): ('low', 'Private text: the Telos novella Nightdreamers (counts only, nothing quoted): planet 15 times (11 within 25 lines of a Doctor line), dream words 42 (33 near), a ship 10, Earth 3 and no colony word; so a dreaming planet is supported but the colony wording is not stated', 'exact label not supported'),
 ('VMA-22','place'): ('low', 'Chas (sourced): 22 Dec follow-up, the reproduced Virgin back-cover synopsis https://www.mentalis.co.uk/jon-pertwee/virgin-missing-adventures names Nooma and https://doctorwhoworlduk.com/nooma describes an artificial planet; our wording is an unnamed terraforming-experiment world, which fits an artificial planet but the name Nooma is not in our label', 'exact label not supported'),
 ('COM-3-TVC07','date'): ('low', 'Chas (sourced): 22 Dec follow-up, TV Comic 970-976 per https://eyespider.org.uk/drwho/jp/list.html and a 1970s lead in https://tardis.guide/story/doctor-who-and-the-rocks-from-venus/ (secondary); the 1970s overlaps our 1970 label; publication year is not used as the setting'),
 ('COM-3-TVC07','place'): ('none', 'Chas (sourced): 22 Dec follow-up, https://tardis.guide/story/doctor-who-and-the-rocks-from-venus/ and https://thedoctorwhocompanion.com/2019/04/22/13-extended-universe-doctor-who-stories-we-want-to-see-animated/ put the story in the Scottish Highlands at Logan castle; our wording is England, a meteorite crater (note: our issue range #984-988 also differs from 970-976, identity question for Chas)', 'source disagrees'),
 ('ANN-74-04','place'): ('low', 'Annual OCR: Doctor Who Annual 1974 OCR text, story pages 58-65 (lines bounded by the contents page and the neighbouring stories); 7 lines name a bird or wing and 5 of them are within 25 lines of a Doctor or Jo line, and 4 of 4 world or cliff lines are too, so a bird-predator world is supported; the scene check is by line counts only'),
 ('ANN-74-06','place'): ('low', 'Annual OCR: Doctor Who Annual 1974 OCR text, story pages 73-77 (bounded as above); 30 lines name space, a ship, a star or a planet and 13 are within 25 lines of a Doctor or Jo line, so a deep-space setting is supported; the single station or port line is near a Doctor line but is too thin for the spaceport wording, so low', 'exact label not supported'),
 ('54','date'): ('low', 'The Dude (22 Dec 2026): stick with our UNIT dating, rate it low; the Tardis Wiki gives the alternative Lethbridge-Stewart convention (1973 or 1979), which we do not follow'),
 ('55a','date'): ('low', 'The Dude (22 Dec 2026): stick with our UNIT dating, rate it low; the Tardis Wiki gives the alternative Lethbridge-Stewart convention (1973 or 1979), which we do not follow'),
 ('55b','date'): ('low', 'The Dude (22 Dec 2026): stick with our UNIT dating, rate it low; the Tardis Wiki gives the alternative Lethbridge-Stewart convention (1973 or 1979), which we do not follow'),
 ('56','date'): ('low', 'The Dude (22 Dec 2026): stick with our UNIT dating, rate it low; the Tardis Wiki gives the alternative Lethbridge-Stewart convention (1974 or 1980), which we do not follow'),
 ('63','date'): ('none', 'the Tardis Wiki page setting field gives Peladon, 3935; our stored label is 3885 CE (50 years earlier)', 'wiki disagrees'),
 ('PDA-37','place'): ('low', 'Chas (sourced): round 498, detailed synopsis https://doctorwhoworlduk.com/careshbook has the Doctor and Jo arrive at Stakisha near Fell Island on Caresh; https://doctorwhoworlduk.com/lord-roche describes the binary orbit; blurb https://www.mentalis.co.uk/jon-pertwee/bbc-past-doctor-adventures and review https://pagefillers.com/dwrg/caresh.htm agree; secondary scene reading, so low until the novel text confirms'),
 ('ANN-74-03','place'): ('low', 'Annual OCR: Doctor Who Annual 1974 OCR text, story pages 43-57 (page-marker bounded); the story text names the sea, the seabed and a submarine, so an undersea setting is supported; scene check (Chas, round 499): 10 of the 13 sea lines fall within 25 lines of a Doctor line, so the Doctor is in the undersea scenes; the North Sea and a diving bell are not established'),
 ('PDA-34','place'): ('medium', 'Chas (sourced): round 493, publisher page https://www.penguin.co.uk/books/433677/doctor-who-scales-of-injustice-by-gary-russell/9781785293269 names the Glasshouse explicitly; Home Counties is not confirmed there'),
 ('VMA-14','place'): ('low', 'Chas (sourced): round 493, publisher page https://www.penguin.co.uk/books/476307/doctor-who-the-ghosts-of-n-space-by-letts-barry/9781529975239 gives an island castle in Italy; Italy supports our Sicily wording, the N-Space rift part is not confirmed'),
 ('AUD-3-GONS','place'): ('low', 'Chas (sourced): round 493, official https://www.doctorwho.tv/news-and-features/two-third-doctor-adventures-coming-to-vinyl gives Sicily and another dimension; this supports a broad N-Space dimension only, deep space is not supported'),
 ('NOV-3-SOD','place'): ('low', 'Chas (sourced): round 493, official https://www.doctorwho.tv/news-and-features/third-doctor-ebook-released and Penguin https://www.penguin.co.uk/books/192768/doctor-who-the-spear-of-destiny-by-sedgwick-marcus/9781405912112 give Viking tribes and Odin spear; supports the Viking-era component only, the North Sea is not established'),
 ('COM-3-TVA01','place'): ('none', 'page setting is the Northern Territory (Australia), 1970s; our wording is a twin-star orbital station in deep space', 'wiki names a different place'),
 ('ANN-75-07','place'): ('none', 'Doctor Who Companion article (secondary, read 22 Dec 2026) says the story is set on Varium III; our wording is an arid desert on Earth; the article gives no year', 'source disagrees'),
 ('ANN-75-03','place'): ('none', 'TARDIS.wiki page The Time Thief (DWAN short story) (read 22 Dec 2026) sets the story on Lunargov III, home of the rogue Time Lord Madrigor; our wording is a temporal theft anomaly in the Time Vortex; no year is given', 'source disagrees'),
 ('55b','place'): ('medium', 'Chas (sourced): round 491, transcript https://www.transcripts.foreverdreaming.org/viewtopic.php?p=270 (part 6) supports a capsule/space scene for Recovery 7; orbit precision is not explicit, so medium for the capsule place only'),
 ('66a','place'): ('medium', 'Chas (sourced): round 491, transcript https://transcripts.foreverdreaming.org/viewtopic.php?t=324 names the Newton Institute at Wootton outside Cambridge explicitly; consistent with our Cambridge wording'),
 ('67b','place'): ('medium', 'Chas (sourced): round 491, transcript https://tardis.guide/story/the-three-doctors/transcript/ supports Omega antimatter universe; exact Jan 1973 not established, so the date stays unknown'),
 ('67a','place'): ('medium', 'Chas (sourced): round 491, same transcript supports UNIT HQ; London is not explicit there, so medium for UNIT HQ only'),
 ('MD-3-S20','place'): ('medium', 'Chas (sourced): round 493 source pass, transcript https://chakoteya.net/DoctorWho/20-7.htm has the Third Doctor rescue Sarah in the Death Zone, meet the Raston robot and reach the Dark Tower; script comparison https://doctorwho.org.nz/archive/tsv43/sts-fivedoctors.html agrees; medium on the reading that this is the Third Doctor scene beat'),
 ('MD-3-S20/r460Thir','place'): ('medium', 'Chas (sourced): round 493 source pass, transcript https://chakoteya.net/DoctorWho/20-7.htm has the Third Doctor rescue Sarah in the Death Zone, meet the Raston robot and reach the Dark Tower; script comparison https://doctorwho.org.nz/archive/tsv43/sts-fivedoctors.html agrees; medium on the reading that this is the Third Doctor scene beat'),
 ('COM-3-TITAN','place'): ('none', 'Chas (sourced): round 491, publisher page https://titan-comics.com/comics/868-doctor-who-the-third-doctor-softcover/ confirms a Bedfordshire crash and UNIT, not London or deep space; date stays unknown pending issue text', 'source disagrees'),
 ('AUD-3-POD','place'): ('none', 'Chas (sourced): round 491, https://merchandise.thedoctorwhosite.co.uk/the-paradise-of-death/ confirms Space World on Hampstead Heath and Parakon Corporation; the stored 1990s media realm is not supported', 'source disagrees'),
 ('62.5a','place'): ('low', 'Chas (sourced): round 491, stage synopsis https://tardis.guide/story/the-ultimate-adventure-play/ confirms Earth/London but not Barnet; 1989 is the performance, not the setting, so the date stays unknown', 'exact label not supported'),
 ('62.5b','place'): ('none', 'Chas (sourced): round 491, same synopsis names Altair Three, Bar Galactica and a Dalek ship, not Terrallia', 'source disagrees'),
 ('MD-3-COM-FORG','date'): ('none', 'the page lists several settings for the whole comic (England 1972 and the 1990s, France 1914 and 2000, Giza in the 26th century BC); our stored 2008 CE is the publication year, not a setting', 'wiki disagrees'),
 ('MD-3-COM-FORG/r113Thir','date'): ('none', 'the page lists several settings for the whole comic (England 1972 and the 1990s, France 1914 and 2000, Giza in the 26th century BC); our stored 2008 CE is the publication year, not a setting', 'wiki disagrees'),
 ('COM-3-TVC03','place'): ('low', 'page setting is Cragwell in the West Country; our wording is a rural village in England, so consistent but less specific'),
 ('55a','place'): ('low', 'page setting is England only; our wording is UNIT HQ in Greater London, so region only'),
 ('DEC-1-3TH-A','place'): ('low', 'page setting is UNIT HQ, London; our wording is UNIT HQ in the Home Counties, so consistent on UNIT HQ but the region differs'),
 ('56','place'): ('low', 'page setting is Eastchester on Earth and a parallel Earth; our wording is a fascist Britain on the parallel Earth, so consistent but less specific'),
 ('ANN-71-03','place'): ('none', 'page setting is Scotland; our wording is England (Grestonspey Moor)', 'wiki names a different place'),
 ('ANN-71-04','place'): ('low', 'page setting is Black Peak; our wording is a countryside web in England, so consistent but less specific'),
 ('ANN-71-05','place'): ('low', 'page setting is England only; our wording is Whitehall in Greater London, so region only'),
 ('VMA-17b','place'): ('low', 'page setting is Salutua, 1934; our wording is a Pacific island with a 1934 film crew, so consistent but less specific'),
 ('PDA-01a','place'): ('none', 'page settings are Gorkiy, the Soviet Union, Nevada and Manhattan; our wording is Greater London and the English coast', 'wiki names a different place'),
 ('PDA-58','place'): ('low', 'page setting is England, 1970s; our wording is UNIT HQ and a monastery in the Home Counties, so region only'),
 ('COM-3-DWM','place'): ('low', 'page setting is the University of Cambridge, 1971; our wording is a mind-swap lab and UNIT in England, so region only'),
 ('59','place'): ('low', 'page setting is England and Axos; our wording is the Nuton Complex in the Home Counties, so region only'),
 ('NOV-3-HOT','place'): ('low', 'page settings are England in the 1970s and Praxilion in the far future; our wording is a North Sea rig and Sontaran orbit, so region only'),
 ('69','place'): ('low', 'page setting names Draconia among others; our wording is the Draconian frontier in deep space, so consistent but less specific'),
 ('ANN-75-02','place'): ('none', 'page setting is an unnamed planet; our wording is a haunted abbey in England', 'wiki names a different place'),
 ('ANN-75-05','place'): ('none', 'page setting is the TARDIS; our wording is the UNIT medical wing in Greater London', 'wiki names a different place'),
 ('VMA-08','place'): ('low', 'page setting is London and Kebiria, 1970s; our wording is the fictional state of Kebir in North Africa, so the name differs slightly: consistent but not exact'),
 ('PDA-16','place'): ('low', 'page settings are Culverton, East Anglia and Xanthos; our wording is a quiet English village, so region only'),
 ('COM-3-CD01','place'): ('none', 'page setting is Antarctica and Australia, 1970s; our wording is the Arctic ice cap', 'wiki names a different place'),
 ('COM-3-TVA18','place'): ('none', 'page setting is Tadcaster, England; our wording is a fog in Greater London', 'wiki names a different place'),
 ('MD-3-COM-MLDW','place'): ('low', 'page setting is the Doctor TARDIS; our wording is a multi-incarnation anthology in the Time Vortex, so consistent but less specific'),
 ('ANN-75-06','place'): ('low', 'page setting is England; our wording is an ancient mythic coastline on Earth, so region only'),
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

def load_evidence(path=R + 'unrated_batch3_third_evidence_v1.csv'):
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

COMPANION_WINDOW = {'Liz Shaw': (1970, 1970, 'Liz Shaw travelled with the Third Doctor on TV in 1970'), 'Jo Grant': (1971, 1973, 'Jo Grant travelled with the Third Doctor on TV from 1971 to 1973'), 'Sarah Jane Smith': (1973, 1974, 'Sarah Jane Smith travelled with the Third Doctor on TV from late 1973 to 1974')}
def companion_rule(b):
    """The Dude, 22 Dec 2026: for THIS Doctor only (the Third), a UNIT-era date whose label year falls inside the TV window of a companion listed on the beat is rated low. The companion list is our stored data, not an independent source, so low is the most it can give. The Dude: do not use this method for any other Doctor."""
    lab = b.get('yearLabel') or ''
    m = re.match(r'\D*?(\d{4})(?![\d,]|s\b)', lab)
    if not m or re.search(r'(?<![\d,.])\d{3,}(?:,\d{3})+|billion|million|BC', lab, re.I): return None
    y = int(m.group(1)); cs = [c for c in COMPANION_WINDOW if c in (b.get('companions') or [])]
    if not cs: return None
    lo = min(COMPANION_WINDOW[c][0] for c in cs); hi = max(COMPANION_WINDOW[c][1] for c in cs)
    if lo <= y <= hi: return 'The Dude (22 Dec 2026): companion rule, Third Doctor beats only: %s; the label year %d is inside that window; the companion list is our stored data, not a separate source, so the year is not confirmed' % ('; '.join(COMPANION_WINDOW[c][2] for c in cs), y)
    return None

def run(write=True):
    ev = load_evidence(); out = []
    for fn, b, med in cohort():
        rows = [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med or ''), []) if r['source'] != 'none']
        for field, key, fnc in (('date', 'dateRating', decide_date), ('place', 'placeRating', decide_place)):
            if b['v2'].get(key) != 'unknown': continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-'): out.append([b['id'], b['title'], med or '', field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; the build has no correction route for it', 'skipped: synthetic beat']); continue
            if (b['id'], field) in HAND and not rows:
                h = HAND[(b['id'], field)]; out.append([b['id'], b['title'], med or '', field, stored[:90], h[0], 'outside source (named in the finding)', 'see finding', 'hand reading: ' + h[1], h[2] if len(h) > 2 else '']); continue
            if not rows and field == 'date' and (b['id'], field) not in HAND and companion_rule(b): out.append([b['id'], b['title'], med or '', field, stored[:90], 'low', 'outside source (named in the finding)', 'see finding', 'hand reading: ' + companion_rule(b), '']); continue
            if not rows: out.append([b['id'], b['title'], med or '', field, stored, '', '', '', 'no page retrieved on 22 Dec 2026 (not in the dump, or the TARDIS.wiki page did not load)', 'skipped: no page retrieved']); continue
            rating, src, why, flag = fnc(b, rows)
            if rating is None and field == 'date' and (b['id'], field) not in HAND and companion_rule(b): rating, why, flag = 'low', 'hand reading: ' + companion_rule(b), ''
            if rating is None and (b['id'], field) in HAND:
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            t = str(r[8])
            if t.startswith('hand reading: The Dude'): r[6] = 'The Dude (owner ruling, 22 Dec 2026)'
            elif t.startswith('hand reading: Chas (sourced)'): r[6] = 'Chas (sourced, 22 Dec 2026; locator in the finding)'
            elif t.startswith('hand reading: Private text'): r[6] = 'Private story text (novel or novelisation; not committed; counts only; locator in the finding)'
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
            led.append([title, bid, field, stored, why, 'unrated batch 3 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 3, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 3, Third Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 3 (rating %s)' % rating)])
    for bid, yr, lab, was, nice in [('COM-3-TITAN', '1973.5', '1973 CE (Titan Comics \u2014 Paul Cornell & Christopher Jones; owner ruling: 1973)', '1974.04 1974 CE (Titan Comics \u2014 Paul Cornell & Christopher Jones)', 'The Heralds of Destruction'), ('AUD-3-GG', '1974.55', '1974 CE (Goodwood; owner ruling: 1974)', '1973.55 1973 CE (Goodwood)', 'Glorious Goodwood')]:
        why = 'Unrated review batch 3, owner ruling on the answer form (The Dude, 22 Dec 2026): %s is 1974 or 1973 asked; he answered %s, put in this PR by his answer' % (nice, yr[:4])
        corr += [[bid, 'v2.dateBeforeCorrection', json.dumps(was), why], [bid, 'year', yr, why], [bid, 'yearLabel', json.dumps(lab), why], [bid, 'dateConfidence', json.dumps('ruling'), why], [bid, 'v2.dateStatus', json.dumps('owner ruling'), why], [bid, 'v2.dateSource', json.dumps('The Dude ruling 22 Dec 2026 (answer form, batch 3)'), why]]
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch3_third_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
