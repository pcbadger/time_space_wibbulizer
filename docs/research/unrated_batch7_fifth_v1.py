"""Sonic Sweep batch 7: the Fifth Doctor (The Dude, 22 Dec 2026; plan docs/plan_sonic_sweep_v1.md, amended on PR 144).
Scope: the beats of the Fifth Doctor file whose v2.dateRating or v2.placeRating is "unknown" (167 beats on main after PR 144).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_batch7_fifth_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules as in the pilot, tightened per Chas (round 481): the stored LABEL is compared (a label year, not the plotting midpoint); within-1% counts only when the source gives the date as approximate; a meaningful named place, not a generic word; none only after a page was read; an unreadable source stays unknown.
Writes unrated_batch7_fifth_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their review notes) and ledger rows. Only fields now "unknown" are touched.
Run from a clean worktree on main: python3 -I docs/research/unrated_batch7_fifth_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_05']
LOOKED = '22 Dec 2026'
GEN = set('time war the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('125a','date'): ('low', 'TARDIS.wiki pages Arc of Infinity and Omega (read 22 Dec 2026): the page gives no year of its own, but the Omega page dates Nyssa and Tegan\'s Amsterdam holiday to January 1983 and places Omega between Arc of Infinity and Snakedance; our label is January 1983 (Amsterdam); one source family, low because the year is stated for the holiday on another story\'s page'),
 ('125c','date'): ('low', 'TARDIS.wiki pages Arc of Infinity and Omega (read 22 Dec 2026): the page gives no year of its own, but the Omega page dates Nyssa and Tegan\'s Amsterdam holiday to January 1983 and places Omega between Arc of Infinity and Snakedance; our label is January 1983 (Amsterdam); one source family, low because the year is stated for the holiday on another story\'s page'),
 ('119','place'): ('low', "Private text: the Target novelisation of Four to Doomsday (private source, not committed; counts only, nothing quoted): Urbankan 21 mentions, spaceship 8, solar system 2, Jupiter 0; the ship is named but the region is not; TARDIS.wiki page (read 23 Dec 2026): the story is aboard Monarch's spaceship in deep space on its approach to Earth, no outer-solar-system region", 'exact label not supported'),
 ('121','place'): ('low', 'Private text: the Target novelisation of The Visitation (private source, not committed; counts only, nothing quoted): Oxfordshire 0 mentions, England 0, London 6, village 39, manor 12, 1666 once; the county is not named; TARDIS.wiki page (read 23 Dec 2026): 1666, a small village outside London in August to September, the county is not named', 'exact label not supported'),
 ('123b','place'): ('medium', 'Private text: the Target novelisation of Earthshock (private source, not committed; counts only, nothing quoted): sixty-five million 3 mentions, dinosaur 7, impact 6, freighter 57, cave 42; TARDIS.wiki page (read 23 Dec 2026): the freighter is thrown back about 65 million years to when the dinosaurs died out; the place (Earth at the time of the impact) is supported'),
 ('124b','place'): ('medium', 'Private text: the Target novelisation of Time-Flight (private source, not committed; counts only, nothing quoted): Jurassic 1 mention, prehistoric 3, million years 3, Heathrow 27, Concorde 65; no mention of the swamp or of 140 million; TARDIS.wiki page (read 23 Dec 2026): Heathrow in January 1982 and the Jurassic about 140 million years BC; the prehistoric Earth setting is supported, the swamp detail is not checked'),
 ('127a','place'): ('low', "Private text: the Target novelisation of Mawdryn Undead (private source, not committed; counts only, nothing quoted): orbit 6 mentions, liner 1, transmat 42, Mawdryn 85, spaceship 1; TARDIS.wiki page (read 23 Dec 2026): Mawdryn's ship is a starliner in perpetual orbit in time and space; the page does not say it orbits Earth; the liner is supported, Earth orbit is not stated", 'exact label not supported'),
 ('128a','place'): ('low', 'Private text: the Target novelisation of Terminus (private source, not committed; counts only, nothing quoted): Event One 1 mention, Big Bang 1, vortex 1, Terminus 97; TARDIS.wiki page (read 23 Dec 2026): the story is set at the Terminus station; the Big Bang is backstory (the craft was thrown billions of years back), the story does not open there; supported as backstory only', 'exact label not supported'),
 ('128b2','place'): ('low', 'Private text: the Target novelisation of Terminus (private source, not committed; counts only, nothing quoted): console 47 mentions, TARDIS 70, vortex 1; TARDIS.wiki page (read 23 Dec 2026): the story is set at the Terminus station; the TARDIS console scenes are not located in the Vortex by the page; the console is supported, the Vortex is not named'),
 ('129','place'): ('medium', 'Private text: the Target novelisation of Enlightenment (private source, not committed; counts only, nothing quoted): yacht 4 mentions, race 34, sail 39, ship 90, Eternal 19, solar system 1; TARDIS.wiki page (read 23 Dec 2026): a race course between planets in the Solar System, sailing ships in space, the course passes Venus'),
 ('131b1','place'): ('medium', 'Private text: the Target novelisation of The Five Doctors (private source, not committed; counts only, nothing quoted): Death Zone 23 mentions, Dark Tower 16, Rassilon 64, Gallifrey 22; TARDIS.wiki page (read 23 Dec 2026): the Death Zone on Gallifrey and the Dark Tower'),
 ('131b2','place'): ('low', 'Private text: the Target novelisation of The Five Doctors (private source, not committed; counts only, nothing quoted): Panopticon 0 mentions, Tomb 23, Rassilon 64, Capitol 7, Gallifrey 22; TARDIS.wiki page (read 23 Dec 2026): the Tomb of Rassilon is inside the Dark Tower; the page text read does not mention the Panopticon; the Tomb is supported, the Panopticon is not found', 'exact label not supported'),
 ('136b2','place'): ('low', 'TARDIS.wiki page Planet of Fire (read 23 Dec 2026): the opening is aboard the TARDIS (the console room is not named; Kamelion is at the console later) and the settings are Lanzarote on 9 May 1984 and Sarn; the Time Vortex is not named; the TARDIS setting is supported, the Vortex is not', 'exact label not supported'),
 ('row899','place'): ('medium', "Tardis Wiki dump (infobox setting, read 22 Dec 2026): St James's, 1864, which matches the stored London 1864 club"),
 ('NOV-5-TOT','place'): ('medium', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Temperance, Maine, 1945, which matches the stored 1940s American suburbia'),
 ('row1577','place'): ('medium', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): The Gardens of the Dead, the stored place name'),
 ('VMA-04-5TH','place'): ('medium', 'Private text: the Missing Adventure novel The Crystal Bucephalus (private source, not committed; counts only, nothing quoted): Bucephalus 280 mentions, restaurant 32, New Alexandria 47; Tardis Wiki dump (infobox setting): Crystal Bucephalus, New Alexandria'),
 ('DEC-1-5TH','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): a cyclotron at Hardy Station; the railway setting agrees with the stored label, England and the 1920s are not stated', 'exact label not supported'),
 ('SS-4-TCE','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Eternity, 1880s; the village is named, the stored label puts it in England and in 1980, only the village and the 1880s agree with the stored year label', 'exact label not supported'),
 ('NOV-5-BAH','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): United States, 1860s; the setting agrees with an American Civil War place, a battlefield and the year 1863 in the label are not stated (AHistory dates the story to 1865)', 'exact label not supported'),
 ('AUD-5-LOTD','place'): ('medium', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Alaska, 1964 and 1994, which agrees with the stored Alaskan wilderness (the date is not rated here: the page gives 1964 and 1994, not 2000, in a story with several settings)'),
 ('row796','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Chodor, 29th century; the stored label spells the planet Cherdor and says 28th century (DiscCon), so the planet is the same by sound only', 'exact label not supported'),
 ('row840','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Ambermouth, 2013 and Kastria; the stored label says the Cornish coast and Aberystwyth (DiscCon), which the page does not support by name', 'exact label not supported'),
 ('COM-5-DWM06','place'): ('low', 'Tardis Wiki dump (infobox setting, read 22 Dec 2026): Celeste; the stored label says a galactic adjudicator outpost, which the page does not name', 'exact label not supported'),
 ('PDA-03','place'): ('low', 'Private text: the Past Doctor Adventure novel The Ultimate Treasure (private source, not committed; counts only, nothing quoted): Rovan 88 mentions, Gelsandor 56, Astroville 45, hoard 4, labyrinth 0; Tardis Wiki dump (infobox setting): Astroville Seven and Gelsandor, 3054; the named places are supported, the labyrinth wording is not', 'exact label not supported'),
 ('MD-5-COM-POT','date'): ('none', 'TARDIS.wiki page Prisoners of Time (read 23 Dec 2026): the page gives the Fifth Doctor segment (In Their Nature, issue 5, 29 May 2013) no in-universe year or place; a real lookup that found no setting year'),
 ('MD-5-COM-POT/r16Fift','date'): ('none', 'TARDIS.wiki page Prisoners of Time (read 23 Dec 2026): the page gives the Fifth Doctor segment (In Their Nature, issue 5, 29 May 2013) no in-universe year or place; a real lookup that found no setting year'),
 ('row756','date'): ('medium', 'TARDIS.wiki page The Haunting of Thomas Brewster (read 23 Dec 2026): set mainly in London in 1851, 1856, 1861, 1865 and 1867 (including 14 November 1867) and an alternate 2008; the stored year 1867 is one of the stated settings'),
 ('row170','date'): ('medium', 'TARDIS.wiki page Cuddlesome (read 23 Dec 2026): the infobox sets it in 2008 and 2011, which includes the stored 2008'),
 ('row170','place'): ('low', 'TARDIS.wiki page Cuddlesome (read 23 Dec 2026): the infobox says Hove, the stored label says Brighton (the Doctor was trying to reach Brighton in 1818); the neighbouring town is not the same place', 'exact label not supported'),
 ('row1561','date'): ('medium', 'TARDIS.wiki page The Lions of Trafalgar (read 23 Dec 2026): set on 23 October 1843 in Trafalgar Square, London, which matches the stored 1843'),
 ('row516','date'): ('medium', 'TARDIS.wiki page Freakshow (read 23 Dec 2026): set in 1905 in Buzzard Creek, Arizona, which matches the stored 1905 (also an owner ruling)'),
 ('row749','date'): ('medium', "TARDIS.wiki page The Mind's Eye (read 23 Dec 2026): the page says AHistory arbitrarily places the story in 2850, which matches the stored 2850 (also an owner ruling); the date is only as good as that arbitrary placement"),
 ('row749','place'): ('medium', 'TARDIS.wiki page The Mind\'s Eye (read 23 Dec 2026): the main setting is YT45, a planet designation the publisher\'s summary does not expand, which matches the stored YT45'),
 ('row699','date'): ('medium', 'TARDIS.wiki page The Game (read 23 Dec 2026): set on the planet Cray in the 25th century (AHistory about 2484), which matches the stored 25th century'),
 ('row657','date'): ('medium', 'TARDIS.wiki page Primeval (read 23 Dec 2026): set on Traken about 1000 BC in the infobox, three thousand years before The Keeper of Traken, which matches the stored date'),
 ('row1538','place'): ('none', 'TARDIS.wiki page Sock Pig (read 23 Dec 2026): the page names no place, only that the story sits between Kinda and The Visitation; a real lookup that found no setting place'),
 ('row764','place'): ('medium', 'TARDIS.wiki page Time Reef (read 23 Dec 2026): an uncharted time reef, a barren rock where the TARDIS crash-lands, which matches the stored label'),
 ('row607','place'): ('medium', 'TARDIS.wiki page The Children of Seth (read 23 Dec 2026): the main setting is the Imperial City of the Sirian Empire in the Archipelago of Sirius, which matches the stored Sirius archipelago'),
 ('row491','place'): ('medium', 'TARDIS.wiki page Ringpullworld (read 23 Dec 2026): a pocket universe, the Ringpull universe, which matches the stored Ringpullworld'),
 ('row617','place'): ('medium', "TARDIS.wiki page Nightmare Country (read 23 Dec 2026): the main setting is Vodyani's World, which matches the stored place"),
 ('row195','place'): ('low', 'TARDIS.wiki page Helter Skelter (read 23 Dec 2026): a bio-engineered planet and amusement park, with no name given, which matches the stored description only in kind', 'exact label not supported'),
 ('row910','place'): ('low', 'TARDIS.wiki page Time in Office (read 23 Dec 2026): set on Gallifrey with the Doctor as Lord President; Kolkokron is the place the Doctor and Tegan are travelling from, not the setting, so the stored owner-listed planet is only the background', 'exact label not supported'),
 ('row1326','place'): ('low', "TARDIS.wiki page The Toy (read 23 Dec 2026): three settings: Arcadia, Gallifrey and the Doctor's TARDIS; Traken appears in Nyssa's dreams and visions only, so the stored Traken is not a scene setting", 'exact label not supported'),
 ('row941','place'): ('medium', 'TARDIS.wiki page Conversion (read 23 Dec 2026): the settings are the MediMill-77 facility, a cyber-occupied planet and Callanna, where the Doctor leaves Marc, Nyssa and Tegan; the stored Callanna is a named setting'),
 ('COM-5-DWM02','date'): ('low', 'TARDIS.wiki page Stars Fell on Stockbridge (read 23 Dec 2026): set in the 1980s in the village of Stockbridge and on an alien ship, published in Doctor Who Monthly 68 and 69 (September and October 1982); the decade agrees with the stored 1982, which is the publication year, so no more than low'),
 ('COM-5-DWM05','date'): ('medium', 'TARDIS.wiki page 4-Dimensional Vistas (read 23 Dec 2026): set on 25 July 1963 near the North Pole, during the Second World War, in Doctor Who Magazine 78 to 83 (1983); the stored 1963 matches'),
 ('COM-5-DWM05','place'): ('low', 'TARDIS.wiki page 4-Dimensional Vistas (read 23 Dec 2026): the Doctor and Gus land near the North Pole by an anomaly and find an Ice Warrior spaceship; the stored label (Ice Warriors and Chronos in the Vortex) is only supported for the Ice Warriors', 'exact label not supported'),
 ('COM-5-DWM01','place'): ('low', 'TARDIS.wiki page The Tides of Time (read 23 Dec 2026): the places are the Matrix (Gallifrey), Melanicus and the Althrace system; Shayde is a character with no setting, so the stored label (Shayde and Melanicus in the Vortex) is only partly supported', 'exact label not supported'),
 ('SS-5-QUAL','date'): ('none', 'TARDIS.wiki page Qualia (read 23 Dec 2026): the page gives no in-universe year; it places the story aboard the TARDIS after Time-Flight and The Five Doctors; a real lookup that found no setting year'),
 ('SS-5-QUAL','place'): ('low', 'TARDIS.wiki page Qualia (read 23 Dec 2026): the story is aboard the TARDIS, in the console room and its corridors; the stored label (a sensory realm in the Vortex) is only supported as the TARDIS interior', 'exact label not supported'),
 ('MD-5-STREP','date'): ('none', "TARDIS.wiki page Categorical Imperative (read 23 Dec 2026): the page gives no specific in-universe year (Earth far in Sarah's future); a real lookup that found no setting year"),
 ('MD-5-STREP/r386Fift','date'): ('none', "TARDIS.wiki page Categorical Imperative (read 23 Dec 2026): the page gives no specific in-universe year (Earth far in Sarah's future); a real lookup that found no setting year"),
 ('DEC-3-5TH','date'): ('none', 'TARDIS.wiki page Lonely Days (read 23 Dec 2026): the page gives no in-universe year (only that it follows Earthshock and Time-Flight); a real lookup that found no setting year'),
 ('DEC-3-5TH','place'): ('low', 'TARDIS.wiki page Lonely Days (read 23 Dec 2026): set on Monitoring Base XL-7, a planet the Doctor won in a poker game and assigned to the Earth Colonies for development, which fits the stored isolated frontier colony in kind only', 'exact label not supported'),
 # Pass 3 (23 Dec 2026, "more than one wiki"): both wikis read; a flagged place none means both wikis name a different place from the stored one.
 ('YB-95-3TH','place'): ('none', 'TARDIS.wiki page The Immortals (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Eastern Europe, c. 1016; the stored label names an invented planet the pages do not mention', 'wiki disagrees'),
 ('ST-BF-05-8TH','place'): ('none', 'TARDIS.wiki page First Born (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): England, the 1950s; the stored label puts it on a planet', 'wiki disagrees'),
 ('ANN-77-04','place'): ('none', 'TARDIS.wiki page Danger Down Below (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Prime City on Aronassus 49; the stored label says an Earth borehole', 'wiki disagrees'),
 ('DEC-4-5TH','place'): ('none', 'TARDIS.wiki page The Parliament of Rats (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the ocean planet Lethe; the stored label says Greater London sewers', 'wiki disagrees'),
 ('ST-BF-03-8TH','place'): ('none', 'TARDIS.wiki page The Church of Saint Sebastian (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lebanon, 24 December 1199; the stored label says an Italian monastery', 'wiki disagrees'),
 ('YB-95-5TH','place'): ('none', 'TARDIS.wiki page Blood Invocation (comic story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Gallifrey (the Capitol); the stored label says an English country estate', 'wiki disagrees'),
 ('COM-5-DWM04','place'): ('none', 'TARDIS.wiki page Lunar Lagoon (comic story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): a Pacific island in July 1963 in a parallel universe; the stored label says the Moon', 'wiki disagrees'),
 ('YB-94-7TH','place'): ('none', 'TARDIS.wiki page Perfect Day (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the two wikis differ (TARDIS.wiki: Earth on the day it is destroyed; dump: Africa, far future) and neither supports Greater London', 'wiki disagrees'),
 ('SS-5-NE','place'): ('none', 'TARDIS.wiki page No Exit (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): F-four, a colony; the stored label says a sealed temporal loop; the page also gives Short Trips: Steel Skies, not Sidesteps', 'wiki disagrees'),
 ('SS-5-DEEP','place'): ('none', "TARDIS.wiki page The Deep (audio story) (read 23 Dec 2026) states no place; the Tardis Wiki dump (read 23 Dec 2026) gives the Doctor's TARDIS; neither supports the stored Earth ocean trench", 'wiki disagrees'),
 ('MD-3-STDP','place'): ('none', 'TARDIS.wiki page The Constant Doctor (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lemaria is the main setting; the stored label says a temporal nexus in the Vortex', 'wiki disagrees'),
 ('MD-4-STDP','place'): ('none', 'TARDIS.wiki page The Constant Doctor (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lemaria is the main setting; the stored label says a temporal nexus in the Vortex', 'wiki disagrees'),
 ('MD-5-STDP','place'): ('none', 'TARDIS.wiki page The Constant Doctor (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lemaria is the main setting; the stored label says a temporal nexus in the Vortex', 'wiki disagrees'),
 ('MD-6-STDP','place'): ('none', 'TARDIS.wiki page The Constant Doctor (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lemaria is the main setting; the stored label says a temporal nexus in the Vortex', 'wiki disagrees'),
 ('MD-7-STDP','place'): ('none', 'TARDIS.wiki page The Constant Doctor (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): Lemaria is the main setting; the stored label says a temporal nexus in the Vortex', 'wiki disagrees'),
 ('ANN-81-02','place'): ('low', 'TARDIS.wiki page Planet of Fear (short story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the planet Ixos-4; the stored label says only a psychic-terror planet, which the page does not name', 'exact label not supported'),
 ('P31-0805','place'): ('low', 'TARDIS.wiki page Confabula (short story) (read 23 Dec 2026): a devastated planet shown as a train system; the stored label names it more exactly than the page; the Tardis Wiki dump has no setting for it', 'exact label not supported'),
 ('row894','place'): ('medium', 'TARDIS.wiki page The Becoming (audio story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the Pandana system, matching the stored label (also an owner ruling)'),
 ('MD-5-COM-MLDW','place'): ('low', "TARDIS.wiki page The Many Lives of Doctor Who (comic story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the Doctor's TARDIS; the stored label says a multi-incarnation anthology in the Time Vortex", 'exact label not supported'),
 ('MD-5-COM-FORG','place'): ('low', 'TARDIS.wiki page The Forgotten (comic story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the TARDIS matrix museum, with other settings; the stored label says a memory museum', 'exact label not supported'),
 ('MD-5-COM-FORG/r372Fift','place'): ('low', 'TARDIS.wiki page The Forgotten (comic story) and Tardis Wiki dump (both read 23 Dec 2026; one source family): the TARDIS matrix museum, with other settings; the stored label says a memory museum', 'exact label not supported'),
 ('PDA-43-5TH','date'): ('low', 'TARDIS.wiki page Superior Beings (novel) (read 23 Dec 2026): the infobox gives no year; its 30th and 31st century categories include the stored ~3020; the Tardis Wiki dump gives no year'),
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

def load_evidence(path=R + 'unrated_batch7_fifth_evidence_v1.csv'):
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
            elif t.startswith('hand reading: Annual OCR'): r[6] = 'Doctor Who Annual OCR text (private source, not committed; pages in the finding)'
            elif t.startswith('hand reading: Doctor Who Companion'): r[6] = 'Doctor Who Companion article (secondary; read 22 Dec 2026)'
            elif t.startswith('hand reading: Private text'): r[6] = 'Private text (Target novelisation or novel; private source, not committed; counts only)'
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
            led.append([title, bid, field, stored, why, 'unrated batch 7 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated batch 7, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('Chas'): note = '%s: rated on a sourced finding by %s; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review batch 7, Fifth Doctor (Sonic Sweep, The Dude, 22 Dec 2026; plan: ladder amended on PR 144): %s' % why
        note += ' Step: %s.' % step_of(rating, src, why)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated batch 7 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch7_fifth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows([r + [step_of(r[5], r[6], r[8])] for r in out])
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
