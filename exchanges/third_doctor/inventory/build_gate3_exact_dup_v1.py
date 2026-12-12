"""Third Doctor gate 3 step 2 (Chas 7641681027): fuzzy_audit_v2 (holds), exact-title adjudication proposals and duplicate-title clusters. Research only; nothing merged; no effective pointers."""
import csv, json, re, collections
R = '../../../'
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\(.*?\)', '', s.lower().replace('&', 'and'))).strip()
beats = {b['id']: b for b in json.load(open(R + 'data/doctor_03.json'))['beats']}
F = list(csv.DictReader(open('fuzzy_audit_v1.csv', encoding='utf-8')))
H = {'CM01-0087': ('HOLD: identity and issue mismatch', 'Baseline COM-3-TVC07 claims #984-988; Paul Scoones checklist (cited by Chas, https://paulscoones.wordpress.com/comic-strip-checklist-1964-1979/) has Rocks from Venus at #970-976, #984 end of Robot and #985-991 Trail of Fire. Source row says #970-976. Not remapped automatically; baseline metadata mismatch flagged'),
     'CM01-0119': ('NO MAPPING (retained); investigate baseline metadata', 'Same checklist lists Secret of the Tower in the Doctor Who Holiday Special 1973; baseline COM-3-TVA19 says TV Action #133-137 with Sarah Jane and Brigadier. Not proof of distinct narrative: possible erroneous baseline metadata. No mapping until resolved'),
     'row1341': ('HOLD: audio identity and baseline metadata', 'Baseline SS-3-SL Still Lives (More Short Trips 1999, Jo); secondary tardis.fandom.com/wiki/Still_Lives_(short_story) (cited by Chas, not read by me) identifies Ian Potter, Zodiac, Liz and Brigadier; eyespider.org.uk/drwho/jp/list.html corroborates anthology. Source row is Still Life, Short Trips Rarities')}
for r in F:
    if r['source_id'] in H: r['audit_decision'], r['evidence_or_reason'] = H[r['source_id']]
with open('fuzzy_audit_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(F[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(F)
S = list(csv.DictReader(open('source_disposition_v2.csv', encoding='utf-8')))
# exact-title adjudication proposals (no pointer assigned)
tcount = collections.Counter(norm(r['story_title']) for r in S)
ex = []
for r in S:
    if r['effective_class'] != 'exact_title_match_unverified_participation': continue
    hits = r['raw_title_hit_beat_ids'].split(';'); bt = [beats[h]['title'] for h in hits]
    dup = tcount[norm(r['story_title'])] > 1
    ex.append(dict(source=r['source'], source_id=r['source_id'], story_title=r['story_title'], raw_title_hit_beat_ids=r['raw_title_hit_beat_ids'], beat_titles='; '.join(bt),
        multiple_beats=len(hits) > 1, duplicate_title_in_source=dup,
        proposal='exact title: identity candidate; edition and participation unverified; hold if duplicate title or multiple beats' if (dup or len(hits) > 1) else 'exact title: identity candidate; edition and participation unverified',
        effective_beat_pointer='', counts_as_approved_coverage='no'))
with open('exact_title_adjudication_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(ex[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(ex)
# duplicate-title clusters across all 330 rows (not merged)
cl = collections.defaultdict(list)
for r in S: cl[norm(r['story_title'])].append(r)
rows = []
for k, v in cl.items():
    if len(v) > 1:
        rows.append(dict(normalised_title=k, count=len(v), rows='; '.join(f"{x['source']}:{x['source_id']}" for x in v), media=';'.join(sorted({x['source'] for x in v})),
            cross_media=len({x['source'] for x in v}) > 1, beat_hits='; '.join(sorted({x['raw_title_hit_beat_ids'] for x in v if x['raw_title_hit_beat_ids']})),
            decision='not merged: same title across rows is not proof of the same work; each source id kept; edition and identity need a page read'))
rows.sort(key=lambda r: (-r['count'], r['normalised_title']))
with open('duplicate_title_clusters_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('exact rows', len(ex), 'with duplicate title or multiple beats', sum(1 for e in ex if e['duplicate_title_in_source'] or e['multiple_beats']))
print('duplicate clusters', len(rows), 'cross-media', sum(1 for r in rows if r['cross_media']), 'rows in clusters', sum(r['count'] for r in rows))
for r in rows[:8]: print(r['count'], r['normalised_title'], r['rows'][:70])
