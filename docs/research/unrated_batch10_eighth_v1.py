"""Sonic Sweep batch 10: the Eighth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Eighth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (249 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch10_eighth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch10_eighth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch10_eighth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_08']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('BF-MR016','place'): ('medium', 'Storm Warning (audio story) setting names the R101 over France, 4-5 October 1930; our label names the R101 airship, October 1930'),
 ('BF-MR029','place'): ('medium', 'The Chimes of Midnight (audio story) setting names Edward Grove, London, 24 December 1906; our label names an Edwardian mansion in England, 1906'),
 ('BF-DE1-1','place'): ('medium', 'The Great War (audio story) setting names France in the First World War; our label names the Western Front trenches, 1916'),
 ('BF-DE2-2','place'): ('low', 'The White Room (audio story) setting names London, 10-11 November 1918; our label says England 1918, and its Viyran quarantine is not on the page'),
 ('BF-MR177a','place'): ('low', 'The Light at the End (audio story) setting names Totton, Hampshire, 23 November 1963; our label names a 1963 temporal fracture in the vortex, which the page does'),
 ('row330','place'): ('low', 'The Red Lady (audio story) setting names the National Museum in 1963; our label says only London'),
 ('162a-8','place'): ('low', 'Private text: the private subtitles of the 1996 TV movie (not committed; counts only, nothing quoted): Skaro is spoken twice and the Master 22 times, so the opening on Skaro is supported at dialogue level only; the wiki setting names San Francisco, 30 December 1999 to 1 January 2000', 'exact label not supported'),
 ('EDA-07','place'): ('medium', 'Private text: the private novel text of Option Lock (not committed; counts only, nothing quoted): the Pentagon (16 mentions) and a manor house (12 mentions) both carry the story; the wiki says London 1998'),
 ('EDA-10','place'): ('low', 'Private text: the private novel text of Alien Bodies (not committed; counts only, nothing quoted): the Relic and its auction are named 90 and 51 times, but they are an event, not a named place; the wiki gives the East Indies ReVit Zone, 2069', 'exact label not supported'),
 ('EDA-11','place'): ('low', 'Private text: the private novel text of Seeing I (not committed; counts only, nothing quoted): prison named 36 times and corporate 18 times; the wiki names the Oliver Bainbridge Functional Stabilisation Centre (23rd century); our wording says orbital and the text never uses it'),
 ('EDA-16','place'): ('low', 'Private text: the private novel text of Beltempest (not committed; counts only, nothing quoted): Beltempest is named 16 times and storm 14 times; the wiki names Bellannia IV, which the text never names', 'exact label not supported'),
 ('EDA-N24','place'): ('medium', 'Private text: the private novel text of Autumn Mist (not committed; counts only, nothing quoted): Eifel 16, Schnee 4, Ardennes 3, West Wall 20, German 59 mentions; the wiki gives Belgium and the Sidhe realm, December 1944'),
 ('EDA-19','place'): ('medium', 'Private text: the private novel text of The Taking of Planet 5 (not committed; counts only, nothing quoted): Celestis is named 51 times; the wiki lists Planet 5 (12 million BC), Antarctica 1999'),
 ('EDA-N29','place'): ('medium', 'Private text: the private novel text of Frontier Worlds (not committed; counts only, nothing quoted): Frontier Worlds is named 138 times, the research and corporation 46 and 48; the wiki names the world Drebnar (28 mentions)'),
 ('EDA-67','place'): ('low', 'Private text: the private novel text of Parallel 59 (not committed; counts only, nothing quoted): parallel is named 41 times but Britain only once; the wiki names Skale (28 mentions)', 'exact label not supported'),
 ('EDA-28','place'): ('medium', 'Private text: the private novel text of The Shadows of Avalon (not committed; counts only, nothing quoted): Avalon is named 90 times; the wiki lists Wiltshire, England and Gallifrey but not Avalon'),
 ('EDA-30','place'): ('medium', 'Private text: the private novel text of The Turing Test (not committed; counts only, nothing quoted): Bletchley is named 26 times and Turing 168; the wiki lists Oxford, Paris and Dresden, 1945'),
 ('EDA-40','place'): ('low', 'Private text: the private novel text of The Slow Empire (not committed; counts only, nothing quoted): empire is named 89 times and light 51; the wiki names Shakrath (52), Thakrash and Goronos'),
 ('EDA-43','place'): ('low', 'Private text: the private novel text of Grimm Reality (not committed; counts only, nothing quoted): fairy is named 15 times and dark 47; the wiki names Albert, 2890'),
 ('EDA-48','place'): ('medium', 'Private text: the private novel text of History 101 (not committed; counts only, nothing quoted): Spanish 23, Civil 12, Paris 22 mentions; the wiki gives Spain 1936-1937 and France 1937'),
 ('EDA-49','place'): ('low', 'Private text: the private novel text of Camera Obscura (not committed; counts only, nothing quoted): Sabbath is named 349 times, Victorian 13 times; the wiki names Wales and Dartmoor, 1893'),
 ('EDA-58b','place'): ('low', 'Private text: the private novel text of Emotional Chemistry (not committed; counts only, nothing quoted): temporal 20, research 9, facility 4 mentions; the wiki names Moscow, Sverdlovsk and Paraiso', 'exact label not supported'),
 ('EDA-53','place'): ('low', 'Private text: the private novel text of Sometime Never (not committed; counts only, nothing quoted): Council 43 and Eight 38 mentions; the wiki gives Earth at the end of the universe'),
 ('EDA-73a','place'): ('low', 'Private text: the private novel text of The Gallifrey Chronicles (not committed; counts only, nothing quoted): Gallifrey 106, Matrix 22, Capitol 10 mentions; the wiki names Vore, Guinea-Bissau and others'),
 ('VNA-61Ba','place'): ('low', 'Private text: the private novel text of The Dying Days (not committed; counts only, nothing quoted): Whitehall is named 9 times; the wiki gives England, 6 May 1997'),
 ('VNA-61Bb','place'): ('medium', 'Private text: the private novel text of The Dying Days (not committed; counts only, nothing quoted): Mars is named 201 times and Warrior 30; the wiki gives England only'),
 ('EDA-57','place'): ('low', 'Private text: the private novel text of To the Slaughter (not committed; counts only, nothing quoted): foot-and-mouth words 24 and 13 mentions; the wiki gives only Sol System, 24th century, which does not match', 'exact label not supported'),
 ('EDA-17','place'): ('none', 'Private text: the private novel text of The Face-Eater (not committed; counts only, nothing quoted): our wording (an English village, 1998) hardly appears: English 5, village 1; the wiki names Proxima 2, 2132, which the text names 49 times', 'wiki disagrees'),
 ('PDA-51-8TH','place'): ('none', 'Private text: the private novel text of Fear Itself (not committed; counts only, nothing quoted): our wording (1938 Chicago) is not in the text: Chicago 0; the wiki names Mars, late 22nd century, and the text names Mars 49 times', 'wiki disagrees'),
# Third pass (Clive, 23 Dec 2026, while The Dude was away): hand readings from the private novel and audio-transcript texts (counts only) and from the evidence rows. A flagged none needs a stated place the wiki gives and our wording absent from it; thin counts stay low.
 ('EDA-04','date'): ('low', "Private text: the private novel text of Genocide (not committed; counts only, nothing quoted): million is written 23 times and no year of our label's size is spelled out; the wiki dates the story to 2,569,878 BC (Tanzania) and 3,630,000 BC, so our approximate ~2 Million BCE is the same scale but not the same figure"),
 ('EDA-04','place'): ('low', 'Private text: the private novel text of Genocide (not committed; counts only, nothing quoted): human is named 86 times and the wiki lists Tanzania, the African plains and Paratractis (19 mentions): Earth is consistent, but Tractators (our wording) is not written in the text'),
 ('EDA-08','place'): ('low', "Private text: the private novel text of Longest Day (not committed; counts only, nothing quoted): Hirath is named 76 times and Thannos 13, which is the wiki's setting; our wording names the Moon, which the text names 30 times but is not the main setting"),
 ('EDA-09','place'): ('low', 'Private text: the private novel text of Legacy of the Daleks (not committed; counts only, nothing quoted): invasion is named 7 times and Tersurus 7; the wiki lists London, 2199, Tersurus and Gallifrey, so our Earth in the 22nd century is consistent but less specific'),
 ('EDA-21','place'): ('none', 'Private text: the private novel text of Demontage (not committed; counts only, nothing quoted): Vega is named 107 times and our wording (a 1960s continental film festival: film 0, festival 0, 1960 0) is not in the text; the wiki names Vega Station, 26th century', 'wiki disagrees'),
 ('EDA-22','place'): ('low', "Private text: the private novel text of Revolution Man (not committed; counts only, nothing quoted): cold is named 29 times, China 11 and Ramsgate 5; the wiki lists Earl's Court 1967, East Worldham 1968, Sichuan 1969 and Ramsgate 1969, so our Earth, 1968, Cold War is consistent but less specific"),
 ('EDA-29','place'): ('low', 'Private text: the private novel text of The Space Age (not committed; counts only, nothing quoted): race is named 7 times and 1965 is written 18 times; the wiki gives England, 1965, and a city on a planetoid, 3012, so our space-race setting is consistent but not the named place'),
 ('EDA-18','place'): ('low', 'Private text: the private novel text of The Banquo Legacy (not committed; counts only, nothing quoted): Banquo is named 50 times, manor 62 and Scotland 12 (England 5); the wiki lists Banquo Manor and Oxford, so our United Kingdom setting is consistent but castle is not written'),
 ('EDA-35','place'): ('medium', 'Private text: the private novel text of The Burning (not committed; counts only, nothing quoted): Middletown is named 30 times, town 16 and mining 9; the wiki names Middletown, January 1890, so our English Victorian mining town matches (England itself is not written)'),
 ('EDA-37','place'): ('low', 'Private text: the private novel text of Casualties of War (not committed; counts only, nothing quoted): Hawkswick is named 41 times and front 63, western once; the wiki names Hawkswick, North Yorkshire, 19 August 1918, so our WWI setting is consistent but the Western Front is not the main setting'),
 ('EDA-38','place'): ('low', 'Private text: the private novel text of The Turing Test (not committed; counts only, nothing quoted): Dresden is named 35 times, Paris 27 and Oxford 8; the wiki gives Oxford, Paris and Dresden, 1945, so our England is consistent for Oxford only and our 1950s is not in the text'),
 ('EDA-31','place'): ('none', "Private text: the private novel text of Endgame (not committed; counts only, nothing quoted): Toymaker 0 and Celestial 0, board 6; the wiki gives London, Washington DC and Moscow, 1951, and the text names Washington 49 and Moscow 43 times, not the Celestial Toymaker's board", 'wiki disagrees'),
 ('EDA-32','place'): ('low', 'Private text: the private novel text of Father Time (not committed; counts only, nothing quoted): Miranda is named 651 times, Greyfrith 24, India 11 and the Atlantis shuttle 20; the wiki lists those 1980s places, so our Earth setting is consistent but less specific'),
 ('EDA-46','place'): ('low', 'Private text: the private novel text of Hope (not committed; counts only, nothing quoted): Endpoint is named 67 times and Hope 118; the wiki names the City of Hope on Endpoint, so our post-apocalyptic ark world is consistent but less specific'),
 ('EDA-47','place'): ('none', 'Private text: the private novel text of Anachrophobia (not committed; counts only, nothing quoted): Empire is named 29 times and Plutocratic 21, fortress 0; the wiki names a colony world of the Plutocratic Empire, not the Vortex fortress in our wording', 'wiki disagrees'),
 ('EDA-68','place'): ('low', "Private text: the private novel text of The Domino Effect (not committed; counts only, nothing quoted): London is named 90 times and Edinburgh 55, 2003 is written 210 times; the wiki names Edinburgh, Scotland, Easter 2003, so our London is consistent for part of the story but is not the page's setting"),
 ('EDA-54','place'): ('low', 'Private text: the private novel text of Halflife (not committed; counts only, nothing quoted): Espero is named 62 times, radioactive once; the wiki names Espero, so our frontier colony planet is consistent but less specific'),
 ('EDA-73b','place'): ('medium', 'Private text: the private novel text of The Gallifrey Chronicles (not committed; counts only, nothing quoted): 2005 is written 8 times, Vore 166 and Guinea-Bissau 7; the wiki gives London, Manhattan and Guinea-Bissau, June 2005, so our Earth, 2005 matches'),
 ('BF-MR143','place'): ('none', 'Private text: the private audio transcript of Army of Death (not committed; counts only, nothing quoted): Stronghaven is named 44 times and Lares not at all; the wiki gives Garrak and Stronghaven', 'wiki disagrees'),
 ('BF-MR033','place'): ('low', 'Private text: the private audio transcript of Neverland (not committed; counts only, nothing quoted): Gallifrey is named 42 times and the Matrix 24; the wiki gives a Time Station, the Matrix and the Antiverse, so our Gallifrey is consistent but the Capitol is not written'),
 ('BF-MR050','place'): ('low', 'Private text: the private audio transcript of Zagreus (not committed; counts only, nothing quoted): universe is named 67 times and Divergent 8; the transcripts are partial and the wiki page was only a summary, so our Divergent Universe is consistent but not confirmed in detail'),
 ('row696','place'): ('low', 'Private text: the private audio transcript of Caerdroia (not committed; counts only, nothing quoted): Interzone is named 10 times and Divergent 3; the transcripts are partial and the wiki page was only a summary, so our Divergent Universe Interzone network is consistent'),
 ('row714','place'): ('low', 'Private text: the private audio transcript of Time Works (not committed; counts only, nothing quoted): dwarf, elliptical, uncharted and orbiting are each written once and galaxy twice, which fits our uncharted planet orbiting a dwarf star in an elliptical galaxy; Industry itself is not written (spoken names may be mistranscribed)'),
 ('row718','place'): ('medium', 'Private text: the private audio transcript of Something Inside (not committed; counts only, nothing quoted): cube is named 51 times and psychic 29; the wiki page was only a summary, so our Cube setting is supported by the text'),
 ('row329','place'): ('low', 'Private text: the private audio transcript of The Eleven (not committed; counts only, nothing quoted): Destrana is named once and the Capitol once; the wiki lists the Capitol, so our Destrana is consistent but thin'),
 ('row332','place'): ('low', 'Private text: the private audio transcript of The Satanic Mill (not committed; counts only, nothing quoted): factory is written 4 times and Victorian once; the wiki gives Phaiton, 1639, so our floating Victorian factory is consistent but Phaiton is not written (spoken names may be mistranscribed)'),
 ('BF-DE1-3','place'): ('none', 'Private text: the private audio transcript of Tangled Web (not committed; counts only, nothing quoted): Ireland is named 4 times and Skaro 3, Srangor not at all; the wiki gives Ireland, 1893 and Skaro, so our Planet Srangor is not supported', 'wiki disagrees'),
 ('BF-DE2-3','place'): ('low', "Private text: the private audio transcript of Time's Horizon (not committed; counts only, nothing quoted): Eminence is named 24 times, edge 8 and Orpheus 5; the wiki names Orpheus, so our edge of the universe and Eminence rift is consistent but less specific"),
 ('row1597','place'): ('low', 'Private text: the private audio transcript of A Heart on Both Sides (not committed; counts only, nothing quoted): Gallifrey is named 7 times; the wiki names Reave, so our planet close to Gallifrey is consistent but Reave is not written'),
 ('P31-0850','place'): ('none', 'Jonah (short story) names Southall, England, 21st century; our wording names the planet Uzmal, which the page does not give', 'wiki disagrees'),
 ('ST-BF-23-8TH','place'): ('low', 'The Long Midwinter (short story) names Yesod; our ice-locked winter settlement on a planet is consistent but less specific'),
 ('NOV-8-SPORE','place'): ('low', 'Spore (short story) names Fort Casey; our Earth frontier town is consistent but less specific'),
 ('P31-0997','place'): ('none', 'Not in My Back Yard (short story) names Cheldon Bonniface, 2017; our wording names the planet Arklus, which the page does not give', 'wiki disagrees'),
 ('P31-1169','place'): ('none', 'Transmission Ends (short story) names Floronia; our wording names Raag and Valdamar IV, which the page does not give', 'wiki disagrees'),
 ('row290','place'): ('low', 'The Zygon Who Fell to Earth (audio story) names Kendal, England, 1984; our Bygones Guest House near Lake Grasmere is consistent (the Lake District) but less specific on the page'),
 ('row302','place'): ('low', 'Situation Vacant (audio story) names London, 2010; our Greenwich Cathcart Hotel is in London, so it is consistent but more specific than the page'),
 ('row309','place'): ('medium', 'Lucie Miller (audio story) names Thailand, England, North America and the Atlantic, 2180s-90s; our Earth in the 22nd century matches'),
 ('BF-DE3-4','place'): ('low', 'Rule of the Eminence (audio story) names Brunei and Byzantium; our Eminence-occupied future Earth is consistent but less specific'),
 ('BF-DE3-1','place'): ('none', "The Death of Hope (audio story) names Heron's World; our wording names Planet Hope, which the page does not give", 'wiki disagrees'),
 ('BF-DE4-3','place'): ('none', 'Master of the Daleks (audio story) names Moscow, alternate 1961; our wording names Planet Ramosa, which the page does not give', 'wiki disagrees'),
 ('NOV-7-FG','place'): ('none', 'Fallen Gods (novel) names Akrotiri in Thera, c. 1000 BC; our wording names a forgotten pantheon planet around 3026 CE, which the page does not give', 'wiki disagrees'),
# Pass 3 (The Dude, 23 Dec 2026: 'there is more than one wiki'): TARDIS.wiki setting pages read as a second look, plus Chas's sourced place readings (PR 154, 07:18 and 08:26). Both wikis are still one source family, so medium is the ceiling.
 ('EDA-14','date'): ('medium', 'The Scarlet Empress (novel) on TARDIS.wiki gives 9968 for the visit to Hyspero, as in our stored label (the Tardis Wiki dump page had no year field)'),
 ('EDA-05','date'): ('none', 'War of the Daleks (novel) on TARDIS.wiki gives circa 4000, not our ~4550; stored year not supported', 'wiki disagrees'),
 ('EDA-32','date'): ('none', 'Father Time (novel) on TARDIS.wiki gives the 1980s (1986 and 1989), not 1995; stored year not supported', 'wiki disagrees'),
 ('BF-DE1-1','date'): ('low', 'The Great War (audio story) on TARDIS.wiki gives the First World War without one year; our label 1916 sits inside that war'),
 ('row312','date'): ('low', 'The Great War (audio story) on TARDIS.wiki gives the First World War without one year; our label is the war itself (1914-1918)'),
 ('EDA-12','place'): ('medium', 'Chas (sourced) PR 154, 23 Dec 07:23-08:26: Placebo Effect is set on Micawber\'s World, an artificial planetoid; our wording names a deep-space microworld and nanotech colony, which fits'),
 ('EDA-13','place'): ('medium', 'Chas (sourced) PR 154, 23 Dec 08:26: Vanderdeken\'s Children is set in deep space on a derelict alien ship; our wording names a deep-space ghost ship, which fits'),
 ('PDA-62-8TH','place'): ('medium', 'Chas (sourced) PR 154, 23 Dec 08:26: The Eye of the Tyger is set on a colony spaceship orbiting a black hole; our wording names a deep-space galactic colony, which fits'),
 ('EDA-70','date'): ('none', 'The Glass Prison on TARDIS.wiki is a Bernice Summerfield novel set in October 2600, not 1888, and the page does not list the Eighth Doctor; stored year not supported (identity of this beat flagged for The Dude)', 'wiki disagrees'),
 ('EDA-70','place'): ('none', 'The Glass Prison on TARDIS.wiki names the Glass Prison on the planet Deirbhile, not a 19th-century European asylum', 'wiki disagrees'),
 ('ST-BF-06-8TH','date'): ('none', 'The Price of Everything on TARDIS.wiki is a Bernice Summerfield story (Life During Wartime) set in 2602, not ~2620, and the Eighth Doctor is not on the page (flagged for The Dude)', 'wiki disagrees'),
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

def load_evidence(path=R + 'unrated_batch10_eighth_evidence_v1.csv'):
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
    loc = b.get('location') or ''
    stored = toks(re.sub(r'\(.*?\)', '', loc)); best = None
    for par in re.findall(r'\(([^)]*)\)', loc):   # method change in batch 10: a place named inside brackets in our wording counts too, unless the note is about sourcing (wiki, owner, DiscCon)
        if not re.search(r'wiki|owner|disccon|placeholder|theory', par, re.I): stored |= toks(par)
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
            elif t.startswith('hand reading: Private text'): r[6] = 'Private story text (novel or subtitles; not committed; counts only; locator in the finding)'
            elif t.startswith('hand reading: Annual OCR'): r[6] = 'Doctor Who Annual OCR text (private source, not committed; pages in the finding)'
            elif t.startswith('hand reading: Doctor Who Companion'): r[6] = 'Doctor Who Companion article (secondary; read 22 Dec 2026)'
            elif t.startswith('hand reading: TARDIS.wiki'): r[6] = 'TARDIS.wiki (setting page read 22-23 Dec 2026)'   # Chas, round 487: a hand reading of a wiki page keeps its wiki family; outside is only for a real outside source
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
            led.append([title, bid, field, stored, why, 'unrated batch 10 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 10, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 10, Eighth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 10 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch10_eighth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
