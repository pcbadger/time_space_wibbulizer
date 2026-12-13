"""Third Doctor gate 4 step 1 (Chas 7644065896): print/audio crosswalk, episode-specific participation classes for the audio rows read, and a count note.
Research only; proposals; effective pointers stay blank; all attribution holds preserved."""
import csv, re, collections
R = '../../../'
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\(.*?\)', '', s.lower().replace('&', 'and'))).strip()
S = {r['source_id']: r for r in csv.DictReader(open('source_disposition_v2.csv', encoding='utf-8'))}
P = {r['record ID']: r for r in csv.DictReader(open(R + 'input_data/doctor_who_pass60_master.csv', encoding='utf-8-sig'))}
CL = list(csv.DictReader(open('duplicate_title_clusters_v1.csv', encoding='utf-8')))
rows = []
for c in CL:
    ids = [x.strip() for x in c['rows'].split(';')]
    media = [i.split(':')[0] for i in ids]
    if len(set(media)) < 2: continue
    kinds = []
    for i in ids:
        m, sid = i.split(':'); r = S[sid]
        extra = P[sid]['publication family'] + ' / ' + P[sid]['source title'] if m == 'prose' else ''
        kinds.append(f'{i} [{extra}]' if extra else i)
    rows.append(dict(normalised_title=c['normalised_title'], source_rows='; '.join(kinds), media=c['media'],
        pair_type='print Short Trips prose and audio Short Trips' if any('Short Trips' in k for k in kinds) else 'other cross-media same title',
        decision='not merged; print attribution and audio release evaluated separately; effective pointer blank',
        evidence=('Big Finish release 1728 (Chas 7644065896; page read): audio The Switching, Simon Guerrier, Duncan Wisbey, Sept 2017, keywords Third Doctor, Earth, no companion; print Zodiac attribution and the DEC-4 beat labels still to check separately' if c['normalised_title'] == 'the switching' else '')))
rows.append(dict(normalised_title='still life / still lives (near title)', source_rows='prose:P31-0132 [Short Trips collection]; audio:row1341 [Short Trips Rarities]', media='audio;prose', pair_type='near-title (singular vs plural)', decision='held with fuzzy hold (SS-3-SL); not merged', evidence='see fuzzy_audit_v2.csv'))
with open('print_audio_crosswalk_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
# participation classes for the audio_research_v8 entries
V = list(csv.DictReader(open('audio_research_v8.csv', encoding='utf-8')))
HOLD = {'row496': 'attribution hold: page says Fourth Doctor', 'row1320': 'attribution hold: page says Fourth Doctor', 'row1544': 'attribution hold: page says First Doctor', 'row1106': 'attribution hold: page names Sixth Doctor; Third Doctor part not established'}
COMP = {'row484', 'row473', 'row531', 'row544', 'row548', 'row42', 'row1550', 'row1528', 'row1536', 'row469', 'row528', 'row510', 'row495', 'row536', 'row502', 'row489', 'row541', 'row477'}
out = []
for v in V:
    i = v['source_id']; note = (v['notes'] + ' ' + v['companions_on_page']).lower()
    if i in HOLD: cls = HOLD[i]
    elif 'multi-doctor' in note: cls = 'multi-Doctor release: Third Doctor strand only; scene participation unverified'
    elif i.startswith('row') and 33 <= int(i[3:]) <= 62 or i in ('row50', 'row52', 'row53', 'row54', 'row55', 'row56', 'row57', 'row58', 'row59', 'row60', 'row61', 'row62'): cls = 'Third Doctor Adventures release (range title is the Third Doctor); scene participation unverified' if i not in COMP else 'Third Doctor Adventures release; Doctor present in a separate strand from some companions; scene participation unverified'
    elif i in COMP: cls = 'Companion Chronicles or companion-led story: Doctor tagged only in keywords or implied; scene presence not established'
    elif 'keywords' in note: cls = 'Doctor named only in page keywords; scene presence unverified'
    else: cls = 'release-level Third Doctor per page; scene presence unverified'
    out.append(dict(source_id=i, story_title=v['story_title'], participation_class=cls, evidence_scope='release or box page (publisher)', effective_beat_pointer='', counts_as_approved_coverage='no', addendum_entry='yes' if 'addendum' in v['story_title'].lower() else 'no'))
with open('participation_class_audio_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
ids = {o['source_id'] for o in out}
print('crosswalk rows', len(rows), '| audio entries', len(out), 'distinct ids', len(ids), '| addendum entries', sum(1 for o in out if o['addendum_entry'] == 'yes'))
print(dict(collections.Counter(o['participation_class'][:45] for o in out)))
