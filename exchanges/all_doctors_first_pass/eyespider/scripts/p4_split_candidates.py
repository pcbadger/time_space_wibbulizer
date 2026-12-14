# pass 4: stories whose wiki setting or text suggests more beats than the data holds. Proposals only. Run from the repo root with python3 -I.
import sys,os,re,csv,json,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('GL_REPO',os.getcwd())
from p2_wiki import *
import wiki_parse
R=os.environ['GL_REPO']+'/'; D=R+'docs/eyespider_combined_list/'
beats={};fmap={}
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']: beats[x['id']]=x; fmap[x['id']]=os.path.basename(p)
W=load(sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')))
allp=[dict(id=b['id'],file=fmap[b['id']],doctor=b.get('doctor') or b.get('series') or '',title=b['title'],media=b['v2'].get('media',''),pl=0,pd=0,row=b['v2'].get('masterRow','')) for b in beats.values()]
M=match(W,allp); RK={'doctor+title+media':0,'doctor+title':1,'title+media':2}
best={}
for tier,t,ib,cs,b in M:
    if tier=='title': continue
    if b['id'] not in best or RK[tier]<RK[best[b['id']][0]]: best[b['id']]=(tier,t,ib)
# sibling count: beats of the same master row and base title (non-footnote)
grp=collections.defaultdict(list)
for x in beats.values():
    if (x['v2'].get('media') or '').lower().startswith('footnote'): continue
    grp[(x['v2'].get('masterRow'),nk(re.sub(r'\s*\(.*$','',x['title'])))].append(x)
YR=re.compile(r'(?<![\d.])(\d{3,4})(?![\d,])')
def segs(s):
    s=clean(s); parts=[p.strip() for p in re.split(r';|\s+and\s+(?=[A-Z0-9])|\s*/\s*|\s*\|\s*',s) if p.strip()]
    return parts
rows=[];seen=set()
for k,v in grp.items():
    b=v[0]
    if b['id'] not in best: continue
    tier,t,ib=best[b['id']]
    if (t,k) in seen: continue
    seen.add((t,k))
    st=ib.get('setting','')
    if not st: continue
    parts=segs(st); ys=sorted({int(y) for p in parts for y in YR.findall(p) if 100<=int(y)<=9999})
    places=[p for p in parts if not re.fullmatch(r'[\d\s,.\-–cC]+',p)]
    nb=len(v)
    cur=sorted({round(float(x['year'])) for x in v if x.get('year') is not None})
    far=[y for y in ys if all(abs(y-c)>10 for c in cur)] if cur else ys
    reason=[]
    if len(parts)>nb and len(parts)>=2: reason.append('wiki setting has %d segments, data has %d beat(s)'%(len(parts),nb))
    if far and len(ys)>=2: reason.append('wiki years not near any beat year: %s (beat years %s)'%(far[:5],cur[:5]))
    if not reason: continue
    rows.append([b['id'],b['title'][:45],b.get('doctor') or b.get('series') or '',b['v2'].get('media',''),nb,'; '.join(cur and map(str,cur[:4]) or []),clean(st)[:140],' | '.join(reason)[:200],best[b['id']][0],'strong' if (len(parts)>nb and len(ys)>=2 and far) else 'weak'])
rows.sort(key=lambda r:(r[9]!='strong',-r[4]))
with open(D+'split_candidates_v2.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','story','doctor','media','beats now','beat years now','wiki setting','why','match tier','strength']); w.writerows(rows)
print(len(rows),collections.Counter(r[9] for r in rows))
for r in rows[:18]: print(r[0][:14],'|',r[1][:30],'|',r[4],'|',r[5],'|',r[6][:70])
