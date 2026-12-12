"""First-pass location, y, year, transit for source rows of Doctors 4 to 15, War, Fugitive (and 3rd already done elsewhere).
Guide 8.5/8.6: usable and plausible first, one beat per story, defaults labelled, nothing verified, no data file touched.
Run from repo root: python3 exchanges/all_doctors_first_pass/build_first_pass_v1.py"""
import csv, json, re, os, collections, statistics
B = 'input_data/'; OUT = 'exchanges/all_doctors_first_pass/'
P = list(csv.DictReader(open(B + 'doctor_who_pass60_master.csv', encoding='utf-8-sig')))
C = list(csv.DictReader(open(B + 'doctor_who_comics_pass37_master.csv', encoding='utf-8-sig')))
G = list(csv.DictReader(open(B + 'doctor_who_games_live_pass11_master.csv', encoding='utf-8-sig')))
A = list(csv.DictReader(open(B + 'doctor_who_audio_stories (1).csv', encoding='utf-8-sig')))
ORD = {'4': 'Fourth', '5': 'Fifth', '6': 'Sixth', '7': 'Seventh', '8': 'Eighth', '9': 'Ninth', '10': 'Tenth', '11': 'Eleventh', '12': 'Twelfth', '13': 'Thirteenth', '14': 'Fourteenth', '15': 'Fifteenth'}
def ordn(n): return {1:'st',2:'nd',3:'rd'}.get(n if n < 20 else n % 10, 'th')
# Doctor key -> (data file, prose/comics/games label, audio label)
DOCS = {}
for n in range(4, 16):
    DOCS['%02d' % n] = ('doctor_%02d.json' % n, ['%d%s Doctor' % (n, ordn(n))], [ORD[str(n)] + ' Doctor'])
DOCS['WD'] = (None, ['War Doctor'], ['War Doctor', 'Doctor of War'])
DOCS['FD'] = (None, ['Fugitive Doctor'], ['Fugitive Doctor'])
def norm(t):
    t = re.sub(r'\(.*?\)', ' ', t.lower())
    return re.sub(r'[^a-z0-9]+', '', t)
LOC = [
 (r'\bmoon\b|lunar', ('The Moon', 8.5)), (r'\bmars\b|martian|ice warrior', ('Mars', 9.4)),
 (r'neptune|sedna|pluto|saturn|jupiter|solar system|titan\b', ('Outer solar system', 10.5)), (r'venus', ('Venus', 9.2)),
 (r'\bsun\b', ('Inner solar system — the Sun', 9.7)),
 (r'paris|france|versailles', ('Europe — France', 5.3)), (r'rome|roman|pompeii|venice|italy', ('Europe — Italy', 5.6)),
 (r'berlin|german|reich|nazi', ('Europe — Germany', 5.4)), (r'prague|vienna|budapest', ('Europe — central Europe', 5.5)),
 (r'moscow|russia|siberia|soviet', ('Europe/Asia — Russia', 5.9)), (r'\begypt|cairo|pyramid|sphinx|nile', ('Earth — Egypt', 6.2)),
 (r'new york|america|hollywood|los angeles|texas|california|chicago', ('Earth — United States', 6.4)),
 (r'china|japan|tokyo|india|tibet', ('Earth — Asia', 6.5)), (r'antarctic|arctic|polar', ('Earth — polar region', 6.9)),
 (r'london|baker street|soho|thames|westminster|shoreditch|totter', ('Greater London', 1.4)),
 (r'sussex|surrey|kent\b|essex|brighton|hampshire', ('Home Counties', 2.55)), (r'scotland|edinburgh|glasgow|highland', ('Scotland', 4.6)),
 (r'ireland|dublin|wales|cardiff|swansea', ('UK — Wales/Ireland', 4.4)), (r'cornwall|devon|yorkshire|lancashire|cumbria|norfolk|oxford|cambridge', ('England — regional', 3.5)),
 (r'gallifrey|time lord|citadel|panopticon|rassilon', ('Gallifrey', 13.5)),
 (r'time vortex|dimension|void|limbo|pocket universe|e-space|mindscape|dreamscape', ('Other dimension / vortex', -2.8)),
 (r'cyberm|dalek|sontaran|zygon|ood\b|ice\b|planet|galaxy|empire|alien|space station|starship|colony|asteroid|nebula|skaro|mondas|telos|androzani|trenzalore|karn', ('Alien world / space (unnamed)', 12.5)),
]
def kw(t):
    for pat, v in LOC:
        if re.search(pat, t, re.I): return v
    return None
def load_existing(fn):
    if not fn: return [], 0, 0
    d = json.load(open('data/' + fn, encoding='utf-8')); b = d['beats']
    titles = set(norm(re.sub(r'\s*\(.*', '', x['title'])) for x in b) | set(norm(x['title']) for x in b)
    ys = [x['y'] for x in b if isinstance(x.get('y'), (int, float))]
    yrs = [x['year'] for x in b if x.get('category') == 'tv' and isinstance(x.get('year'), (int, float))] or [x['year'] for x in b if isinstance(x.get('year'), (int, float))]
    return titles, (statistics.median(ys) if ys else 12.5), (statistics.median(yrs) if yrs else 2000.0)
H = ['doctor', 'source_id', 'title', 'medium', 'collection', 'location', 'y', 'year', 'yearLabel', 'transit', 'location_basis', 'date_basis', 'transit_basis', 'confidence', 'flags', 'specific']
summary = []
for key, (fn, lab, alab) in DOCS.items():
    titles, ymed, yrmed = load_existing(fn)
    rows = []; skipped = 0; seen = set()
    def add(sid, title, medium, coll, pubtxt=''):
        global skipped
        n = norm(title)
        if not n or n in seen: return
        seen.add(n)
        if n in titles: 
            summary_skip.append(1); return
        k = kw(title + ' ' + coll)
        if k: loc, y = k; spec = 'title keyword'; lb = 'title or collection keyword'
        else: loc, y = 'Unnamed location (Doctor\'s typical placement)', round(ymed, 2); spec = 'default'; lb = 'default: median y of this Doctor\'s existing beats; no setting information held'
        m = re.search(r'(19|20)\d\d', pubtxt)
        yr = float(yrmed); yl = '~%d CE (Doctor\'s typical TV-era year; labelled proxy)' % int(yrmed); db = 'default: median year of this Doctor\'s existing TV beats; no story date found'
        rows.append(dict(doctor=key, source_id=sid, title=title, medium=medium, collection=coll, location=loc, y=y, year=round(yr, 2), yearLabel=yl, transit='vortex',
                         location_basis=lb, date_basis=db, transit_basis='default: single beat, TARDIS (owner heuristic, guide 8.6)', confidence='low' if spec == 'default' else 'low-medium',
                         flags='year-placeholder', specific=spec))
    summary_skip = []
    for r in P:
        if r['doctor'] in lab: add(r['record ID'], r['story title'], 'prose', r['source title'], r.get('publication date', ''))
    for r in C:
        if r['Doctor'] in lab: add(r['record_id'], r['story title'], 'comics', r['publisher'])
    for r in G:
        if r['doctor'] in lab: add(r['record ID'], r['story title'], 'games', r['medium'])
    for i, r in enumerate(A):
        if r['Doctor'] in alab: add('row%d' % (i + 2), r['story title'], 'audio', r['boxset or collection title'])
    with open(OUT + 'doctor_%s_first_pass_v1.csv' % key, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=H); w.writeheader(); w.writerows(rows)
    c = collections.Counter(x['specific'] for x in rows)
    summary.append((key, len(rows), c['title keyword'], c['default'], len(summary_skip)))
with open(OUT + 'summary_v1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['doctor', 'new_rows', 'title_keyword', 'default', 'skipped_title_match_existing_beat']); w.writerows(summary)
for s in summary: print(s)
print(sum(s[1] for s in summary))
