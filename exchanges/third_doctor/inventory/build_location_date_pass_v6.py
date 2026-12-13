"""Third Doctor first-pass location, date and transit for the 246 eligible unmatched source rows.
Guide 8.5/8.6 (first-pass rule, transit defaults, UNIT bearings). Deduced from titles, collection and print data.
Nothing verified. No beat edited. Run from repo root."""
import csv, re, os
BASE = 'input_data/'
OUT = 'exchanges/third_doctor/inventory/'
sd = [x for x in csv.DictReader(open(OUT + 'source_disposition_v2.csv', encoding='utf-8'))
      if x['effective_class'] in ('eligible_unmatched_needs_research', 'eligible_unmatched_fuzzy_possible_review')]
P = {r['record ID']: r for r in csv.DictReader(open(BASE + 'doctor_who_pass60_master.csv', encoding='utf-8-sig'))}
C = {r['record_id']: r for r in csv.DictReader(open(BASE + 'doctor_who_comics_pass37_master.csv', encoding='utf-8-sig'))}
G = {r['record ID']: r for r in csv.DictReader(open(BASE + 'doctor_who_games_live_pass11_master.csv', encoding='utf-8-sig'))}
A = list(csv.DictReader(open(BASE + 'doctor_who_audio_stories (1).csv', encoding='utf-8-sig')))
# draft rows already worked by hand (v4) win
HAND = {r['source_id']: r for r in csv.DictReader(open(OUT + 'location_date_draft_v4.csv', encoding='utf-8'))}

# Hand-read from Big Finish Third Doctor Adventures volume pages (read by me, 12 Dec 2026) and Chas's relay for Catastrophea.
# (location, y, year, yearLabel, transit, basis, confidence, flags, next)
def _t(loc, y, yr, ylab, tr, basis, conf, flags, nxt):
    return dict(location_proposed=loc, y_proposed=y, year_proposed=yr, year_label_proposed=ylab, transit_proposed=tr,
                location_basis=basis, date_basis='era bearing (UNIT-era) or labelled publication-year proxy; no story year on the page unless the basis says so', transit_basis='default per guide (owner heuristic); TARDIS named on the page where the basis says so', confidence=conf, flags_proposed=flags, next_step=nxt)
U = ' (UNIT dating)'
HAND2 = {
 'row33': ('England \u2014 Dunstanton Lake (fictional)', 3.5, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Vol 1 page: Mike Yates investigates a dig beneath Dunstanton Lake; Jo Grant; region not named so band middle', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row34': ('Human Empire \u2014 futuristic space station', 11.4, 2015.0, '2015 CE (publication proxy)', 'vortex', 'Vol 1 page: lands on a futuristic space station during a diplomatic crisis; TARDIS named', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row35': ('Alien world \u2014 Ephros (dying planet)', 12.5, 2016.0, '2016 CE (publication proxy)', 'vortex', 'Vol 2 page: Doctor and Jo land on Ephros, a dying planet', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row36': ('England \u2014 Bramfield New Town (fictional)', 3.5, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Vol 2 page: Bramfield New Town, Jo\'s cousin\'s husband disappears', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row37': ('Human Empire \u2014 planet Far (Earth empire)', 11.5, 2017.0, '2017 CE (publication proxy)', 'vortex', 'Vol 3 page: planet Far in Earth\'s empire, far future; Daleks', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row38': ('North Sea \u2014 HMS Nemesis', 4.95, 1972.0, '1972 CE, UNIT era' + U, 'local', 'Vol 3 page: North Sea military exercise aboard HMS Nemesis; UNIT called in; no companion named', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row39': ('England \u2014 remote private hospital', 3.5, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Vol 4 page: car park death, remote private hospital; Jo, UNIT, the Monk; Earth implied, region not named', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row40': ('Alien world \u2014 Port Anvil, planet Burnt Salt (remote)', 12.9, 2018.0, '2018 CE (publication proxy)', 'vortex', 'Vol 4 page: derelict mining colony on remote planet Burnt Salt; Cybermen', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row41': ('England \u2014 Cambridge', 3.4, 1972.0, '1972 CE, Jo Grant era with Liz Shaw' + U, 'local', 'Vol 5 page: Doctor and Jo visit Liz Shaw in Cambridge; Primords; Brigadier', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row42': ('England \u2014 English countryside woods', 3.5, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Vol 5 page: woods, UNIT; TARDIS console damaged by a signal (TARDIS present at UNIT); Brigadier, Jo, Benton', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row43': ('England \u2014 Breathe Industries air filtration plant (UNIT guard)', 3.5, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Vol 6 page: UNIT guards the plant; the plant links to another time and place with Daleks (distant planet): split candidate if the Doctor goes there', 'low-medium', 'year-placeholder;unit-date;split-candidate', 'does the Doctor go to the distant planet?'),
 'row44': ('Europe/UK \u2014 Second World War (place not stated, Britain assumed)', 3.5, 1943.0, '1943 CE', 'vortex', 'Vol 6 page: 1943, Second World War, Churchill keyword, occultist Nazis; Time Lords give the Doctor a mission', 'low-medium', '', 'a place name'),
 'row45': ('England \u2014 UNIT HQ (Home Counties bearing)', 2.45, 1970.0, '1970 CE, Liz Shaw era' + U, 'local', 'Vol 7 page: UNIT bases fall; Fulcrum training facility; Doctor, Liz, Brigadier; off-world threat later (split candidate)', 'low-medium', 'year-placeholder;unit-date;split-candidate', 'does the Doctor leave Earth?'),
 'row46': ('Alien world \u2014 ocean planet, former oil rig', 12.5, 2021.0, '2021 CE (publication proxy)', 'vortex', 'Vol 7 page: TARDIS lands on an ocean planet; Sarah Jane', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row47': ('Alien world \u2014 Draconia', 12.4, 2021.0, '2021 CE (publication proxy)', 'vortex', 'Vol 8 page: TARDIS diverted to Draconia; Jo; war with Earth looms', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row48': ('England \u2014 Devon (scientific establishment)', 3.1, 1974.0, '1974 CE, Sarah Jane era' + U, 'local', 'Vol 8 page: Doctor, Sarah and the Brigadier visit a scientific establishment in Devon; the 1855 hoofprints are backstory, present day undated', 'low-medium', 'year-placeholder;unit-date', 'whether the Doctor visits 1855'),
 'P31-1357': ('Alien world \u2014 Kastopheria (Councillor Rekar)', 12.5, 2550.0, '~2550 CE (26th century per the TARDIS Wiki category; exact year unknown)', 'vortex', 'Chas relay (article read by Chas, unread by me): PDA #11, Third Doctor and Jo, Kastopheria; between Planet of the Daleks and The Green Death', 'low-medium', 'year-placeholder', 'exact year'),
}

HAND2.update({
 'row52': ('England \u2014 Isle of Wight', 2.7, 2023.0, '2023 CE (publication proxy; Jo Jones as an older Jo)', 'vortex', 'Return of Jo Jones page (read): Isle of Wight, bird attacks; Jo Jones called by an old friend; Doctor with older Jo implies time travel', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row53': ('Alien world \u2014 Viltris (49th century)', 12.5, 4850.0, '~4850 CE (49th century, per the page)', 'vortex', 'Return of Jo Jones page (read): planet Viltris, 49th century; Jo and the Doctor arrive on a space-time trip', 'medium', '', 'none'),
 'row54': ('Alien world \u2014 Mercator (seafaring planet)', 12.5, 2023.0, '2023 CE (publication proxy)', 'vortex', 'Return of Jo Jones page (read): planet Mercator, condemned wet dock', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row55': ('England \u2014 Huncleath, Norfolk (and Cambridge)', 3.45, 1970.0, '1970 CE, Liz Shaw era' + U, 'local', 'Great Intelligence news item (read): quiet Norfolk village Huncleath, anti-war campaigners in Cambridge; Doctor, Liz, Brigadier, UNIT; 1970s soundscape, no story year', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row58': ('Scotland \u2014 castle symposium', 4.5, 1970.0, '1970 CE, newly exiled Doctor with Liz Shaw' + U, 'local', 'Brain Drain page (read): imposing Scottish castle; newly exiled Doctor, Liz, Brigadier; early exile so Liz era', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row59': ('Alien world \u2014 Konzomia (liberated earlier with Jo)', 12.5, 2025.0, '2025 CE (publication proxy)', 'vortex', 'Operation: Vengeance news item (read): Konzomia and Dunkirk 1940 are both settings; Sarah Jane and the Brigadier travel with the Doctor; Jo guest stars', 'low-medium', 'year-placeholder;split', 'does the Doctor visit Konzomia in this story?'),
 'row60': ('England \u2014 top-secret space tracking station (place not stated)', 3.5, 1972.0, '1972 CE, UNIT era' + U, 'local', 'Imposter Syndrome news item (read): top-secret space tracking station, Centaurus link; Doctor, Sarah Jane, Liz, Brigadier; no place or year', 'low', 'year-placeholder;unit-date', 'place and year'),
 'row502': ('England \u2014 UNIT HQ (1970s) via a 2010 lift', 2.45, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Ledger (read): Jo in a lift on Christmas 2010 taken back to 1970s UNIT HQ with Iris Wildthyme; frame in 2010 is a second date', 'low-medium', 'year-placeholder;unit-date;split-candidate', 'whether the 2010 frame is a Doctor beat'),
 'row531': ('England \u2014 UNIT (place not stated)', 2.5, 1973.0, '1973 CE, Mike Yates as captain' + U, 'local', 'Ledger (read): UNIT meets the alien artist Ikiria; Brigadier turns against Mike Yates', 'low-medium', 'year-placeholder;unit-date', 'place'),
 'row544': ('England \u2014 Kettering, Northamptonshire (inferred)', 3.4, 1973.0, '1973 CE, Benton era' + U, 'local', 'Ledger (read): Benton investigates ghosts and missing people in Kettering undercover; Kettering is the setting candidate; first-pass inference under the guide', 'low-medium', 'year-placeholder;unit-date', 'confirm Kettering'),
 'row625': ('England \u2014 UNIT lab', 2.45, 1972.0, '1972 CE, Jo Grant era' + U, 'local', 'Ledger (read): Doctor apparently dies in a UNIT lab explosion that kills Jo; multi-Doctor; Brigadier rescued by an earlier Doctor and Jamie', 'low-medium', 'year-placeholder;unit-date;multi-doctor', 'Third Doctor scene detail'),
 'row1584': ('Greater London \u2014 Westminster (Prime Minister, UNIT)', 1.4, 1972.0, '1972 CE, 1970s Britain' + U, 'local', 'Ledger (read): 1970s Britain, the Prime Minister relies on UNIT; Treloar narrates', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row1708': ('Alien world \u2014 undersea base', 12.5, 2021.0, '2021 CE (publication proxy)', 'vortex', 'Ledger (read): arrives at an undersea base on an alien world; Sarah Jane', 'low-medium', 'year-placeholder', 'any in-story year'),
 'row1618': ('Alien world \u2014 Samael', 12.5, 2019.0, '2019 CE (publication proxy)', 'vortex', 'Ledger (read): Felicity Morgan on Samael; the Doctor and Jo arrive; Samael candidate unadopted earlier, inferred under the first-pass rule', 'low-medium', 'year-placeholder', 'confirm Samael'),
})
for k, v in HAND2.items():
    HAND[k] = _t(*v)

# Companion-derived era bearings from the tardis.wiki anthology pages (read by me, 12 Dec 2026): lists Doctor and featured characters only, no settings.
LIZ = ('1970.0', '1970 CE, Liz Shaw era' + U); JO = ('1972.0', '1972 CE, Jo Grant era' + U); SJ = ('1974.0', '1974 CE, Sarah Jane era' + U)
def _era(loc, y, era, basis, flags='year-placeholder;unit-date', conf='low-medium', nxt='read the story for place'):
    return (loc, y, float(era[0]), era[1], 'local', basis, conf, flags, nxt)
ENG = 'England \u2014 UNIT-era Earth (England)'
HAND2.update({
 'P31-0906': _era('England \u2014 UNIT HQ, Christmas party (Home Counties bearing)', 2.45, ('1970.98', 'December 1970 CE, Liz Shaw era' + U), 'Christmas Treasury page (read): UNIT Christmas Parties: First Christmas, Third Doctor with Liz Shaw, the Brig, Munro, Yates, Benton, Bell; first Christmas of the Liz era'),
 'P31-0927': ('Europe \u2014 Western Front, Christmas truce', 5.25, 1914.98, 'December 1914 CE (Christmas Truce)', 'vortex', 'Christmas Treasury page (read): UNIT Christmas Parties: Christmas Truce, Third Doctor with Jo, the Brig, Yates, Benton and the Master; publisher blurb has the Doctor visit a Christmas truce in the trenches; a UNIT frame is a possible second place', 'low-medium', 'year-placeholder;split-candidate', 'whether there is a UNIT-party beat as well'),
 'P31-0978': _era(ENG, 2.6, SJ, 'History of Christmas page (read): The Lampblack Wars, Third Doctor with Sarah; no setting listed'),
 'P31-0983': _era(ENG, 2.6, JO, 'History of Christmas page (read): The Thousand Years of Christmas, Third Doctor with Jo and the First and Second Doctors listed; multi-Doctor; no setting listed', flags='year-placeholder;unit-date;multi-doctor'),
 'P31-1197': _era(ENG, 2.6, SJ, 'Christmas Around the World page (read): A Visit from Saint Nicholas, Third Doctor with Sarah Jane and the Brig'),
 'P31-1206': _era(ENG, 2.6, SJ, 'Christmas Around the World page (read): Interesting Times, Third Doctor with Sarah'),
 'P31-1208': _era(ENG, 2.6, JO, 'Christmas Around the World page (read): Lost and Founded, Third Doctor with Jo Grant'),
 'P31-1218': _era(ENG, 2.6, LIZ, 'Indefinable Magic page (read): Hiccup in Time, Third Doctor with Liz'),
 'P31-1225': _era(ENG, 2.6, LIZ, 'Indefinable Magic page (read): The Science of Magic, Third Doctor with Liz'),
 'P31-1230': _era(ENG, 2.6, JO, 'Indefinable Magic page (read): Once upon a Time Machine, Third Doctor with Jo'),
})
for k, v in HAND2.items():
    HAND[k] = _t(*v)

# Big Finish release pages read 12 Dec 2026 (audio): placements and attribution cautions.
HAND2.update({
 'row1199': ('Scotland \u2014 North East Scotland, stone circles', 4.7, 1971.0, '1971 CE, early Yates (young lieutenant)' + U, 'local', 'Vengeance of the Stones page (read): RAF jets vanish over North East Scotland; UNIT, the Doctor, the Brigadier and a young lieutenant Mike Yates; stone circles', 'low-medium', 'year-placeholder;unit-date', 'none for now'),
 'row1464': ('Earth \u2014 far-future haunted house (Hoxx of Balhoon)', 6.5, 2022.0, '2022 CE (publication proxy; far-future Earth, year unknown)', 'vortex', 'Stuff of Nightmares page (read): the Third Doctor and Sarah visit a far-future Earth and find a haunted house', 'low-medium', 'year-placeholder', 'any in-story year'),
})
for k, v in HAND2.items():
    HAND[k] = _t(*v)
CAUTION = {
 'row496': 'Time Vampire page (read): Leela and K9, Fourth Doctor era implied, no Third Doctor named; attribution doubt (hold already recorded)',
 'row1320': 'Waiting for Gadot page (read): remote unnamed world, cameraman Marsh; keywords name the Fourth Doctor and the listing does not confirm a Doctor; attribution doubt',
 'row531': 'Rings of Ikiria page (read): UNIT, Mike Yates on the run; the Doctor is not mentioned in the synopsis or cast; Third Doctor only a keyword',
 'row528': 'Binary page (read): the Doctor is deliberately kept out; Liz Shaw alone; no Doctor presence',
 'row514': 'Specials page (read): Polly and the Brigadier; Doctor only referred to as their former companion; no Doctor presence',
 'row515': 'Specials page (read): Jo returns to Zayin Eight, a planet she visited with the Doctor; the Doctor appears only in the earlier visit; companion-led',
}

# keyword -> (location, y, kind). First match wins. Title and collection text only.
LOC = [
 (r'\bmoon\b|lunar', ('The Moon', 8.5, 'title')),
 (r'\bmars\b|martian', ('Mars', 9.4, 'title')),
 (r'neptune|sedna|solar system|planetoid', ('Outer solar system', 10.5, 'title')),
 (r'venus', ('Venus', 9.2, 'title')),
 (r'back to the sun|\bsun\b', ('Inner solar system — the Sun', 9.7, 'title')),
 (r'paris', ('Europe — Paris, France', 5.3, 'title')),
 (r'prague', ('Europe — Prague, Czech Republic', 5.5, 'title')),
 (r'sakhalin', ('Europe/Asia — Sakhalin Island, Russia', 5.9, 'title')),
 (r'lake|wakefield', ('England — northern England', 3.8, 'title')),
 (r'climping|sussex', ('Home Counties — Sussex coast', 2.65, 'title')),
 (r'kennedy', ('Earth — United States (Dallas, 1963 context)', 6.4, 'title')),
 (r'london|cinema|coal hill', ('Greater London', 1.4, 'title')),
 (r'time vortex|dimension|ether|hidden realm|kaleidoscope', ('Other dimension / vortex', -2.8, 'title')),
 (r'gallifrey|time lord|renegade|legacy of time', ('Gallifrey', 13.5, 'title')),
 (r'cyberm|dalek|zeron|zeta|planet|galaxy|empire|alien|space|far\b|ephros|horofax|polyoptra|unzal|conservitors|molag|meteorite|hungry planet|iron shore|new humans|nowhere', ('Alien world (unnamed)', 12.5, 'title')),
 (r'unit|brigadier|christmas|warfare|bomb|invasion|robot|master|disintegrator|steelfist|stone|ghost|vampire|village|fetch|castle|hospital', ('England — UNIT-era Earth (England)', 2.6, 'era')),
]
def keyword_loc(t):
    for pat, v in LOC:
        if re.search(pat, t, re.I): return v
    return None

def tv_year(issue):  # TV Comic issue N is about 1969.85 + (N-934)/52 (934 = Nov 1969); an estimate
    return round(1969.85 + (issue - 934) / 52, 1)

rows = []
for x in sd:
    s, i, t = x['source'], x['source_id'], x['story_title']
    coll = ''; pub = ''; year = None; ylab = None; ybasis = ''
    if s == 'prose':
        r = P[i]; coll = r['source title']; pub = r['publisher']
    elif s == 'comics':
        r = C[i]; coll = r['publisher']; pub = 'comic'
        m = re.search(r'TV Comic #(\d+)', coll)
        if m: year = tv_year(int(m.group(1))); ylab = '%d CE (TV Comic print bearing)' % int(year); ybasis = 'print-date bearing from the TV Comic issue number (estimate)'
        m = re.search(r'Annual (19\d\d)', coll)
        if m: year = float(m.group(1)); ylab = '%s CE (annual print bearing)' % m.group(1); ybasis = 'annual print year (bearing only)'
        m = re.search(r'(TV Action|Countdown)', coll)
        if m and year is None: year = 1972.0; ylab = '1972 CE (Third Doctor UNIT-era bearing)'; ybasis = 'weekly strip of c.1971-73; era bearing'
    elif s == 'games':
        r = G[i]; coll = r['medium']
    else:
        n = int(i.replace('row', '')); r = A[n - 2]; coll = r['boxset or collection title']; pub = r['source']
    h = HAND.get(i)
    if h:
        loc, y, yr, ylabel, tr = h['location_proposed'], float(h['y_proposed']), float(h['year_proposed']), h['year_label_proposed'], h['transit_proposed']
        rows.append(dict(source_id=i, title=t, medium=s, collection=coll, location=loc, y=y, year=yr, yearLabel=ylabel, transit=tr,
                         location_basis='hand-read: ' + h['location_basis'], date_basis='hand-read: ' + h['date_basis'],
                         transit_basis=h['transit_basis'], confidence=h['confidence'], flags=h['flags_proposed'], specific='hand-read', note_next=h['next_step']))
        continue
    kw = keyword_loc(t + ' ' + coll)
    if kw: loc, y, kind = kw
    else: loc, y, kind = 'England — UNIT-era Earth (England)', 2.6, 'default'
    specific = 'title keyword' if kind == 'title' else ('era default' if kind in ('era', 'default') else kind)
    # date
    if year is None:
        year = 1972.0; ylab = '1972 CE (Third Doctor UNIT-era bearing)'; ybasis = 'Third Doctor era midpoint (1970-74), no story date found'
    flags = ['year-placeholder']
    if loc.startswith('England') or loc.startswith('Home Counties') or loc.startswith('Greater London'):
        flags.append('unit-date'); ylab += ' (UNIT dating)' if '(UNIT dating)' not in ylab else ''
    # transit: single-beat default; early era mostly local; other planets/dimensions TARDIS
    if y >= 5 or y < 0: tr = 'vortex'; tb = 'default: single beat away from contemporary England; TARDIS (owner heuristic)'
    else: tr = 'local'; tb = 'default: single beat in UNIT-era England, early Third Doctor era mostly local (owner heuristic; era position unknown)'
    conf = 'low' if kind in ('era', 'default') else 'low-medium'
    rows.append(dict(source_id=i, title=t, medium=s, collection=coll, location=loc, y=y, year=year, yearLabel=ylab, transit=tr,
                     location_basis=('title/collection keyword' if kind == 'title' else 'era default: no setting information held; Third Doctor mostly on contemporary Earth in England'),
                     date_basis=ybasis, transit_basis=tb, confidence=conf, flags=';'.join(flags), specific=specific,
                     note_next='read the story or publisher page to replace the default'))

EXTRA = [dict(source_id='row59-b', title='Operation: Vengeance (Dunkirk, 1940)', medium='audio', collection='Operation: Vengeance (Oct 2025)', location='Europe \u2014 Dunkirk, France', y=5.2, year=1940.4, yearLabel='May-June 1940 CE (Dunkirk)', transit='vortex',
 location_basis='Operation: Vengeance news item (read): 1940 at Dunkirk is the centre of the plot (Jo\'s father Private Terry Grant); second beat of a two-place story', date_basis='the page gives 1940 at Dunkirk', transit_basis='default: time travel to 1940; TARDIS (owner heuristic; later beat only slightly more likely local)', confidence='medium', flags='split', specific='hand-read', note_next='confirm the Doctor is at Dunkirk and the order of the two beats')]
rows.extend(EXTRA)
for r_ in rows:
    if r_['source_id'] in CAUTION: r_['note_next'] = 'CAUTION: ' + CAUTION[r_['source_id']] + '; ' + r_['note_next']
H = ['source_id', 'title', 'medium', 'collection', 'location', 'y', 'year', 'yearLabel', 'transit', 'location_basis', 'date_basis', 'transit_basis', 'confidence', 'flags', 'specific', 'note_next']
with open(OUT + 'location_date_pass_v6.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=H); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), collections.Counter(r['specific'] for r in rows), collections.Counter(r['transit'] for r in rows))
print(collections.Counter(round(r['y']) for r in rows))
