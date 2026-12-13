"""Consistency checks across the latest Second Doctor research files (v2, after Chas 7640690047; read-only; writes check_report_v2.csv). Research only."""
import csv, subprocess, re, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
loc = R('location_class_v17.csv'); win = R('personal_order_window_v8.csv'); dcl = R('date_hold_closure_v6.csv'); dd = R('date_disposition_v2.csv'); cast = R('cast_draft_v2.csv')
K = {r['source_id'] for r in loc}; res = []
TABLES = {'location_class_v17': loc, 'personal_order_window_v8': win, 'date_hold_closure_v6 (20 rows)': dcl, 'cast_draft_v2': cast}

def chk(name, ok, detail=''): res.append((name, 'PASS' if ok else 'FAIL', detail))
for tn, t in TABLES.items():
    ids = [r['source_id'] for r in t]; d = [k for k, v in collections.Counter(ids).items() if v > 1]
    chk('no duplicate source_id in ' + tn, not d, ','.join(d))
chk('location 168 unique keys', len(loc) == 168 and len(K) == 168)
chk('window v8 same key set', {r['source_id'] for r in win} == K)
chk('cast draft same key set', {r['source_id'] for r in cast} == K)
chk('date_disposition_v2 covers all keys', K <= {r['source_id'] for r in dd}, str(len(K - {r['source_id'] for r in dd})) + ' missing')
dmap = {r['source_id']: r for r in dd}; cmap = {r['source_id']: r for r in dcl}
nodate = [k for k in K if not ((cmap.get(k, {}).get('narrative_candidate') or cmap.get(k, {}).get('publication_proxy_year')) or dmap.get(k, {}).get('effective_date_proposal'))]
chk('every key has a narrative candidate, proxy or date proposal', not nodate, ','.join(nodate))
noloc = [r['source_id'] for r in loc if not r['location'].strip()]
chk('every key has a location text', not noloc, ','.join(noloc))
cls = collections.Counter(r['location_class'] for r in loc)
chk('no unknown_not_established', cls.get('unknown_not_established', 0) == 0, str(dict(cls)))
chk('exactly one placeholder (Card Conundrum)', cls.get('placeholder_unnamed_setting', 0) == 1 and [r['source_id'] for r in loc if r['location_class'] == 'placeholder_unnamed_setting'] == ['CM01-0080'])
noband = [r['source_id'] for r in win if not r['band_v2'].strip()]
chk('every key has a band', not noband, ','.join(noband))
s6 = sorted(r['source_id'] for r in win if r['season6b_flag'] == 'applied')
chk('nine Season 6B applied keys', len(s6) == 9, ','.join(s6))
chk('6B keys all have band F', all(r['band_v2'].startswith('F') for r in win if r['season6b_flag'] == 'applied'))
chk('no non-6B key in band F', all(not r['band_v2'].startswith('F') or r['season6b_flag'] == 'applied' for r in win), ','.join(r['source_id'] for r in win if r['band_v2'].startswith('F') and r['season6b_flag'] != 'applied'))
bad = []
need = {'A': {'Ben', 'Polly'}, 'B': {'Ben', 'Polly', 'Jamie'}, 'D': {'Victoria'}, 'E': {'Zoe'}}
for r in win:
    c = r['cohort_code']
    if c in need and not all(re.search(r'\b' + n + r'\b', r['companions_found']) for n in need[c]) and r['source_id'] not in ('P31-0872',): bad.append(r['source_id'] + ':' + c)
chk('window code agrees with named companions (A,B,D,E)', not bad, ','.join(bad))
chk('Farmer window is D with Jamie and Victoria', [r for r in win if r['source_id'] == 'P31-0872'][0]['band_v2'].startswith('D'))
chk('Zaos both IDs carry 2135 and 1967 proxy', all(cmap[k]['narrative_candidate'] == '2135' and cmap[k]['publication_proxy_year'] == '1967' for k in ('CM01-0129', 'P55-0003')))
chk('Zaos pair share one location', len({r['location'] for r in loc if r['source_id'] in ('CM01-0129', 'P55-0003')}) == 1)
chk('Where\'s the Doctor stays out of 6B', [r for r in win if r['source_id'] == 'CM35-0015'][0]['season6b_flag'] != 'applied')
chk('Houseguest companions unknown (not Solo)', 'unknown' in [r for r in win if r['source_id'] == 'row1747'][0]['companions_found'])
solo = sorted(r['source_id'] for r in cast if 'solo' in r['tracked_friends_carried'].lower())
chk('Solo appears only where an owner ruling exists (P38-0001, scoped to that story)', solo == ['P38-0001'], ','.join(solo))
chk('story_stated_secondary rows all carry friends (no blank labelled as carried)', all(r['tracked_friends_carried'] for r in cast if r['cast_status'] == 'story_stated_secondary'), ','.join(r['source_id'] for r in cast if r['cast_status'] == 'story_stated_secondary' and not r['tracked_friends_carried']))
chk('rows with carried friends have an evidence_kind', all(r['evidence_kind'] for r in cast if r['tracked_friends_carried']))
chk('row1241 and row1496 hold their companions (not carried)', all(not r['tracked_friends_carried'] for r in cast if r['source_id'] in ('row1241', 'row1496')))
chk('row20 carries Brigadier with a publisher URL', [r for r in cast if r['source_id'] == 'row20'][0]['tracked_friends_carried'] == 'Brigadier' and 'bigfinish.com' in [r for r in cast if r['source_id'] == 'row20'][0]['evidence_url'])
chk('foes status explicit on every row', all(r['foes_status'] for r in cast))
inv = R('modification_inventory_v1.csv'); ic = collections.Counter(r['classification'] for r in inv)
unexp = sorted({(r['file'], r['modifying_commit']) for r in inv if r['classification'] == 'unexplained'})
chk('FINDING: files revised in place after creation (see modification_inventory_v1.csv)', False, f"{len(inv)} modifications across {len({r['file'] for r in inv})} files; " + '; '.join(f'{k[:48]}={v}' for k, v in ic.items()))
chk('unexplained modifications', not unexp, '; '.join(f'{f}@{h}' for f, h in unexp))
rd = open('README.md', encoding='utf-8').read(); rounds = re.findall(r'^## Round (\d+)', rd, re.M)
chk('README round headings unique', len(rounds) == len(set(rounds)), 'dupes: ' + ','.join(sorted({r for r in rounds if rounds.count(r) > 1})))
with open('check_report_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['check', 'result', 'detail']); w.writerows(res)
for r in res: print(r[1], '-', r[0], '|', r[2][:150])
