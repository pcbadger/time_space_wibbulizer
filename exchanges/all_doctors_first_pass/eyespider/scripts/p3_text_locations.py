# pass 3 (recheck): place names in story texts and wiki settings against each beat's current location. Proposals only, no data writes.
import re,sys,os,glob,json,collections,csv
sys.path.insert(0,'/home/claude/eyespider_scripts'); os.environ.setdefault('GL_REPO','/home/claude/af_wt')
import wiki_parse
from p2_pool import nk,textfiles
R='/home/claude/af_wt/'; D=R+'docs/eyespider_combined_list/'
names=set(r['place'].strip().lower() for r in csv.DictReader(open(D+'gazetteer_v1.csv',encoding='utf-8-sig')))
PT={}
for r in csv.DictReader(open(R+'docs/planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')):
    PT[r['Planet'].strip().lower()]=r['Type']
names|=set(PT)
names={n for n in names if len(n)>=4 and re.fullmatch(r"[a-z' .-]+",n)}
texts=textfiles(); T={}
for n,f in texts: T.setdefault(nk(n),[]).append(f)
# keep only names that are mostly capitalised in the corpus (drops common words)
cap=collections.Counter(); low=collections.Counter(); body={}
for k,fs in T.items():
    if len(fs)!=1: continue
    tx=open(fs[0],encoding='utf-8',errors='replace').read(); body[k]=tx
CAPS=re.compile(r"[A-Z][A-Za-z'\u2019-]+(?:\s+[A-Z][A-Za-z'\u2019-]+){0,3}")
def phr(tx,keep=None):
    c=collections.Counter()
    for m in CAPS.finditer(tx):
        w=m.group(0).replace('\u2019',"'").split()
        for i in range(len(w)):
            for j in range(i+1,min(len(w),i+4)+1):
                p=' '.join(w[i:j]).lower()
                if p in names and (keep is None or p in keep): c[p]+=1
    return c
cap=collections.Counter(); low=collections.Counter()
LOWW=re.compile(r"[a-z][a-z'-]+")
for k,tx in body.items():
    for p,n in phr(tx).items(): cap[p]+=n
    lw=collections.Counter(LOWW.findall(tx))
    for p in names:
        if ' ' not in p and lw.get(p): low[p]+=lw[p]
good={n for n in names if cap[n]>=3*max(low[n],1) or (cap[n]>=1 and low[n]==0)}
def textplaces(tx): return phr(tx,good)
def curplaces(loc): return set(phr(loc,good))
# wiki settings
WS={}
for f in glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml'):
    for t,ns,tx in wiki_parse.pages(f):
        if ns!='0' or '{{Infobox Story' not in tx: continue
        s=wiki_parse.clean(wiki_parse.infobox(tx).get('setting',''))
        if s: WS.setdefault(nk(re.sub(r'\s*\(.*$','',t)),[]).append((t,s))
def stat(s): return (s or '').split(':')[0].strip()
rows=[]; cnt=collections.Counter()
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for b in json.load(open(p,encoding='utf-8'))['beats']:
        v=b['v2']; k=nk(re.sub(r'\s*\(.*$','',b['title'])); st=stat(v.get('locationStatus'))
        pool=st in('inferred','placeholder','matched','existing (lead only)') or 'Unnamed location' in b['location']
        cur=curplaces(b['location']); tp=textplaces(body[k]) if k in body else None
        topp=None;topn=0;share=0;second=0
        if tp:
            mc=tp.most_common(2); topp,topn=mc[0] if mc else (None,0); second=mc[1][1] if len(mc)>1 else 0; tot=sum(tp.values()); share=topn/tot if tot else 0
        ws=WS.get(k,[]); wsl=' | '.join(s for t,s in ws[:2])
        wp=set(); 
        for t,s in ws: wp|=curplaces(s)
        strong=bool(topp) and topn>=4 and topn>=2*max(second,1) and share>=0.4
        if topp is None and not wp: o='NO SOURCE'
        elif cur and ((topp in cur) or (cur&wp)): o='agree'
        elif strong and cur and topp not in cur and not (cur&wp): o='conflict (text place differs from current)'
        elif strong and pool: o='proposal (pool beat, strong text place)'
        elif wp and pool and not cur: o='wiki setting names a place (held; pass 2 handles settings)'
        else: o='HELD (weak)'
        cnt[(o,'pool' if pool else 'not pool')]+=1
        if o!='NO SOURCE': rows.append([b['id'],b['title'],b.get('doctor') or b.get('series') or '',v.get('media',''),'pool' if pool else 'not pool',b['location'][:80],st,topp or '',topn,second,round(share,2),wsl[:90],o])
with open(D+'location_recheck_text_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','title','doctor','media','pool','current location','current status','text top place','mentions','second place mentions','share of place mentions','wiki setting','outcome']); w.writerows(rows)
for k,v in sorted(cnt.items()): print(k,v)
