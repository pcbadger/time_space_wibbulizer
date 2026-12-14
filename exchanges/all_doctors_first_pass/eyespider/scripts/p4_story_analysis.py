# pass 4: story-by-story analysis of cast and splits. Run from the repo root with python3 -I. Writes proposal CSVs only (no data writes).
import sys,os,re,csv,json,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('GL_REPO',os.getcwd())
from p2_wiki import *
from p2_cast import CP,side,counts
from p2_pool import textfiles,nk
import wiki_parse
R=os.environ['GL_REPO']+'/'; D=R+'docs/eyespider_combined_list/'
beats={};fmap={}
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']: beats[x['id']]=x; fmap[x['id']]=os.path.basename(p)
def pnames(s):
    out=[]
    for n,ps in CP.items():
        if any(re.search(r'(?<![\w\'’-])'+re.escape(q)+r'(?![\w-])',s) for q in ps): out.append(n)
    return out
prior=collections.Counter()
for x in beats.values():
    s_=' ; '.join(filter(None,[x.get('companions') or '',x.get('friends') or ''])); g=x.get('doctor') or x.get('series') or ''
    for n in pnames(s_): prior[(g,n)]+=1
def srcnames(text,g,own=False):
    out=[]
    for n,ps in CP.items():
        if any(re.search(r'(?<![\w\'’-])'+re.escape(q)+r'(?![\w-])',text) for q in ps):
            if side[n]=='foes' or prior[(g,n)]>=2: out.append(n)
    return out
files=sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')); W=load(files)
allp=[dict(id=b['id'],file=fmap[b['id']],doctor=b.get('doctor') or b.get('series') or '',title=b['title'],media=b['v2'].get('media',''),pl=0,pd=0,row=b['v2'].get('masterRow','')) for b in beats.values()]
M=match(W,allp)
RK={'doctor+title+media':0,'doctor+title':1,'title+media':2}
best={}
for tier,t,ib,cs,b in M:
    if tier=='title': continue
    if b['id'] not in best or RK[tier]<RK[best[b['id']][0]]: best[b['id']]=(tier,t,ib)
# story text names
T={nk(n):f for n,f in textfiles()}; tcache={}
def textnames(title,g):
    k=nk(re.sub(r'\s*\(.*$','',title))
    if k not in T: return None
    f=T[k]
    if f not in tcache: tcache[f]=counts(open(f,encoding='utf-8',errors='ignore').read())
    c=tcache[f]; return [n for n in c if side[n]=='foes' or prior[(g,n)]>=2]
# sibling groups: same master row and same base title
grp=collections.defaultdict(list)
for x in beats.values():
    if (x['v2'].get('media') or '').lower().startswith('footnote'): continue
    grp[(x['v2'].get('masterRow'),nk(re.sub(r'\s*\(.*$','',x['title'])))].append(x)
sib={}
for k,v in grp.items():
    if len(v)>1:
        for x in v: sib[x['id']]=v
rows=[];cnt=collections.Counter();fills=[];adds=[]
for b in beats.values():
    med=b['v2'].get('media') or ''; g=b.get('doctor') or b.get('series') or ''
    if med.lower().startswith('footnote'): continue
    listed=pnames(' ; '.join(filter(None,[b.get('friends') or '',b.get('foes') or ''])))
    wk=None
    if b['id'] in best:
        tier,t,ib=best[b['id']]
        wk=srcnames(clean(ib.get('companions',''))+' ; '+clean(ib.get('featuring',''))+' ; '+clean(ib.get('main character','')),g)+[n for n in srcnames(clean(ib.get('enemy','')),g) if side[n]=='foes']
        wk=list(dict.fromkeys(wk))
    tk=textnames(b['title'],g) if med in('Novel','Prose','Short story','Audio','Comic') else None
    src=set(wk or [])|set(tk or [])
    sibcast=set()
    for s in sib.get(b['id'],[]):
        if s is not b: sibcast|=set(pnames(' ; '.join(filter(None,[s.get('friends') or '',s.get('foes') or '']))))
    if listed:
        if not src and not sibcast: o='listed, no source to check'
        else:
            ok=[n for n in listed if n in src]; 
            o='confirmed (all listed names supported)' if len(ok)==len(listed) and src else 'partly supported' if ok else 'listed names not supported by wiki or text' if src else 'listed, consistent with sibling beat' if set(listed)&sibcast else 'listed, siblings differ'
        miss=[n for n in (wk or []) if n not in listed]
        both=[n for n in miss if n in (tk or [])]   # named by the wiki page AND the story text (8 or more mentions)
        if both: adds.append((b,both))
        rows.append([b['id'],b['title'][:50],g,med,'; '.join(listed),o,'; '.join(miss),'; '.join(sorted(sibcast-set(listed)))[:80],best[b['id']][1] if b['id'] in best else '',best[b['id']][0] if b['id'] in best else ''])
        cnt[o]+=1
        if miss and o.startswith('confirmed'): cnt['  confirmed but wiki names more']+=1
    else:
        if src and (wk or tk):
            o='blank; fill from wiki/text'; fills.append((b,sorted(src),'wiki' if wk else 'text',best.get(b['id'])))
        elif sibcast: o='blank; sibling beat of the same story has cast'; fills.append((b,sorted(sibcast),'sibling',[s_['id'] for s_ in sib.get(b['id'],[]) if s_ is not b and (s_.get('friends') or s_.get('foes'))]))
        else: o='blank; no source (cast stays unknown)'
        cnt[o]+=1
        rows.append([b['id'],b['title'][:50],g,med,'',o,'; '.join(sorted(src or sibcast)),'; '.join(sorted(sibcast))[:80],best[b['id']][1] if b['id'] in best else '',best[b['id']][0] if b['id'] in best else ''])
with open(D+'cast_verify_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','title','doctor','media','cast listed (cast-list names)','outcome','names the wiki/text support but beat lacks (or proposed fill)','sibling beats name','wiki page','match tier']); w.writerows(rows)
print(len(rows),'beats checked'); 
for k,v in sorted(cnt.items(),key=lambda t:-t[1]): print(' ',v,k)
print('additions supported by wiki and text:',len(adds),'beats')
with open(D+'cast_additions_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','title','doctor','friends now','foes now','names to add (wiki and story text both support)','wiki page'])
    for b,both in adds: w.writerow([b['id'],b['title'][:50],b.get('doctor') or b.get('series') or '',b.get('friends') or '',b.get('foes') or '','; '.join(both),best[b['id']][1]])
json.dump([(b['id'],n,s) for b,n,s,_ in fills],open('/tmp/p4_fills.json','w'))
if '--write' in sys.argv:
    P2C=D+'pass2_cast_v1.csv'; cols=['beat id','friends','foes','source','listing','level','locator','note']
    have={r['beat id'] for r in csv.DictReader(open(P2C,encoding='utf-8'))}
    new=[]
    for b,names,kind,info in fills:
        if b['id'] in have or b.get('friends') or b.get('foes'): continue
        fr=[n for n in names if side[n]=='friends']; fo=[n for n in names if side[n]=='foes']
        chas=fmap[b['id']] in ('spinoffs.json','variants_apocrypha.json') or (fmap[b['id']].startswith('doctor_') and int(fmap[b['id']][7:9])>=9)
        tail='; cast of every beat verified at The Dude\'s request (14 Dec 2026 17:06)'+('; Chas row, filled by Clive; Chas to double-check' if chas else '')
        if kind=='wiki':
            tier,t,ib=info; r={'source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'infobox companions/featuring/main character/enemy; %s; match: %s'%(ib.get('_src','?'),tier),'note':'story-level lead from the wiki infobox, not scene-checked'+tail}
        elif kind=='text': r={'source':'story text','listing':b['title'],'level':'3','locator':'name counts (>=8) in the story text','note':'story-level lead from name matches in the text, not scene-checked'+tail}
        else: r={'source':'sibling beat','listing':'same story, beat(s) '+', '.join(info),'level':'3','locator':'cast copied from another beat of the same story (no contradicting information)','note':'duplicated across the beats of one story as before'+tail}
        new.append(dict({'beat id':b['id'],'friends':'; '.join(fr),'foes':'; '.join(fo)},**r))
    rows_=list(csv.DictReader(open(P2C,encoding='utf-8')))+new
    w=csv.DictWriter(open(P2C,'w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(rows_)
    print('wrote',len(new),'cast fills to pass2_cast_v1.csv')
