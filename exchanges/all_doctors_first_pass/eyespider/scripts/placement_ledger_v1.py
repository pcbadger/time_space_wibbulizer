"""Facts-only match ledger for the 16 Dec 2026 place ordering (one row per corrected beat). Run from the repo root: python3 -I <this file>.
Reads place_geo_table_v1.csv (approximate coordinates written from memory) and the final data/*.json; writes placement_ledger_v1.csv."""
import csv, glob, json, math, re, hashlib
D = 'docs/eyespider_combined_list/'
G = {r['place key']: r for r in csv.DictReader(open(D + 'place_geo_table_v1.csv', encoding='utf-8'))}
KEYS = sorted(G, key=lambda k: -len(k))
LON, SHO = (51.507, -0.128), (51.526, -0.078)
DMAX = {1: 30.0, 3: 700.0, 4: 1000.0, 5: 4000.0, 6: 20000.0}
def dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d))
def match(loc):
    s = re.sub(r'\[[^\]]*\]', '', loc).lower(); best = None
    for k in KEYS:
        i = s.find(k)
        if i >= 0 and re.search(r'(?<![a-z])' + re.escape(k) + r'(?![a-z])', s) and (best is None or len(k) > len(best[0]) or (len(k) == len(best[0]) and i < best[1])): best = (k, i)
    return best[0] if best else None
def canon(loc):
    loc = re.sub(r'\s*\[[^\]]*\]', '', loc); loc = re.sub(r'\s*\([^)]*\)', '', loc)
    parts = [p.strip() for p in re.split(r'\s+[—–]\s+', loc)]
    if len(parts) > 1 and parts[0].lower() in ('earth', 'england', 'greater london', 'europe', 'united kingdom', 'planet', 'deep space', 'human colony', 'home counties'): parts = parts[1:]
    return parts[0].lower()[:60]
RAT = 'places piled on one position are spread by place'
ids = {r['beat id'] for r in csv.DictReader(open(D + 'beat_corrections_v1.csv', encoding='utf-8-sig')) if RAT in r['reason']}
out = []
for f in sorted(glob.glob('data/*.json')):
    try: bs = json.load(open(f))['beats']
    except Exception: continue
    for b in bs:
        if b['id'] not in ids: continue
        y = float(b['y']); band = int(y // 1); k = match(b['location'])
        if k:
            ref = SHO if band == 1 else LON; d = dist(ref, (float(G[k]['latitude']), float(G[k]['longitude'])))
            out.append([b['id'], b['location'], band, k, G[k]['precision'], G[k]['ambiguous name'], 'Shoreditch' if band == 1 else 'London', round(d, 1), DMAX[band], 'bottom 0.6: 0.05 + 0.55 x min(d, max) / max', b['y']])
        else:
            out.append([b['id'], b['location'], band, '', 'unmatched', '', '', '', '', 'top 0.4: 0.62 + 0.36 x sha1(canonical name); canonical = %s' % canon(b['location']), b['y']])
out.sort(key=lambda r: (r[2], r[10], r[0]))
with open(D + 'placement_ledger_v1.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['beat id', 'location text', 'band', 'matched place key', 'match precision', 'ambiguous name', 'distance from', 'distance km (capped)', 'band distance cap km', 'rule', 'resulting y'])
    w.writerow(['', 'Tie rule: places at the same capped distance share one y; longest place key wins; earliest match in the text wins on equal length.', '', '', '', '', '', '', '', '', ''])
    w.writerows(out)
print(len(out), 'rows')
