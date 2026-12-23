"""Sonic Sweep batch 2: the Ninth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, cleared by Chas on PR 142).
Scope: the beats of the Ninth Doctor's file whose v2.dateRating or v2.placeRating is "unknown" (126 beats on main after PR 142).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch2_ninth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch2_ninth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch2_ninth_v1.py"""
import os, csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_09']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('GL-WAR-09','date'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the Day of the Doctor footnote beat date; The Dude notes it feels like a duplicate of the main Day of the Doctor beat, so a possible duplicate is recorded for a separate catalogue decision (nothing retired or merged here)'),
 ('GL-WAR-09','place'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the Day of the Doctor footnote beat place; The Dude notes it feels like a duplicate of the main Day of the Doctor beat (possible duplicate recorded, nothing retired or merged here)'),
 ('OWNER-0001','date'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the date after his correction to December 1985, where the Doctor is; the stored value was corrected in this PR on his instruction'),
 ('GAME-WD-LEG','date'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the Doctor Who: Legacy game date, as stored'),
 ('GAME-WD-LEG','place'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the Doctor Who: Legacy game place, as stored'),
 ('GAME-9-IEBG','date'): ('medium', 'The Dude (22 Dec 2026, answer form): owner rating medium for the board game date as stored; do not split for now (stable ID kept, no relabel)'),
 ('TLV-9TH-02','place'): ('low', 'The Dude (22 Dec 2026, answer form): owner rating low for the All Flesh is Grass place'),
 ('170b','place'): ('medium', 'The Dude (22 Dec 2026): owner ruling that the Blue Peter Garden story is set in central London; consistent with our Greater London BBC garden wording'),
 ('170b','date'): ('medium', 'The Dude (22 Dec 2026): owner ruling that April 2005 is right for the Blue Peter Garden story, as stored'),
 ('OWNER-0001','place'): ('medium', 'Chas (sourced): round 501 source pass, BBC story text https://downloads.bbc.co.uk/tv/isite-downloads/doctorwho/masks_and_makes/stories/What-I-Did-In-My-Christmas-Holidays-By-Sally-Sparrow.pdf and the authorised reprint https://fromtheheartofeurope.eu/what-i-did-on-my-christmas-holidays-by-sally-sparrow/ place the story at the aunt cottage in Devon three days before Christmas; medium for now, and high would need the owner (Chas notes the guide could allow it for direct text)'),
 ('166','place'): ('medium', 'TARDIS.wiki page The Night of the Doctor (TV story), read 22 Dec 2026, lists Karn as the main setting and has the Sisterhood of Karn there (our wording says sanctuary, which the page does not use); The Dude (22 Dec 2026) says there is no prose version, so the beat is read as the TV story; its medium tag has since been corrected from Prose to TV (The Dude, 22 Dec 2026), and the Eighth Doctor half BT-004558 is on the owner list'),
 ('SS-3-TWM','place'): ('none', 'page setting is Gates of Elysium in the First Year of the Last Great Time War; our wording is Ancient Judea', 'wiki names a different place'),
 ('BF-WDR-01','place'): ('none', 'page setting is the forest planet Lull; our wording is Gallifrey and Karn', 'wiki names a different place'),
 ('BF-WDR-02','place'): ('low', 'page names the planet Umay San Barras; our wording is only a planet on a battlefield of the Time War, so consistent but less specific'),
 ('BF-WDR-03','place'): ('none', 'page setting is Oakview on the planet Falk; our wording is deep space', 'wiki names a different place'),
 ('SS-WD-DEC','place'): ('low', 'page setting is Gallifrey, Althos system; our wording is only a planet on the Time War frontline, so consistent but less specific'),
 ('NOV-WD-TTW','place'): ('none', 'page setting is Backwater, Time War; our wording is Gallifrey (Capitol and Drylands)', 'wiki names a different place'),
 ('row1150','place'): ('medium', 'page setting is Neverwhen; our wording is the planet named The Neverwhen'),
 ('row987','place'): ('low', 'page setting is Edinburgh; our wording is South Queensferry, Scotland, which is in the Edinburgh area, so region only'),
 ('row991','place'): ('low', 'the page summary names Foulds House; the page has no setting field naming it, so a summary reading, low'),
 ('NOV-9-03','place'): ('none', 'page setting is the Powell Estate, 2006; our wording is Cardiff and Quevvils Arcade', 'wiki names a different place'),
 ('SS-9-TRB','place'): ('low', 'page settings are the Powell Estate and a bar on Zog; our wording is a suburban street in England, so region only'),
 ('NOV-9-04','place'): ('medium', 'page setting is the Novrosk Peninsula, Russia, an abandoned Soviet naval base, matching our Soviet sub base'),
 ('NOV-9-05a','place'): ('low', 'page gives only Earth in 29,185 BC for the prehistoric scene, no named place; consistent with our Neanderthal encampment'),
 ('NOV-9-05a','date'): ('none', 'page states 24 May 29,185 BC for the prehistoric scene; our label is about 28,000 BCE', 'wiki disagrees'),
 ('row1024','place'): ('low', 'the page summary has the Doctor on the moors of England (Emily Bronte territory) in a strange civil war; no named place, so a summary reading, low'),
 ('NOV-9-05b','date'): ('none', 'page states 2005 for the present-day scene; our label is 2006', 'wiki disagrees'),
 # triage step 2 (22 Dec 2026): TARDIS.wiki setting fields read page by page; one wiki source family, so medium is the most any of these give
 ('NOV-WD-TSB','place'): ('none', 'page setting is Gates of Elysium in the First Year of the Last Great Time War, the same page as SS-3-TWM; our wording is Ancient Judea (possible duplicate of that beat, raised for Chas and The Dude)', 'wiki names a different place'),
 ('row989','date'): ('medium', 'TARDIS.wiki Station to Station main setting is 2003; our label 2003'),
 ('row1002','date'): ('medium', 'TARDIS.wiki Northern Lights setting is the Arctic in 1896; our label 1896'),
 ('row1003','date'): ('medium', 'TARDIS.wiki The Beautiful Game setting is Manchester in 1888; our label 1888'),
 ('row1003','place'): ('medium', 'TARDIS.wiki The Beautiful Game setting is Manchester; our wording Manchester, England'),
 ('row1004','date'): ('medium', 'TARDIS.wiki Below There setting is April 3125; our label April 3125'),
 ('row1004','place'): ('medium', 'TARDIS.wiki Below There setting is The Oubliette, Sector 17; our wording The Oubliette, Sector 17'),
 ('row1005','place'): ('low', 'TARDIS.wiki The Butler Did It setting is a spaceship repair port on a dusty planet, the same description as ours, but it names no place'),
 ('row977','date'): ('none', 'TARDIS.wiki Sphere of Freedom setting page gives a planet of immersive games and no year or period; nothing supports our 1959'),
 ('row1026','date'): ('medium', 'TARDIS.wiki Retail Therapy setting is the Powell Estate and Glubby Glub HQ in 2006; our label 2006'),
 ('CM01-0328','place'): ('medium', 'TARDIS.wiki Weapons of Past Destruction main setting lists the Excroth system, Fluren World and Traxis, all in our list'),
 ('CM25-0002','place'): ('medium', 'TARDIS.wiki Hacked main setting is the Eye of Orion; our wording Eye of Orion'),
 ('CM01-0332','date'): ('medium', 'TARDIS.wiki Sin-Eaters setting is the Hesguard Institute in the 53rd century; our label 53rd century'),
 ('CM01-0335','date'): ('none', 'TARDIS.wiki The Forgotten gives the Giza (Egypt) scene as the 26th century BC; our stored label is a 2009 placeholder year', 'wiki disagrees'),
 ('CM01-0335/r78Nint','date'): ('none', 'TARDIS.wiki The Forgotten gives the Giza (Egypt) scene as the 26th century BC; our stored label is a 2009 placeholder year', 'wiki disagrees'),
 ('BF-WDB-01','place'): ('medium', 'TARDIS.wiki Forged in Fire boxset settings are Karn, Gallifrey and Atherea in the Time War; our wording names Karn'),
 ('BF-WDB-02','place'): ('low', 'TARDIS.wiki Warbringer boxset settings are an unnamed ravaged planet and an unnamed war-worshipping planet; our wording is only a frontline world, so consistent but less specific'),
 ('BF-WDB-05','place'): ('low', 'TARDIS.wiki Comrades-in-Arms boxset settings are Haven, Sunspire and Memnos in the Time War; our wording is only a frontline planet, so consistent but less specific'),
 ('BF-WDB-06','place'): ('none', 'TARDIS.wiki Enemy Mine boxset page names the Arctic zone of Centuria; our wording is deep space and a three-race front', 'wiki names a different place'),
 ('BF-WD-01','place'): ('medium', 'TARDIS.wiki Only the Monstrous settings include the planet Keska; our wording names Keska'),
 ('BF-WD-03a','date'): ('medium', 'TARDIS.wiki Agents of Chaos part 1 (The Shadow Vortex) is East Berlin in 1961; our label Aug 1961'),
 ('BF-WD-03a','place'): ('medium', 'TARDIS.wiki Agents of Chaos part 1 (The Shadow Vortex) is East Berlin; our wording divided Berlin'),
 ('BF-WD-03b','place'): ('none', 'TARDIS.wiki Agents of Chaos part 3 (Eye of Harmony) is a damaged Battle-TARDIS in the Time Vortex; our wording is Gallifrey', 'wiki names a different place'),
 ('BF-WD-02','place'): ('medium', 'TARDIS.wiki Infernal Devices settings include the Neverwhen; our wording names the Neverwhen battlefield'),
 # Chas, round 487 follow-ups (22 Dec 2026): his sourced findings, locators named in each reading
 ('169c','date'): ('medium', 'Chas (sourced): the Rose transcript (artzstranscripts.blogspot.com, Season 1 Episode 1) shows the Ninth Doctor photograph dated 22 Nov 1963; our label Nov 22, 1963'),
 ('169c','place'): ('low', 'Chas (sourced): the Rose transcript image is Dallas; the exact plaza is not spoken, so region only'),
 ('169b','date'): ('medium', 'Chas (sourced): the Rose transcript image gives 1883; the day (our Aug 26) is not established, so medium for the year'),
 ('169b','place'): ('low', 'Chas (sourced): the Rose transcript image is the Sumatra coast, not necessarily the volcano, so region only'),
 ('169a','date'): ('low', 'Chas (sourced): the Rose transcript image shows April 1912 but the day before sailing, not our April 10; exact date listed for a separate correction', 'exact date differs'),
 ('169a','place'): ('none', 'Chas (sourced): the Rose transcript names Southampton; our wording is Liverpool Docks', 'wiki names a different place'),
 ('TLV-9TH-02','date'): ('low', 'Chas (sourced): doctorwho.tv announcement and the Penguin page for All Flesh is Grass place it in the Dark Times, the era only; no number, so our 10B BCE is not supported'),
 ('168d','place'): ('medium', 'Chas (sourced): the Chakoteya transcript (DoctorWho/34-1) has the War Doctor enter his own TARDIS, dematerialise and regenerate; our wording War TARDIS in the vortex, vortex inferred'),
 ('179b2','place'): ('medium', 'Chas (sourced): the tardis.guide transcript of The Parting of the Ways ending confirms the regeneration inside the TARDIS; the vortex travel is inferred'),
 ('BF-WDB-04','place'): ('low', 'Chas (sourced): the Big Finish release page for He Who Fights With Monsters puts the final part in a Barber-Surgeon fortress in a lost dimension; Gallifrey is only threatened', 'Gallifrey in our wording is not supported'),
 ('GAME-9-IEBG','place'): ('low', 'Chas (sourced): the tardis.guide entry for the board game says the players travel through time and space to repair the TARDIS with Daleks in pursuit; broad multi-era travel only, no Auton zones'),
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

def load_evidence(path=R + 'unrated_batch2_ninth_evidence_v1.csv'):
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
    relative = bool(lab) and ((not LY and not LC and not re.search(r'(?<![\d,.])\d{3,}', lab)) or 'relative' in lab.lower())
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*(billion|million)', b.get('yearLabel') or '', re.I):   # Chas, round 487: 'about 5 Billion' is a written label year
        LY.add((-1 if bce else 1) * int(float(m.group(1)) * {'billion': 10 ** 9, 'million': 10 ** 6}[m.group(2).lower()]))
    for r in rows:
        Y = {int(y) for y in r['years stated'].split(';') if y}; RG = spans(r['year ranges stated']); CE = spans(r['century ranges stated'])
        if LY and Y & LY: lvl, why = 'medium', '%s states %s, as in our stored label' % (r['page'], '/'.join(str(y) for y in sorted(Y & LY)))
        elif LC and any(a <= y <= c for y in Y for a, c in LC): lvl, why = 'low', '%s states %s, inside the century written in our label' % (r['page'], '/'.join(str(y) for y in sorted(Y)))
        elif S in Y and not relative: lvl, why = 'low', '%s states %d, which matches only our plotting year, not a year written in the stored label' % (r['page'], S)
        elif (LY or LC) and (any(a <= y <= c for y in LY for a, c in RG + CE) or any(a <= lc[1] and lc[0] <= c for lc in LC for a, c in RG + CE)): lvl, why = 'low', '%s gives a range or decade that overlaps the years written in our label' % r['page']   # Chas, round 491: compare source ranges with the label's own interval, never the plotting year
        elif r.get('years approximate') == '1' and LY and not relative and any(y >= 10000 and any(abs(l - y) / y < 0.01 for l in LY if l > 0) for y in Y): lvl, why = 'low', '%s gives c. %s (approximate in the source); a year written in our label is within 1%%' % (r['page'], '/'.join(str(y) for y in sorted(Y)))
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

def run(write=True):
    ev = load_evidence(); out = []
    for fn, b, med in cohort():
        rows = [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med or ''), []) if r['source'] != 'none']
        for field, key, fnc in (('date', 'dateRating', decide_date), ('place', 'placeRating', decide_place)):
            if b['v2'].get(key) != 'unknown': continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-') and (b['id'], field) not in HAND: out.append([b['id'], b['title'], med or '', field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; the build has no correction route for it', 'skipped: synthetic beat']); continue
            if (b['id'], field) in HAND and not rows:
                h = HAND[(b['id'], field)]; out.append([b['id'], b['title'], med or '', field, stored[:90], h[0], 'outside source (named in the finding)', 'see finding', 'hand reading: ' + h[1], h[2] if len(h) > 2 else '']); continue
            if not rows: out.append([b['id'], b['title'], med or '', field, stored, '', '', '', 'no page retrieved on 22 Dec 2026 (not in the dump, or the TARDIS.wiki page did not load)', 'skipped: no page retrieved']); continue
            rating, src, why, flag = fnc(b, rows)
            if rating is None and (b['id'], field) in HAND:
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            t = str(r[8])
            if t.startswith('hand reading: The Dude'): r[6] = 'The Dude (owner ruling, 22 Dec 2026)'
            elif t.startswith('hand reading: Chas (sourced)'): r[6] = 'Chas (sourced, 22 Dec 2026; locator in the finding)'
            elif t.startswith('hand reading: TARDIS.wiki'): r[6] = 'TARDIS.wiki (setting page read 22 Dec 2026)'   # Chas, round 487: a hand reading of a wiki page keeps its wiki family; outside is only for a real outside source
            else: r[6] = 'wiki page already on file (Tardis Wiki dump or TARDIS.wiki; one source family)'
            if r[7] == 'see finding': r[7] = ('TARDIS.wiki page for ' + r[1]) if t.startswith('hand reading: TARDIS.wiki') else 'locator named in the finding'
    for r in out:
        if not r[5] and r[0] in CANT_FIND and r[3] == 'date': r[8] = 'The Dude (22 Dec 2026) could not find this story anywhere: suspected not real; left unknown, no rating, pending a decision on whether it stays'
    return out

def apply(out):
    corr = []; led = []
    corr.append(['166', 'v2.media', json.dumps('TV'), 'The Night of the Doctor has no prose version, so the Prose medium tag was wrong; it is the TV story (The Dude, 22 Dec 2026)'])
    why = 'What I Did on My Holidays: the Doctor\'s scenes are set in 1985, so the date moves from December 2006 to December 1985 (The Dude, 22 Dec 2026, answer form: "Change to 1985 as that\'s where the doctor is"; the Sally Sparrow frame is 20 years later and is not the Doctor\'s setting)'
    corr.append(['OWNER-0001', 'v2.dateBeforeCorrection', json.dumps('2006.97 December 2006 CE (owner ruling: story set in 2006)'), why])
    corr.append(['OWNER-0001', 'year', '1985.97', why])
    corr.append(['OWNER-0001', 'yearLabel', json.dumps('December 1985 CE (owner ruling: the Doctor\'s scenes are set in 1985)'), why])
    corr.append(['OWNER-0001', 'dateConfidence', json.dumps('ruling'), why])
    corr.append(['OWNER-0001', 'v2.dateStatus', json.dumps('owner ruling'), why])
    corr.append(['OWNER-0001', 'v2.dateSource', json.dumps('The Dude ruling 22 Dec 2026 (the Doctor\'s scenes are in 1985)'), why])
    mig = os.path.join(ROOT, 'docs', 'migration')   # medium Prose -> TV moves BT-004559 into the TV story: a recorded move in the beat registry (The Dude, 22 Dec 2026)
    br = list(csv.reader(open(os.path.join(mig, 'beat_ids_v1.csv'), encoding='utf-8-sig')))
    for r in br:
        if r[0] == 'BT-004559' and r[2] == 'DW-03438': r[2] = 'DW-03442'
    with open(os.path.join(mig, 'beat_ids_v1.csv'), 'w', newline='', encoding='utf-8-sig') as fh: csv.writer(fh, lineterminator='\n').writerows(br)
    ic = os.path.join(mig, 'identity_changes_v1.csv')
    if 'BT-004559' not in open(ic, encoding='utf-8-sig').read():
        with open(ic, 'a', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerow(['22 Dec 2026', 'move', 'DW-03438', 'DW-03442', 'BT-004559 The Night of the Doctor (War Doctor beat) had medium Prose; there is no prose version, so it is the TV story and joins DW-03442 (The Dude, 22 Dec 2026). BT-004558, the Eighth Doctor half, still has the Prose tag and is not in this batch', 'The Dude'])
    for bid, title, med, field, stored, rating, src, page, why, flag in out:
        if not rating:
            led.append([title, bid, field, stored, why, 'unrated batch 2 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 2, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 2, Ninth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan cleared on PR 142): %s' % why
        if bid.startswith('GL-'): reason = '[Desk Clive, 22 Dec 2026] ' + reason   # a bridging beat has no normal correction route; the editor-override (Desk) route reaches it
        corr += [[bid, k, json.dumps(rating), reason]] + ([] if bid.startswith('GL-') else [[bid, k + 'Review', json.dumps(note), reason]])   # the editor-override route has no review-note field; the reason column carries the finding
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 2 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch2_ninth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag']); w.writerows(out)
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
