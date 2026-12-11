"""Gate 4 individual review, pass 1: the 64 existing_beat_title_match rows. Repo-data readback only; no external verification. Research only."""
import csv, json, re, collections
V = list(csv.DictReader(open('participation_classification_v7.csv', encoding='utf-8')))
E = [r for r in V if r['participation_class_v5'] == 'existing_beat_title_match']
assert len(E) == 64
d = json.load(open('../../../data/doctor_02.json')); beats = d['beats'] if isinstance(d, dict) else d
BY = collections.defaultdict(list)
for b in beats: BY[str(b['id'])].append(b)
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\(.*?\)', '', s.lower())).strip()
TITLES = collections.defaultdict(list)
for b in beats: TITLES[norm(b['title'])].append(b['id'])
ptr_count = collections.Counter(r['effective_beat_pointer'] for r in E)
CATOK = {'prose': {'novel', 'untelevised'}, 'comics': {'comic'}, 'games': {'game'}, 'audio': {'untelevised', 'novel', 'tv', 'comic', 'game'}}
rows = []
for r in E:
    p = r['effective_beat_pointer']; ids = [x.strip() for x in p.split(';') if x.strip()]
    bs = [x for i in ids for x in BY.get(i, [])]
    assert len(bs) == len(ids) and ids, (r['source_id'], p, len(bs))
    b = dict(bs[0])
    if len(bs) > 1:
        for k in ('title', 'category', 'location', 'yearLabel', 'transit', 'companions', 'note'):
            b[k] = ' || '.join(str(x[k]) for x in bs)
        b['flags'] = [f for x in bs for f in x.get('flags', [])]; b['year'] = bs[0]['year']
    t_src = norm(r['story_title']); t_beat = norm(bs[0]['title'])
    ident = 'exact normalized title' if t_src == t_beat else 'title differs after normalization'
    flags = []
    if ident != 'exact normalized title': flags.append('title wording differs: confirm identity')
    if ptr_count[p] > 1 and len(ids) == 1: flags.append('one beat is the target of %d source IDs: check duplicate or collision' % ptr_count[p])
    if len(ids) == 1 and len(TITLES[t_beat]) > 1: flags.append('beat title shared by %d beats: multi-beat scene coverage to check' % len(TITLES[t_beat]))
    if len(bs) > 1: flags.append('pointer covers %d beats (%s): multi-beat scene coverage; confirm each' % (len(bs), p))
    if any(x['category'] not in CATOK[r['media']] for x in bs): flags.append('beat category %s unusual for a %s source' % (b['category'], r['media']))
    if not str(b.get('transit', '')).strip(): flags.append('beat has blank transit')
    if not str(b.get('location', '')).strip() or not b.get('year') and b.get('year') != 0: flags.append('beat lacks location or year')
    bf = [str(f) for f in b.get('flags', []) if str(f) not in ('novel', 'echo')]
    if bf: flags.append('beat flags: ' + ','.join(bf) + ' (existing repo flag; check meaning)')
    disp = ('existing_beat_title_match retained; story identity by title only; individual Second Doctor participation recorded as the beat '
            'carries it, not independently verified; no verified-visit claim')
    if any('differs' in f or 'collision' in f or 'category' in f for f in flags): disp = 'title match HELD for adjudication (see flags); no participation claim'
    rows.append(dict(source_id=r['source_id'], media=r['media'], source_title=r['story_title'], raw_beat_pointer=r['raw_beat_pointer_v1'], effective_beat_pointer=p,
                     beat_title=b['title'], beat_category=b['category'], beat_location=b['location'], beat_year_label=b['yearLabel'], beat_transit=b['transit'],
                     beat_companions=b['companions'], beat_note=b['note'], title_identity=ident, review_flags='; '.join(flags),
                     individual_disposition=disp, evidence_scope='repo beat data and title only; not a source-page read; not a verified visit'))
with open('title_match_review_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
assert len({r['source_id'] for r in rows}) == 64
print(collections.Counter(r['title_identity'] for r in rows)); print(sum(1 for r in rows if r['review_flags']), 'rows with flags')
print(collections.Counter(r['individual_disposition'][:30] for r in rows))
for r in rows:
    if r['review_flags']: print(r['source_id'], '|', r['source_title'], '->', r['beat_title'], '|', r['review_flags'][:150])
