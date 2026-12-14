# pass 2: relative dating from the order of stories on recurring UNIT character biography pages (build guide 7.3). Run from the repo root with python3 -I after a build.
import sys,os,re,csv,glob,json,collections,statistics
os.environ.setdefault('GL_REPO',os.getcwd())
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiki_parse as w
from p2_pool import pool,nk
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
PRIV=os.environ.get('GL_PRIVATE_TEXT','/home/claude/private_text_sources/')+'wiki_dumps/'
PAGES=['Alistair Gordon Lethbridge-Stewart','John Benton','Mike Yates','Kate Stewart','Jo Grant']
pg={}
for f in sorted(glob.glob(PRIV+'*.xml')):
    for t,ns,tx in w.pages(f):
        if t in PAGES: pg[t]=tx
A=list(csv.DictReader(open(D+'pass2_assignments_v1.csv'))); allr={(r['beat id'],r['field']):r['owner'] for r in A}
B=collections.defaultdict(list)
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for b in json.load(open(p,encoding='utf-8'))['beats']: B[nk(b['title'])].append(b)
POOLST=('interpolated','inferred','placeholder','matched','existing (lead only)')
def real(b):
    v=b['v2']; st=(v.get('dateStatus') or '').split(':')[0]; l=(b.get('yearLabel') or '').lower()
    return st not in POOLST and 'placeholder' not in l and 'proxy' not in l and not st.startswith(('pass 2 fuzzy',)) and 'provisional' not in l
def pooled(b): return not real(b) and (b['v2'].get('dateStatus','')[:6]!='pass 2' )
rows=list(csv.DictReader(open(D+'pass2_fills_v1.csv',encoding='utf-8')));have={(r['beat id'],r['field']) for r in rows}
new=[];log=[]
for name,tx in pg.items():
    i=tx.find('== Biography'); body=tx[i:] if i>=0 else tx
    seq=[];seen=set()
    for m in re.finditer(r"\[\[([^\]|\[]+?)(?:\|[^\]]*)?\]\]",body):
        t=m.group(1)
        if re.search(r'\((?:TV|audio|comic|novel|short|novelisation|webcast|video|game)[^)]*\)$',t) and t not in seen: seen.add(t);seq.append(t)
    # anchors: first real-dated beat for the title with year 1968-2000
    items=[]
    for t in seq:
        bs=B.get(nk(re.sub(r'\s*\(.*$','',t)),[])
        anc=[b for b in bs if real(b) and 1968<=b['year']<=2000]
        tgt=[b for b in bs if str(b.get('doctor',''))=='3rd Doctor' and pooled(b) and (b['id'],'date') not in have and (b['id'],'date') in allr]
        items.append((t,anc,tgt))
    # monotone anchors only: keep an anchor if it is >= the previous kept anchor
    last=None;kept=[]
    for k,(t,anc,tgt) in enumerate(items):
        if anc:
            y=statistics.median([b['year'] for b in anc])
            if last is None or y>=last: kept.append((k,y));last=y
    for (k1,y1),(k2,y2) in zip(kept,kept[1:]):
        if k2-k1<2 or y2-y1>3: continue
        for k in range(k1+1,k2):
            t,anc,tgt=items[k]
            if anc: continue
            y=round(y1+(y2-y1)*(k-k1)/(k2-k1),2)
            for b in tgt:
                if (b['id'],'date') in have: continue
                if not (y1<y<y2): continue
                have.add((b['id'],'date'))
                note='provisional: relative dating from the order of stories on the wiki biography page of %s (build guide 7.3), between %s (%.2f) and %s (%.2f); ordering only, not a story date; story-level'%(name,items[k1][0],y1,items[k2][0],y2)
                if allr[(b['id'],'date')]=='Chas': note+="; Chas row, filled by Clive from the wiki dump at The Dude's request (14 Dec 2026); Chas to double-check"
                new.append({'beat id':b['id'],'field':'date','location':'','y':'','year':str(y),'yearLabel':'~%d CE (UNIT biography order: %s page, between %s and %s; ordering only)'%(round(y),name,items[k1][0].split(' (')[0],items[k2][0].split(' (')[0]),'source':'fan wiki','listing':t+' (wiki dump, %s page)'%name,'level':'4','locator':'biography page order on %s; %s'%(name,'Tardis-categories dump'),'fuzzy':'no','band basis':'','note':note})
                log.append((b['id'],t[:34],b['year'],y))
print('anchors',{n:0 for n in pg},'new fills',len(new))
for l in log[:40]: print(l)
if '--write' in sys.argv:
    cols=['beat id','field','location','y','year','yearLabel','source','listing','level','locator','fuzzy','band basis','note']
    w2=csv.DictWriter(open(D+'pass2_fills_v1.csv','w',newline='',encoding='utf-8'),cols);w2.writeheader();w2.writerows(rows+new)
