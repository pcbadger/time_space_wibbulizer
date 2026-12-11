"""Fourth Doctor gate 1/2 draft: pin the source inputs and match every Fourth Doctor source row to data/doctor_04.json by exact normalised title only.
Research only: no beats, no dates, no casts asserted. Unmatched does NOT mean missing."""
import csv, json, re, hashlib, collections, os
R = '../../../'
SRC = [('prose', 'input_data/doctor_who_pass60_master.csv', 'record ID', 'doctor', 'story title'),
       ('comics', 'input_data/doctor_who_comics_pass37_master.csv', 'record_id', 'Doctor', 'story title'),
       ('games', 'input_data/doctor_who_games_live_pass11_master.csv', 'record ID', 'doctor', 'story title'),
       ('audio', 'input_data/doctor_who_audio_stories (1).csv', None, 'Doctor', 'story title')]
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\(.*?\)', '', s.lower().replace('&', 'and'))).strip()
d = json.load(open(R + 'data/doctor_04.json')); beats = d['beats'] if isinstance(d, dict) else d
BT = collections.defaultdict(list)
for b in beats: BT[norm(b['title'])].append(b['id'])
manifest = []; rows = []; matched_beats = set()
for media, path, idc, dc, tc in SRC:
    raw = open(R + path, 'rb').read()
    manifest.append(dict(media=media, path=path, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), lines=raw.count(b'\n')))
    for n, r in enumerate(csv.DictReader(open(R + path, encoding='utf-8-sig')), 2):
        lab = r[dc]
        is4 = lab.startswith('4th Doctor') or lab.startswith('Fourth Doctor') or lab.startswith('Dr. Fourth')
        if not is4: continue
        sid = r[idc] if idc else 'row%d' % n
        variant = lab not in ('4th Doctor', 'Fourth Doctor')
        hit = BT.get(norm(r[tc]), [])
        if not variant:
            for h in hit: matched_beats.add(h)
        rows.append(dict(source=media, source_id=sid, csv_row_ordinal=n, doctor_label=lab, story_title=r[tc],
                         label_status='variant label: excluded pending review' if variant else 'exact Fourth Doctor label',
                         raw_title_match='exact title match' if hit else 'unmatched', raw_title_hit_beat_ids=';'.join(hit),
                         effective_eligibility='not eligible: variant label excluded pending review (raw title hit does not count as coverage)' if variant else ('eligible: title match only, not verified participation' if hit else 'eligible: unmatched, needs research'),
                         counts_as_approved_coverage='no'))
def w(name, rs):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rs[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(rs)
w('source_manifest.csv', manifest); w('source_disposition_draft.csv', rows)
orphans = [dict(id=b['id'], title=b['title'], category=b['category'], location=b['location'], yearLabel=b['yearLabel']) for b in beats if b['id'] not in matched_beats]
w('beats_matching_no_source_row.csv', orphans)
print(collections.Counter((r['source'], r['raw_title_match'], r['label_status'][:5]) for r in rows)); print(len(beats), 'beats;', len(orphans), 'match no source row')
print(collections.Counter(r['label_status'] for r in rows))
assert len({(r['source'], r['source_id']) for r in rows}) == len(rows)
