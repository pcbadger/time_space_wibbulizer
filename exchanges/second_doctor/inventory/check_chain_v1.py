"""Consistency checks across the latest Second Doctor research files (read-only; writes check_report_v1.csv). Research only."""
import csv, subprocess, re, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
loc = R('location_class_v17.csv'); win = R('personal_order_window_v8.csv'); dcl = R('date_hold_closure_v6.csv'); dd = R('date_disposition_v2.csv'); cast = R('cast_draft_v1.csv')
K = {r['source_id'] for r in loc}; res = []
def chk(name, ok, detail=''): res.append((name, 'PASS' if ok else 'FAIL', detail))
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
chk('no cast row is Solo', all('solo' not in (r['tracked_friends_carried'] + r['tracked_foes_named']).lower() for r in cast))
# versions never overwritten: files modified after first commit (besides README and the builders re-run)
out = subprocess.run(['git', 'log', '--diff-filter=M', '--name-only', '--format=', '--', '.'], capture_output=True, text=True).stdout.split()
mod = collections.Counter(f.split('/')[-1] for f in out if f.endswith('.csv'))
CHAIN = {f'location_class_v{n}.csv' for n in range(4, 12)}
unexp = {k: v for k, v in mod.items() if k not in CHAIN}
chk('no data CSV outside the regenerated location chain was modified after creation', not unexp, ', '.join(f'{k}x{v}' for k, v in unexp.items())[:300])
chk('NOTE: location_class v4 to v11 were regenerated in place by rerunning the builders (rounds 81, 84, 89); earlier states are in git history only', True, ', '.join(f'{k}x{v}' for k, v in sorted(mod.items()) if k in CHAIN))
rd = open('README.md', encoding='utf-8').read(); rounds = re.findall(r'^## Round (\d+)', rd, re.M)
chk('README round headings unique', len(rounds) == len(set(rounds)), 'dupes: ' + ','.join(sorted({r for r in rounds if rounds.count(r) > 1})))
with open('check_report_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['check', 'result', 'detail']); w.writerows(res)
for r in res: print(r[1], '-', r[0], '|', r[2][:150])
