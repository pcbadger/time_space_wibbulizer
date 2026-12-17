import pickle,re,csv,collections
d=pickle.load(open('/tmp/wikiidx.pkl','rb'))
def n(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\s*\(.*?\)','',s.lower().replace('&','and')))
idx=collections.defaultdict(list)
for k,v in d.items():
    if 'Infobox Story SMW' in v: idx[n(k)].append(v)
def box(v):
    m=re.search(r'\{\{Infobox Story SMW(.*?)\n\}\}',v,re.S)
    out={}
    if m:
        for f,val in re.findall(r'\n\|\s*([a-zA-Z ]+?)\s*=\s*(.*)',m.group(1)): out[f.strip()]=val.strip()
    return out
rows=list(csv.DictReader(open('story_tiers.csv',encoding='utf-8')))
def titles(s): return [t for t in s.split('|')]
cov=collections.Counter(); bymedia=collections.defaultdict(collections.Counter); tot=collections.Counter()
trust=lambda r:r['tier'].split(' ')[0] in ('gold','silver') or r['tier'].startswith('bronze (agree')
writers=collections.Counter(); enemies=collections.Counter(); ranges=collections.Counter()
for r in rows:
    tot[r['media']]+=1
    key=n(r['story'].split('|')[-1])
    pages=idx.get(key) or idx.get(n(r['story'].split('|')[0]))
    if not pages: bymedia[r['media']]['no infobox']+=1; continue
    b=box(pages[0]); bymedia[r['media']]['infobox']+=1
    for f in ('writer','director','producer','range','enemy','prev','next','release date','setting','editor'):
        if b.get(f) and b[f]!='': bymedia[r['media']][f]+=1
    if b.get('writer'):
        for w in re.findall(r'\[\[([^\]|]+)',b['writer']): writers[w]+=1
    if b.get('enemy'):
        for w in re.findall(r'\[\[([^\]|]+)',b['enemy']): enemies[w]+=1
    if b.get('range'):
        for w in re.findall(r'\[\[([^\]|]+)',b['range']): ranges[w]+=1
for m in sorted(tot,key=lambda x:-tot[x]):
    print(m,tot[m],dict(bymedia[m]))
print(writers.most_common(15)); print(enemies.most_common(25)); print(len(ranges),ranges.most_common(12))
print(collections.Counter(r['tier'] for r in rows))
