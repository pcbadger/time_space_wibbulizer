"""Sonic Sweep batch 4: the Thirteenth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Thirteenth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (167 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch4_thirteenth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch4_thirteenth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch4_thirteenth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_13']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('NOV-13-NSA04','place'): ('low', "Chas (sourced) 23 Dec 2026 09:38 (advisory): the Penguin publisher page for The Secret in Vault 13 (penguin.co.uk/books/309464) distinguishes London and a remote frozen world, and the official doctorwho.tv announcement of David Solomons' Thirteenth Doctor novel names a Galactic Seed Vault; the vault on a remote frozen world fits our 'Galactic Archive Vault 13' only loosely (our label says Archive, the official page says Seed), so the place is rated low, not medium; no numeric date is established. Not yet cross-checked on Tardis Fandom or TARDIS.wiki (no page retrieved)", 'exact label not supported'),
 ('295a3','place'): ('medium', 'Private text: the shooting script of Spyfall - Part 1 (private source, not committed; counts only, nothing quoted): 2 of 93 scene headings name australian/outback from our wording, and 1 heading carries all the words of the place; the place is supported at scene-heading level only'),
 ('295a4','place'): ('low', 'Private text: the shooting script of Spyfall - Part 1 (private source, not committed; counts only, nothing quoted): 8 of 93 scene headings name barton from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('300a1','place'): ('medium', 'Private text: the shooting script of Ascension of the Cybermen (private source, not committed; counts only, nothing quoted): 9 of 78 scene headings name human/outpost from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only'),
 ('301c','place'): ('low', 'Private text: the shooting script of Revolution of the Daleks (private source, not committed; counts only, nothing quoted): 1 of 74 scene headings name bridge/clifton/suspension from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('301d','place'): ('medium', 'Private text: the shooting script of Revolution of the Daleks (private source, not committed; counts only, nothing quoted): 9 of 74 scene headings name dalek/ship from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('301e','place'): ('low', 'Private text: the shooting script of Revolution of the Daleks (private source, not committed; counts only, nothing quoted): 1 of 74 scene headings name sheffield from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302a1','place'): ('medium', 'Private text: the shooting script of The Halloween Apocalypse (private source, not committed; counts only, nothing quoted): 14 of 69 scene headings name karvanista/ship from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302a3','place'): ('medium', 'Private text: the shooting script of The Halloween Apocalypse (private source, not committed; counts only, nothing quoted): 16 of 69 scene headings name tardis from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302c2','place'): ('low', 'Private text: the shooting script of Once, Upon Time (private source, not committed; counts only, nothing quoted): 5 of 43 scene headings name liverpool from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302e2a','place'): ('medium', 'Private text: the shooting script of Survivors of the Flux (private source, not committed; counts only, nothing quoted): 5 of 46 scene headings name liverpool/tunnels/williamson from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302e2b','place'): ('medium', 'Private text: the shooting script of Survivors of the Flux (private source, not committed; counts only, nothing quoted): 5 of 46 scene headings name liverpool/tunnels/williamson from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302f2','place'): ('medium', 'Private text: the shooting script of The Vanquishers (private source, not committed; counts only, nothing quoted): 3 of 94 scene headings name liverpool from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302f3','place'): ('medium', 'Private text: the shooting script of The Vanquishers (private source, not committed; counts only, nothing quoted): 30 of 94 scene headings name command/ship/sontaran from our wording, and 20 headings carry all the words of the place; the place is supported at scene-heading level only'),
 ('304a','place'): ('medium', 'Private text: the shooting script of Legend of the Sea Devils (private source, not committed; counts only, nothing quoted): 22 of 43 scene headings name china/sea from our wording, and 0 headings carry all the words of the place; the place is supported at scene-heading level only', 'exact label not supported'),
 ('302b1','place'): ('medium', 'Private text: the shooting script of War of the Sontarans (private source, not committed; counts only, nothing quoted): 3 of 61 scene headings name crimea (one also carries 1855) from our wording, and 0 headings name sevastopol; the place is supported at scene-heading level only', 'exact label not supported'),
 ('305b','place'): ('medium', 'Private text: the shooting script of The Power of the Doctor (private source, not committed; counts only, nothing quoted): 11 of 152 scene headings name bolivia(n) from our wording, and 0 headings carry seismology; the place is supported at scene-heading level only', 'exact label not supported'),
 ('305c','place'): ('low', 'Private text: the shooting script of The Power of the Doctor (private source, not committed; counts only, nothing quoted): 31 of 152 scene headings name unit as a word from our wording, and 0 headings name london; UNIT headquarters is supported but the London part is not', 'exact label not supported'),
 ('305d','place'): ('low', 'Private text: the shooting script of The Power of the Doctor (private source, not committed; counts only, nothing quoted): qurunx is named 14 times in the text but in 0 of 152 scene headings; 4 headings name cyber; the planet is supported in dialogue only', 'exact label not supported'),
 ('305e','place'): ('low', 'Private text: the shooting script of The Power of the Doctor (private source, not committed; counts only, nothing quoted): durdle is named 2 times in the text and in 0 of 152 scene headings, and dorset 0 times; the place is supported in the text only', 'exact label not supported'),
 ('292a','place'): ('low', 'Private text: the shooting script of It Takes You Away (private source, not committed; counts only, nothing quoted): norway is named 10 times and fjord 5 times in the text, and in 0 of the 11 scene headings that survive in this copy; the place is supported in dialogue only', 'exact label not supported'),
 ('297a','date'): ('low', "Private text and wiki: the shooting script of Nikola Tesla's Night of Terror (private source, not committed; counts only, nothing quoted) carries the year 1903 once and 1900 once in its text, both outside any scene heading; the Tardis Wiki infobox gives New York, 1903 but its page says the episode never states 1903 as the setting; a year merely mentioned is not a setting, so low", 'year not stated as the setting'),
 ('297b','date'): ('low', "Private text and wiki: the shooting script of Nikola Tesla's Night of Terror (private source, not committed; counts only, nothing quoted) carries the year 1903 once and 1900 once in its text, both outside any scene heading; the Tardis Wiki infobox gives New York, 1903 but its page says the episode never states 1903 as the setting; a year merely mentioned is not a setting, so low", 'year not stated as the setting'),
 ('FUG-01','date'): ('low', 'Wiki and private text: the Tardis Wiki page for Fugitive of the Judoon (TV story) notes the episode was meant to take place in January 2020, and no year is stated on the page; the shooting script (private source, not committed; counts only, nothing quoted) carries 2020 0 times; an intended date from a production note, not a stated one, so low', 'setting year not stated on screen'),
 ('FUG-01/r14Fugi','date'): ('low', 'Wiki and private text: the Tardis Wiki page for Fugitive of the Judoon (TV story) notes the episode was meant to take place in January 2020, and no year is stated on the page; the shooting script (private source, not committed; counts only, nothing quoted) carries 2020 0 times; an intended date from a production note, not a stated one, so low', 'setting year not stated on screen'),
 ('298a1','date'): ('low', 'Wiki and private text: the Tardis Wiki page for Fugitive of the Judoon (TV story) notes the episode was meant to take place in January 2020, and no year is stated on the page; the shooting script (private source, not committed; counts only, nothing quoted) carries 2020 0 times; an intended date from a production note, not a stated one, so low', 'setting year not stated on screen'),
 ('298a2','date'): ('low', 'Wiki and private text: the Tardis Wiki page for Fugitive of the Judoon (TV story) notes the episode was meant to take place in January 2020, and no year is stated on the page; the shooting script (private source, not committed; counts only, nothing quoted) carries 2020 0 times; an intended date from a production note, not a stated one, so low', 'setting year not stated on screen'),
 ('P49-0005','place'): ('medium', 'TARDIS.wiki / Tardis Wiki page for The Runaway TARDIS (novel; our entry is typed Other, the page is the 2020 novel of the same title): set on Earth and on the planet Plorp (the Glorp live there), matching our Plorp; one source family, so medium is the most it can give'),
 ('NOV-13-AIL1','place'): ('none', 'TARDIS.wiki / Tardis Wiki page for The Shadow Passes (short story): the main setting is Calapia, an alien world, and Sheffield is not mentioned; the story is story 11 of 16 on the tardis.guide contents list of Adventures in Lockdown (a third source); it disagrees with our England street in 2020', 'wiki disagrees'),
 ('NOV-13-NSA03','place'): ('none', 'TARDIS.wiki / Tardis Wiki page for Combat Magicks (novel): set in Gaul in 451 AD, near Catalaunum between Orleans and Chalons; our place says 16th-century Korea (1592), which the page does not support; our own date label already reads 451 CE', 'wiki disagrees'),
 ('NOV-13-NSA02','place'): ('none', 'TARDIS.wiki / Tardis Wiki page for Molten Heart (novel): set on the planet Adamantine (a crystalline world of lava seas), with no Torrok or magma foundry on the page; it disagrees with our planet name', 'wiki disagrees'),
 ('NOV-13-NSA06','place'): ('none', 'TARDIS.wiki / Tardis Wiki page for The Maze of Doom (novel): main setting London, 2018, with a predator in the tunnels beneath London; no shifting labyrinth world or corporate trap on the page; it disagrees with our wording', 'wiki disagrees'),
 ('NOV-13-LD01','place'): ('low', 'TARDIS.wiki / Tardis Wiki page for Things She Thought While Falling (short story): the Doctor deduces she is near South Yorkshire, then sees a train; Sheffield is not named, so our Sheffield is consistent but more specific than the page'),
 ('CM07-0246','place'): ('low', 'TARDIS.wiki / Tardis Wiki page for The Greatest Movie Never Made (comic story): the Doctor traces missiles that hit the Twelve Moons of Dhost to Follyrood, at the edge of the galaxy; Dhost is named as the planet attacked but the scenes are at Follyrood, so our Dhost (the owner planet list) is consistent but less specific'),
 ('GAME-13-TLA','place'): ('medium', 'Tardis Wiki local dump, The Lonely Assassins (video game): setting London, 21st century, an abandoned house with Osgood; matches our Greater London and Osgood; one source family, so medium is the most it can give'),
 ('GAME-13-TLA','date'): ('low', 'Tardis Wiki local dump, The Lonely Assassins (video game): the setting is given only as the 21st century, which contains our 2021 but does not state it'),
 ('GAME-13-EOR','date'): ('low', 'Tardis Wiki local dump, The Edge of Reality (video game): the setting is given as London, 21st and 19th centuries (with other places); the 21st century contains our 2021 but the year is not stated'),
 ('305a','place'): ('medium', 'Private text: the shooting script of The Power of the Doctor (private source, not committed; counts only, nothing quoted): 15 of 152 scene headings name train and bullet from our wording, and 0 headings name deep space; the place is supported at scene-heading level only', 'exact label not supported'),
 ('CB-FUG-02','place'): ('medium', 'TARDIS.wiki page for Adversary of the Daleks (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): Adversary of the Daleks (comic, Circuit Breaker #02): set in Thessaloniki, Ancient Greece, and at UNIT HQ London in 2026; matches our Thessaloniki place. The wiki gives no year for the Greek scenes, so the date stays unknown'),
 ('CB-FUG-03','date'): ('medium', 'TARDIS.wiki page for The Honourable Society (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): The Honourable Society (comic, Circuit Breaker #03): Santo Sepolcro, Calabria, 1894; matches our 1894'),
 ('CB-FUG-03','place'): ('medium', 'TARDIS.wiki page for The Honourable Society (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): The Honourable Society (comic, Circuit Breaker #03): Santo Sepolcro, Calabria, 1894; matches our Calabria, Italy'),
 ('CB-FUG-05','place'): ('medium', 'TARDIS.wiki page for Dawn of the Daleks (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): Dawn of the Daleks (comic, Circuit Breaker #05): set on Skaro; matches our Skaro. No year on the page, so the date stays unknown'),
 ('CB-FUG-08','place'): ('low', 'TARDIS.wiki page for The Doctor and the Three Witches (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): The Doctor and the Three Witches (short story, Circuit Breaker #08): the page centres on a Carrionite crystal ball; consistent with our Land of the Carrionites but less specific. No year on the page, so the date stays unknown'),
 ('CB-FUG-11','date'): ('low', 'TARDIS.wiki page for The Kaleidoscope (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): The Kaleidoscope (novel, Circuit Breaker #11): the page spans Jamaica, London and Oxford 1990 to 2026 plus Blue Mountain Station in 2899; our Sept 2026 lies inside the stated span but is not singled out'),
 ('CB-FUG-11','place'): ('medium', 'TARDIS.wiki page for The Kaleidoscope (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): The Kaleidoscope (novel, Circuit Breaker #11): Jamaica, London and Oxford named on the page; matches our Jamaica and UNIT HQ'),
 ('CB-FUG-12','place'): ('low', 'TARDIS.wiki page for Full Circuit (Circuit Breaker, Fugitive Doctor series; looked 23 Dec 2026, third pass): Full Circuit (audio, Circuit Breaker #11 on the page index): set at UNIT Tower; consistent with our UNIT Tower HQ but the page names no city, and no year is given, so the date stays unknown'),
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

def load_evidence(path=R + 'unrated_batch4_thirteenth_evidence_v1.csv'):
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
            led.append([title, bid, field, stored, why, 'unrated batch 4 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 4, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 4, Thirteenth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 4 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch4_thirteenth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
