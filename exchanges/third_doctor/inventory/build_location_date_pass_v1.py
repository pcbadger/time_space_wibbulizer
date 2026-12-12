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
                         location_basis='hand draft v4: ' + h['location_basis'], date_basis='hand draft v4: ' + h['date_basis'],
                         transit_basis=h['transit_basis'], confidence=h['confidence'], flags=h['flags_proposed'], specific='yes', note_next=h['next_step']))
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
H = ['source_id', 'title', 'medium', 'collection', 'location', 'y', 'year', 'yearLabel', 'transit', 'location_basis', 'date_basis', 'transit_basis', 'confidence', 'flags', 'specific', 'note_next']
with open(OUT + 'location_date_pass_v1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=H); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), collections.Counter(r['specific'] for r in rows), collections.Counter(r['transit'] for r in rows))
print(collections.Counter(round(r['y']) for r in rows))
