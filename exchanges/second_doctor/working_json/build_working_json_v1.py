#!/usr/bin/env python3
"""Build a WORKING Second Doctor JSON (not production).

Reads only: data/doctor_02.json (never written), the pinned input_data CSVs and
the research CSVs in exchanges/second_doctor/inventory. Writes only into
exchanges/second_doctor/working_json/.

Output: doctor_02_working.json (production schema plus the extra fields used by
the First Doctor file), field_sources_v1.csv, notes_audit_v1.csv,
placement_v1.csv, checks_v1.csv.
"""
import csv, json, re, hashlib, collections, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
INV = os.path.join(ROOT, 'exchanges', 'second_doctor', 'inventory')
OUT = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(ROOT, 'input_data')


def rd(path, enc='utf-8'):
    with open(path, encoding=enc, newline='') as f:
        return list(csv.DictReader(f))


def by(rows, key):
    return {r[key]: r for r in rows}


prod_path = os.path.join(ROOT, 'data', 'doctor_02.json')
prod_bytes = open(prod_path, 'rb').read()
prod = json.loads(prod_bytes)
prod_ids = {b['id'] for b in prod['beats']}

rb = by(rd(os.path.join(INV, 'row_basis_v2.csv')), 'source_id')
lo = by(rd(os.path.join(INV, 'location_class_v17.csv')), 'source_id')
pw = by(rd(os.path.join(INV, 'personal_order_window_v9.csv')), 'source_id')
ca = by(rd(os.path.join(INV, 'cast_draft_v5.csv')), 'source_id')
py = by(rd(os.path.join(INV, 'proxy_year_v5.csv')), 'source_id')
pu = by(rd(os.path.join(INV, 'date_publisher_upgrade_v1.csv')), 'source_id')
prose = by(rd(os.path.join(IN, 'doctor_who_pass60_master.csv'), 'utf-8-sig'), 'record ID')
comics = by(rd(os.path.join(IN, 'doctor_who_comics_pass37_master.csv'), 'utf-8-sig'), 'record_id')
games = by(rd(os.path.join(IN, 'doctor_who_games_live_pass11_master.csv'), 'utf-8-sig'), 'record ID')
audio = rd(os.path.join(IN, 'doctor_who_audio_stories (1).csv'), 'utf-8-sig')
comics_ev = by(rd(os.path.join(INV, 'comics_evidence_v1.csv')), 'record_id')
audio_ev = {r['story_title']: r for r in rd(os.path.join(INV, 'audio_evidence_v1.csv'))}

# ---------------------------------------------------------------- dates
# Manual year table for date values that are not a plain four-digit year.
# (year, yearLabel). A label starting with "~" is approximate.
MANUAL_YEAR = {
    'P31-0314': (2007.96, 'December 2007'),
    'P31-0442': (1150, '~12th century CE'),
    'P31-0603': (1995, '~1990s'),
    'P31-0621': (1999.96, 'December 1999'),
    'P31-0687': (2102, '~2102 CE'),
    'P31-0836': (1969.55, 'July 1969 (Moon landing)'),
    'P31-0854': (1866.43, '5 June 1866'),
    'P31-0872': (1875, '~19th century CE'),
    'P31-0876': (700, '~1st century BCE to 15th century CE'),
    'P31-0886': (1348, '~mid-14th century CE'),
    'P31-0944': (850, '~8th or 9th century CE'),
    'P31-0980': (1655, '~1650s CE (winter solstice)'),
    'P31-1076': (54010, '54010 CE'),
    'P31-1142': (-71, '71 BCE'),
    'P31-1149': (1297, '~13th century CE'),
    'P31-1199': (1903, '~1902 to 1904 CE'),
    'P31-1223': (1935, '1935 (first part)'),
    'P31-1279': (1951, '~Korean War era'),
    'P31-1748': (60, '~60 CE'),
    'P38-0001': (1963.55, 'Summer 1963'),
    'CM03-0020': (2135, '2135 CE'),
    'CM03-0021': (1969, '1969 CE'),
    'CM03-0029': (1988, '1988 CE'),
    'CM03-0036': (1989, '1989 CE'),
    'CM03-0054': (1965, '~1960s'),
    'CM35-0015': (2300, '~2300 CE'),
    'GL06-0014': (1996, 'after 1996 CE'),
    'row1318': (1912, '~1912 CE'),
    'row1747': (1869, '~Victorian era (1837 to 1901)'),
    'P31-1159': (1968, 'Undated'),
}
CHAINED = {'P31-1159'}
# Relative anchors: the anchor story's stored year is used.
RELATIVE_ANCHOR = {
    'P31-0464': 'The Seeds of Death',
    'P31-1001': 'The Web of Fear',
}
prod_by_title = {}
for b in prod['beats']:
    prod_by_title.setdefault(b['title'].split(' (')[0].strip().lower(), b)


def year_for(sid):
    """Return (year, label, kind) where kind is 'dated' or 'placeholder'."""
    r = rb[sid]
    if sid in MANUAL_YEAR:
        y, lab = MANUAL_YEAR[sid]
        kind = 'dated'
        if r['date_basis_class'].startswith('relative'):
            kind = 'placeholder'
        if sid in CHAINED:
            kind = 'chained'
        return y, lab, kind
    if sid in RELATIVE_ANCHOR:
        a = prod_by_title.get(RELATIVE_ANCHOR[sid].lower())
        if a:
            return a['year'], '~' + a['yearLabel'].lstrip('~'), 'placeholder'
    v = r['date_value'].strip()
    if sid in pu:
        v = pu[sid]['proposed_date'] or v
    m = re.fullmatch(r'(\d{4})', v)
    if m:
        y = int(m.group(1))
        if r['date_basis_class'].startswith('publication proxy'):
            return y, '~%d CE' % y, 'placeholder'
        return y, '%d CE' % y, 'dated'
    # relative or non-calendar with a proxy
    if sid in py:
        y = int(py[sid]['proxy_year'])
        return y, '~%d CE' % y, 'placeholder'
    raise SystemExit('no year for ' + sid + ' ' + v)


# ---------------------------------------------------------------- places
def spread(sid, lo_, hi_):
    h = int(hashlib.sha1(sid.encode()).hexdigest(), 16) % 1000 / 1000.0
    return round(lo_ + (hi_ - lo_) * h, 3)


# keyword -> y (guide 3.2.1). First match wins.
Y_RULES = [
    (r"tardis|time vortex|the vortex", -2.12),
    (r"outside the universe|multivarium|another dimension|eshraya", None),  # handled below
    (r"inside a uranium nucleus", -3.4),
    (r"charon|pluto", 10.9),
    (r"\bmoon\b|moon landing", 8.5),
    (r"\bmars\b", 9.4),
    (r"mercury", 9.1),
    (r"venus", 9.2),
    (r"antarctica", 6.9),
    (r"leicester square|london|hammersmith|kensington|paternoster|covent|south bank|carlton grange|warehouse 9", 1.4),
    (r"surrey|reigate|hampshire|totton|kent|sussex|piltdown", 2.5),
    (r"suffolk|canterbury|leeds|england|stone age britain|medieval england|dyrons", 3.5),
    (r"scotland|wallace|edinburgh|cape wrath", 4.6),
    (r"ireland", 4.5),
    (r"france|normandy|paris|prague|italy|bruttium|switzerland|tromesis|scandinavia|europe", 5.5),
    (r"stalingrad|soviet|uzbekistan", 5.8),
    (r"usa|new york|new jersey|texas|arizona|hollywood|us airbase|florida", 6.4),
    (r"china|xianyang|india|sumatra|egypt|alexandria|korean|mexico|australia|isle of wight", 6.5),
    (r"hy-brasil", 5.1),
    (r"earth\b|island", 6.5),
]


Y_OVERRIDE = {
    'GL06-0014': (6.5, 'manual:Earth (technology expo)'),
    'P31-0966': (6.5, 'manual:Earth (hospital ward)'),
    'P31-0999': (6.2, 'manual:Earth (Myra, Near East)'),
    'P31-1194': (6.5, 'manual:Earth (family home)'),
    'P31-0931': (6.5, 'manual:Earth (setting not named)'),
    'row1351': (0.1, "manual:Totter's Lane"),
    'row570': (3.5, 'manual:England (garden party)'),
    'CM01-0080': (12.5, 'manual:setting not named'),
}


def y_for(sid, text, cls):
    if sid in Y_OVERRIDE:
        return Y_OVERRIDE[sid]
    t = text.lower()
    if cls == 'extra_dimensional_or_vortex' or cls == 'tardis_internal':
        if re.search(r'tardis|time vortex|the vortex', t):
            return -2.12, 'tardis-or-vortex'
        return round(-2.5 + spread(sid, 0, 0.4), 3), 'other-dimension'
    # satellite/space bodies first so "space station" is not mistaken for a place
    if re.search(r'space station|sky station|prison in space|hospital ship|deep space|black hole|dead star|asteroid|satellite 5|starlight|\bship\b|spaceship|spaceport|dome on an asteroid', t) and not re.search(r'sumatra', t):
        return round(11.0 + spread(sid, 0.05, 0.8), 3), 'space-human'
    for pat, val in Y_RULES:
        if val is None:
            continue
        if re.search(pat, t):
            return val, 'keyword:' + pat.split('|')[0]
    if cls == 'space_or_planet_unnamed' or cls == 'stated_place':
        return round(12.0 + spread(sid, 0.05, 0.8), 3), 'alien-world'
    return 12.5, 'default-unknown'


# ---------------------------------------------------------------- wording
EMOJI = {'novel': '\U0001F4D6', 'short': '\U0001F4DD', 'comic': '\U0001F4AC', 'audio': '\U0001F3A7', 'game': '\U0001F3AE'}
BAD = re.compile(r'(page|wiki|tag\b|secondary|spoiler|reviewer|held|placeholder|owner|candidate|coordinate|not stated|supported|publisher|infobox|listing|unnamed odd|precision|review says|mentioned|frame s|unverified|inferred|multi-scene|no single place|reference|evidence|kept|proxy|\bpart\b|retain|according)', re.I)


def clean_setting(loc):
    s = re.sub(r'\s*\([^)]*\)', '', loc).strip().rstrip('.;')
    s = re.sub(r':\s*shared story location', '', s)
    s = s.split(';')[0].strip()
    s = re.sub(r':.*$', '', s).strip() if re.match(r'^[A-Z][A-Za-z ]+:\s', s) and len(s.split(':')[0]) < 20 else s
    if not s or BAD.search(s) or len(s) > 90:
        return ''
    return s


def media_info(sid):
    """(category, era, event, creation_line, release)"""
    if sid.startswith('P'):
        r = prose[sid]
        pub, st, fam = r['publisher'], r['source title'], r['publication family']
        is_novel = (r['medium'].lower() == 'novel')
        # production Second Doctor convention: prose short stories are stored as category 'novel'
        cat = 'novel'
        era = 'Novel • ' + st if is_novel else 'Short Story • ' + st
        event = '[%s] %s%s' % (EMOJI['novel'], st, (' (%s)' % pub) if pub and pub not in st else '')
        date = (r['publication date'] or '').strip()
        line = '%s in %s%s' % ('Novel' if is_novel else 'Short story', st, (' (%s, %s)' % (pub, date[:4])) if pub and date else ((' (%s)' % pub) if pub else ''))
        return cat, era, event, line
    if sid.startswith('CM'):
        r = comics[sid]
        pub = r['publisher']
        ev = comics_ev.get(sid, {})
        rel = ev.get('appearances_release_date', '') or ev.get('tvcomic_released', '')
        era = 'Comic • ' + (re.split(r'\s*#|\s*\(', pub)[0] or pub)
        era = 'Comic • ' + (pub if len(pub) < 40 else re.split(r'\s*\(', pub)[0])
        event = '[%s] %s' % (EMOJI['comic'], pub)
        line = 'Comic strip in %s' % pub
        return 'comic', era, event, line
    if sid.startswith('GL'):
        r = games[sid]
        event = '[%s] %s (%s)' % (EMOJI['game'], r['publication family'], r['medium'])
        line = '%s: %s' % (r['medium'], r['publication family'])
        return 'game', 'Game • ' + r['publication family'], event, line
    # audio
    n = int(sid[3:])
    r = audio[n - 2]
    coll = r['boxset or collection title']
    src = r['source'].replace('Big Finish – ', '')
    era = 'Audio • ' + src
    event = '[%s] %s: %s' % (EMOJI['audio'], src, coll)
    base = re.sub(r'\s*\(.*?\)', '', coll).strip().lower()
    line = 'Big Finish audio in %s' % coll if (base in src.lower() or src.lower() in base) else 'Big Finish audio: %s, %s' % (src, coll)
    return 'audio', era, event, line


COMMON_FIRST = {'a', 'an', 'the', 'at', 'on', 'inside', 'near', 'outside', 'hospital', 'garden', 'unnamed', 'north', 'somewhere', 'alien', 'stone', 'occupied', 'war-torn'}


def title_of(sid):
    return rb[sid]['story_title']


# ---------------------------------------------------------------- windows
WINDOW_RANK = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6}


def cand_window(sid):
    code = pw[sid]['cohort_code']
    band = pw[sid]['band_v2']
    if band.startswith('F') or 'Season 6B' in band:
        return 'F', 6
    if code in WINDOW_RANK:
        return code, WINDOW_RANK[code]
    if band.startswith('F') or 'Season 6B' in band:
        return 'F', 6
    if band.startswith('B to E'):
        return 'B-E', 3.5
    if band.startswith('Second Doctor era, unspecific'):
        return 'unspecific', 99
    m = re.match(r'([A-F])\b', band)
    if m:
        return m.group(1), WINDOW_RANK[m.group(1)]
    return 'unspecific', 99


def beat_window(b):
    c = b.get('companions', '')
    if 'John Who' in c or c in ('Solo', 'Lady Serena', 'Brigadier'):
        return 99
    if b.get('era', '').find('Season 6B') >= 0:
        return 6
    if 'Zoe' in c:
        return 5
    if 'Victoria' in c:
        return 4
    if 'Jamie' in c and ('Ben' in c or 'Polly' in c):
        return 2
    if 'Jamie' in c:
        return 3
    if 'Ben' in c:
        return 1
    return 99


# ---------------------------------------------------------------- build
cands = []
merged_note = []
# Daleks Invade Zaos: one story under two source ids -> one working beat
ZAOS = ('P55-0003', 'CM01-0129')

for sid in rb:
    if sid == ZAOS[1]:
        continue
    cat, era, event, line = media_info(sid)
    if sid == ZAOS[0]:
        # the published strip is the comic; keep the comic's publication line
        cat, era, event, line = media_info(ZAOS[1])
    year, ylab, ykind = year_for(sid)
    loc = lo[sid]['location']
    if BAD.search(loc) and sid not in ('P31-0302',):
        pass
    cls = rb[sid]['location_class']
    text_for_y = loc
    if sid == 'P31-0593':
        text_for_y = 'the Time Lords'  # final episode of The War Games: Time Lord setting
    if sid == 'GL05-0003':
        text_for_y = 'caves'
    if sid == 'P31-0931':
        text_for_y = ''
    if sid == 'CM01-0080':
        text_for_y = ''
    y, yrule = y_for(sid, text_for_y, cls)
    if sid == 'P31-0593':
        y, yrule = 13.5, 'rule:Time Lord trial (Gallifrey band)'
    # production-style location text: cleaned story setting, else a neutral label
    setting = clean_setting(loc)
    loc_out = setting or {'space_or_planet_unnamed': 'Unnamed alien world', 'stated_place': 'Unspecified',
                          'tardis_internal': "The Doctor's TARDIS", 'extra_dimensional_or_vortex': 'Time Vortex / another dimension',
                          'page_tag_only': 'Earth', 'placeholder_unnamed_setting': 'Unspecified'}.get(cls, 'Unspecified')
    win, rank = cand_window(sid)
    cast = ca[sid]
    eff_cast = (cast['beat_effective_cast'].strip() or cast['effective_story_carry'].strip()
                if cast['beat_disposition'] == '' or True else '')
    if cast['beat_scope'] and not cast['beat_effective_cast'].strip():
        eff_cast = ''
    friends = '; '.join(x.strip() for x in eff_cast.split(';') if x.strip()) if eff_cast else ''
    if cast['cast_status'] == 'owner_ruling_solo':
        friends = 'Solo'
    comp_legacy = ', '.join(x.strip() for x in friends.split(';') if x.strip()) if friends and friends != 'Solo' else ('Solo' if friends == 'Solo' else '')
    flags = [cat if cat in ('novel', 'audio') else None]
    flags = [f for f in flags if f]
    if ykind == 'placeholder':
        flags.append('year-placeholder')
    if ykind == 'chained':
        flags.append('year-chained')
    if yrule in ('default-unknown', 'alien-world') or rb[sid]['location_class'] in ('space_or_planet_unnamed', 'placeholder_unnamed_setting', 'page_tag_only'):
        flags.append('setting-inferred')
    if win in ('unspecific', 'B-E'):
        flags.append('order-window-only')
    if len(rb[sid]['holds']) and 'Season 6B' in pw[sid]['band_v2']:
        pass
    # multi-Doctor stories in Season 6B
    if win == 'F':
        flags.append('multi-doctor')
    if pw[sid]['season6b_flag']:
        flags.append('season-6b')
    flags = list(dict.fromkeys(flags))

    # note: story / creation only
    parts = [line + '.']
    st = clean_setting(loc)
    if st and cls in ('stated_place', 'space_or_planet_unnamed', 'extra_dimensional_or_vortex') and not re.match(r'(an? )?unnamed|a space station|a prison in space|an unnamed', st, re.I):
        low = st[0].lower() + st[1:] if st.split()[0].lower() in COMMON_FIRST else st
        if re.match(r'(inside|at|on|near|outside|north of|somewhere)\b', low, re.I):
            parts.append('Set %s.' % low)
        else:
            parts.append('Set in %s.' % low)
    note = ' '.join(parts)

    beat = collections.OrderedDict()
    beat['id'] = sid
    beat['doctor'] = '2nd Doctor'
    beat['era'] = era
    beat['title'] = title_of(sid)
    beat['location'] = loc_out[0].upper() + loc_out[1:]
    beat['year'] = year
    beat['yearLabel'] = ylab
    beat['y'] = y
    beat['transit'] = ''
    beat['companions'] = comp_legacy
    beat['friends'] = friends
    beat['foes'] = ''
    beat['event'] = event
    beat['note'] = note
    beat['category'] = cat
    beat['flags'] = flags
    beat['conformedDataset'] = True  # read per beat by the app: blank cast and blank transit stay unknown, y is not remapped
    beat['storyId'] = sid
    beat['window'] = win
    if sid == ZAOS[0]:
        beat['sourceIds'] = list(ZAOS)
    cands.append((rank, beat, sid, yrule, win))

# ---------------------------------------------------------------- order
existing = list(prod['beats'])
ranks = [beat_window(b) for b in existing]
out = []
placement = []
groups = collections.defaultdict(list)
for rank, beat, sid, yrule, win in sorted(cands, key=lambda c: (c[0], c[1]['category'], c[2])):
    groups[rank].append((beat, sid, yrule, win))


def insert_after_index(rank):
    # last existing beat whose window rank is <= candidate rank (existing order never changes)
    if rank == 99:
        return len(existing) - 1
    best = -1
    for i, rk in enumerate(ranks):
        if rk <= rank and rk != 99:
            best = i
    return best


inserts = collections.defaultdict(list)
for rank, items in groups.items():
    idx = insert_after_index(rank if rank != 3.5 else 3)
    for beat, sid, yrule, win in items:
        inserts[idx].append((beat, sid, yrule, win))
for i, b in enumerate(existing):
    out.append(b)
    for beat, sid, yrule, win in inserts.get(i, []):
        out.append(beat)
        placement.append((len(out), sid, beat['title'], win, 'after production beat %s' % b['id']))
for beat, sid, yrule, win in inserts.get(-1, []):
    out.insert(0, beat)
    placement.append((0, sid, beat['title'], win, 'start of file'))

# ---- The Dude, 12 Dec 05:42: the last Second Doctor story before regeneration is The Night Walkers,
# not The Two Doctors. Applied to this working copy only; data/doctor_02.json is untouched.
OWNER_EDITS = []
for b_ in out:
    if b_['id'] == '52':
        b_['title'] = 'The Two Doctors'
        b_['event'] = '[-] Second Doctor and Jamie sent on a Time Lord mission'
        b_['note'] = 'The Second Doctor and Jamie are sent on a Time Lord mission that ends in Seville, where the Sixth Doctor and Peri find them.'
        b_['flags'] = [f for f in b_['flags'] if f != 'regen']
        OWNER_EDITS.append('52: regeneration removed from The Two Doctors (title, event, note, regen flag)')
nw = [i for i, b_ in enumerate(out) if b_['id'] == 'COM-2-TVC15'][0]
nwb = out.pop(nw)
nwb['title'] = 'The Night Walkers (TV Comic)'
nwb['era'] = 'Comic • TV Comic #934–936'
nwb['location'] = 'England — Home Counties (probable)'
nwb['y'] = 2.5
nwb['year'] = 1969
nwb['yearLabel'] = '1969 CE (TV Comic #934–936, Nov 1969)'
nwb['companions'] = ''
nwb['friends'] = ''
nwb['transit'] = ''
nwb['conformedDataset'] = True
nwb['note'] = ('TV Comic strip, issues 934\u2013936 (Polystyle), published in November 1969, six weeks before Spearhead from Space began. '
               'It is set in England, probably the Home Counties. It is the only comic strip to show the moment of regeneration for a televised Doctor; part three, published 22 November 1969, ends the Second Doctor\'s life.')
nwb['flags'] = list(nwb['flags']) + ['year-placeholder']
nwb['event'] = '[✦] SECOND REGENERATION (→ 3rd Doctor Exile)'
nwb['flags'] = list(nwb['flags']) + ['regen']
out.append(nwb)
for b_ in out:
    if b_['id'] in ('PDA-32', 'PDA-36', 'PDA-60'):
        b_['flags'] = [f for f in b_['flags'] if f != 'echo']
        OWNER_EDITS.append('%s: echo flag removed' % b_['id'])
OWNER_EDITS.append('COM-2-TVC15: The Night Walkers moved to the end of the file and carries the regeneration')

doc = collections.OrderedDict()
doc['doctorIndex'] = prod['doctorIndex']
doc['doctor'] = prod['doctor']
doc['workingFile'] = {
    'status': 'working copy; not production; data/doctor_02.json is unchanged',
    'baseline': 'data/doctor_02.json sha256 ' + hashlib.sha256(prod_bytes).hexdigest(),
    'candidateBeatsAdded': len(cands),
    'ownerEdits': OWNER_EDITS,
}
doc['eraRange'] = prod['eraRange']
doc['beats'] = out
doc['companionBranches'] = prod['companionBranches']
with open(os.path.join(OUT, 'doctor_02_working.json'), 'w', encoding='utf-8') as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
    f.write('\n')

# ------------------------------------------------------------- audits
with open(os.path.join(OUT, 'placement_v1.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['array_position', 'source_id', 'title', 'window', 'placed'])
    for row in sorted(placement):
        w.writerow(row)
with open(os.path.join(OUT, 'field_sources_v1.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['source_id', 'title', 'y_rule', 'year_kind', 'location_class', 'band', 'cast_status'])
    for rank, beat, sid, yrule, win in sorted(cands, key=lambda c: c[2]):
        w.writerow([sid, beat['title'], yrule, 'placeholder' if 'year-placeholder' in beat['flags'] else 'dated',
                    rb[sid]['location_class'], pw[sid]['band_v2'], ca[sid]['cast_status']])
with open(os.path.join(OUT, 'notes_audit_v1.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['id', 'title', 'note', 'has_setting_sentence'])
    for rank, beat, sid, yrule, win in sorted(cands, key=lambda c: c[2]):
        w.writerow([sid, beat['title'], beat['note'], 'Set in' in beat['note']])

# ------------------------------------------------------------- checks
checks = []
ids = [b['id'] for b in out]
checks.append(('unique ids', len(ids) == len(set(ids))))
checks.append(('no clash with production ids (candidates)', not ({b['id'] for _, b, *_ in cands} & prod_ids)))
checks.append(('production beats in stored order apart from The Night Walkers moved last', [b['id'] for b in out if b['id'] in prod_ids and b['id'] != 'COM-2-TVC15'] == [b['id'] for b in prod['beats'] if b['id'] != 'COM-2-TVC15']))
checks.append(('production beat content unchanged apart from the owner edits (52, COM-2-TVC15, echo flag on PDA-32, PDA-36, PDA-60)', all(b == prod['beats'][[x['id'] for x in prod['beats']].index(b['id'])] for b in out if b['id'] in prod_ids and b['id'] not in ('52', 'COM-2-TVC15', 'PDA-32', 'PDA-36', 'PDA-60'))))
checks.append(('no echo flag left; the three PDA beats differ from production only by the missing echo flag', not any('echo' in b['flags'] for b in out) and all({k: v for k, v in b.items() if k != 'flags'} == {k: v for k, v in prod['beats'][[x['id'] for x in prod['beats']].index(b['id'])].items() if k != 'flags'} for b in out if b['id'] in ('PDA-32', 'PDA-36', 'PDA-60'))))
checks.append(('exactly one regen beat and it is last', [b['id'] for b in out if 'regen' in b['flags']] == ['COM-2-TVC15'] and out[-1]['id'] == 'COM-2-TVC15'))
checks.append(('beats = 155 + candidates', len(out) == 155 + len(cands)))
checks.append(('every y within -4..14.2', all(-4.0 <= b['y'] <= 14.2 for b in out)))
checks.append(('every beat has year, yearLabel, y, category', all(all(k in b for k in ('year', 'yearLabel', 'y', 'category')) for b in out)))
badnote = [beat['id'] for _, beat, *_ in cands if re.search(r'(verif|wiki|infobox|proxy|inferred|placeholder|reviewer|page|source|evidence|owner|The Dude|hold)', beat['note'], re.I)]
checks.append(('candidate notes carry no process wording', not badnote))
checks.append(('data/doctor_02.json bytes unchanged', hashlib.sha256(open(prod_path, 'rb').read()).hexdigest() == hashlib.sha256(prod_bytes).hexdigest()))
checks.append(('candidate transit left blank', all(b['transit'] == '' for _, b, *_ in cands)))
checks.append(('Solo only where owner ruling', sum(1 for _, b, *_ in cands if b['friends'] == 'Solo') == 1))
with open(os.path.join(OUT, 'checks_v1.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['check', 'result', 'detail'])
    for name, ok in checks:
        w.writerow([name, 'PASS' if ok else 'FAIL', ''])
    if badnote:
        w.writerow(['note wording offenders', 'INFO', ' '.join(badnote)])
print(len(cands), 'candidates;', len(out), 'beats;', collections.Counter(c[4] for c in cands))
for name, ok in checks:
    print('PASS' if ok else 'FAIL', name)
if badnote:
    print('note offenders', badnote)
