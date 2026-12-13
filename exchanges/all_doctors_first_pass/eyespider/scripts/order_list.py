import csv,re,glob,unicodedata,sys
from collections import defaultdict,Counter
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])  # nk, cls
REPO='/home/claude/af_wt/'; D=REPO+'docs/eyespider_combined_list/'
IN=D+'master_story_list_v0.1.0.csv'
R=list(csv.DictReader(open(IN,encoding='utf-8-sig')));keys0=list(R[0].keys())
before=Counter((x['doctor'],x['title'],x['eyespider_seq']) for x in R)
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','War','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth','Fugitive']
SPIN=['Sarah Jane Smith','Torchwood','UNIT','Gallifrey','Bernice Summerfield',"Companions' adventures",'Rose Tyler','Adric','Memory Tardis (Tales of the Tardis)']
def gkey(d):
    if d=='apocrypha': return (3,0,d)
    w=d.split()[0]
    if w in ORD and (d.endswith(' Doctor')): return (0,ORD.index(w),d)
    if d in SPIN: return (1,SPIN.index(d),d)
    return (2,0,d)   # variants (to be revisited)
def keyset(x): return {nk(p) for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; ') if p}
def rng_norm(s): return re.sub(r'[^a-z0-9]','',(s or '').lower())
MON={m:i+1 for i,m in enumerate(['january','february','march','april','may','june','july','august','september','october','november','december'])}
def pdate(s):
    s=(s or '').lower(); y=re.search(r'(1[89]\d\d|20\d\d)',s)
    if not y: return None
    m=[v for k,v in MON.items() if k in s]; d=re.search(r'\b(\d{1,2})\b',s)
    return (int(y.group(1)),m[0] if m else 6,int(d.group(1)) if d and m else 15)
# appearances page
AP=defaultdict(list)
for a in csv.DictReader(open(D+'doctor_appearances_all_v4.csv',encoding='utf-8-sig')):
    AP[a['Doctor']].append((nk(a['Title']),a['Series'],pdate(a['Release date']),a['Medium'],a['Title']))
# first-pass collections
FP={}
latest={}
for f in glob.glob(REPO+'exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+?)_first_pass_v(\d+)\.csv',f)
    if m and (m.group(1) not in latest or int(m.group(2))>latest[m.group(1)][0]): latest[m.group(1)]=(int(m.group(2)),f)
for k,(v,f) in latest.items():
    for r in csv.DictReader(open(f,encoding='utf-8-sig')): FP[r['source_id']]=r['collection']
# biography pages
BIO={}
pat=re.compile(r'\[([A-Z]{2,}(?: [A-Z]+)?)\]\(https://tardis\.fandom\.com/wiki/[A-Za-z_]+\)\s*:|\[\*([^\]]+?)\*\]\((https://tardis\.fandom\.com/wiki/[^)]+)\)')
TAG={'TV':'tv','PROSE':'prose','AUDIO':'audio','COMIC':'comic','GAME':'game','WC':'tv','HOMEVID':'tv','STAGE':'live'}
for w in ORD[:16]:
    p=REPO+'input_data/markdown/%s Doctor Biography.md'%w
    try: s=open(p,encoding='utf-8').read()
    except: continue
    media=None;items=[]
    for m in pat.finditer(s):
        if m.group(1): media=TAG.get(m.group(1),'other')
        else: items.append((media,nk(m.group(2))))
    BIO[w+' Doctor']=items
for x in R:
    if x['doctor']=='First Doctor' and re.match(r'Dr Who and the Daleks( —|$)',x['title']):
        x['media']='Comic'; x['notes']=(x['notes']+'; ' if x['notes'] else '')+'the Cadet sweet cigarette cards (eyespider Oddities row and our Cards 1-25 and 26-50 rows are the same item), media Comic (The Dude, 20:41)'
groups=defaultdict(list)
for x in R: groups[x['doctor']].append(x)
stats=Counter()
for x in R:
    x['_keys']=keyset(x)
    try: x['_seq']=float(x['eyespider_seq'])
    except: x['_seq']=None
for x in R:
    k=x['_keys']; x['_expl']=''; x['_noanchor']=False
    if x['doctor']=='Seventh Doctor' and ('doctorwhothemovie' in k or ('doctorwho' in k and cls(x['media'])=='tv')): x['_expl']='last'
    if x['doctor']=='Eighth Doctor' and 'doctorwhothemovie' in k: x['_expl']='first'
    if x['doctor']=='First Doctor' and 'twiceuponatime' in k: x['_expl']='last'
for d,rows in groups.items():
    for x in rows:
        x['_keys']=keyset(x); x['_pos']=None; x['order_basis']=''; x['order_tags']=''
        x['_range']=''
        try: sq=float(x['eyespider_seq'])
        except: sq=None
        x['_seq']=sq
        fp=[FP[i] for i in re.split(r'[;\s]+',x['first_pass_ids']) if i in FP]
        x['_fprange']=fp[0] if fp else ''
        apm=[a for k in x['_keys'] for a in AP.get(d,[]) if a[0]==k]
        x['_ap']=apm
        x['_date']=apm[0][2] if apm else None
        x['_range']=rng_norm(apm[0][1] if apm else (x['_fprange'] or x['eyespider_publication']))
    anch=defaultdict(list)
    for x in rows:
        if x['_expl']:
            x['_pos']=1e5+len(x['title'])+(0.5 if cls(x['media'])=='tv' else 0) if x['_expl']=='last' else -1-len(x['title'])*1e-3
            x['order_basis']='explicit placement: %s story of this Doctor (The Dude 20:25)'%x['_expl']
        elif x['_seq'] is not None:
            x['_pos']=x['_seq']; x['order_basis']='eyespider sequence'; stats['eyespider']+=1
            if x['_seq'] is not None and not x['_expl']:
                for k in x['_keys']: anch[k].append(x)
    bump=Counter()
    cards=[y for y in rows if d=='First Doctor' and re.match(r'Dr Who and the Daleks( —|$)',y['title'])]
    base=[y for y in cards if y['_seq'] is not None]
    if base:
        for y in cards:
            if y['_seq'] is None:
                bump[base[0]['_seq']]+=1; y['_pos']=base[0]['_seq']+0.0001*bump[base[0]['_seq']]
                y['order_basis']='linked to the eyespider cigarette-card row (The Dude 20:41)'
    todo=[x for x in rows if x['_pos'] is None and not x['_expl']]
    for x in todo:   # steps 1-2: eyespider same Doctor
        hit=[(a,k) for k in x['_keys'] for a in anch.get(k,[])]
        ex=[a for a,k in hit if a['media']==x['media']]
        if ex or hit:
            a=(ex or [h[0] for h in hit])[0]; bump[a['_seq']]+=1
            x['_pos']=a['_seq']+0.0001*bump[a['_seq']]
            x['order_basis']='eyespider Doctor+title+media' if ex else 'eyespider Doctor+title (beside %s)'%a['title'][:40]; stats[x['order_basis'][:28]]+=1
    todo=[x for x in rows if x['_pos'] is None and not x['_expl']]
    for x in todo:   # steps 3-4: other Doctors, note only
        oth=[g for g,rs in groups.items() if g!=d and any(y['_seq'] is not None and y['_keys']&x['_keys'] for y in rs)]
        x['_other']=oth[:3]
    B=BIO.get(d,[])
    for x in todo:
        if x['_pos'] is not None: continue
        idx=None;how=''
        for want in ('exact','any'):
            for i,(m,k) in enumerate(B):
                if k in x['_keys'] and (want=='any' or m==cls(x['media'])): idx=i;how='title+media' if want=='exact' else 'title';break
            if idx is not None: break
        if idx is not None:
            ref=None
            for j in range(idx-1,-1,-1):
                if B[j][1] in anch and any(True for _ in anch[B[j][1]]): ref=min(a['_seq'] for a in anch[B[j][1]]);break
            x['_pos']=(ref or 0)+0.1+idx*1e-5
            x['order_basis']='biography page (%s)'%how; stats['bio '+how]+=1
    # remaining: placeholder-chronology
    rest=[x for x in rows if x['_pos'] is None and not x['_expl']]
    for x in rest: x['order_tags']='placeholder-chronology'
    rest.sort(key=lambda x:(x['_date'] or (9999,1,1),x['title'].lower()))
    cnt=0
    def placed(): return [y for y in rows if y['_pos'] is not None and not y['_expl']]
    for x in rest:
        P=placed(); cnt+=1; done=False
        if x['_ap'] and x['_date']:
            exact=[a for a in x['_ap'] if x['_range'] and rng_norm(a[1])==x['_range']]
            how='title, range' if exact else 'title'
            dated=[y for y in P if y['_date'] and y['_date']<=x['_date']]
            if dated:
                best=max(dated,key=lambda y:(y['_date'],y['_range']==x['_range'],y['_pos']))
                x['_pos']=best['_pos']+0.3+1e-4*cnt
                x['order_basis']='release order after "%s" (appearances page, %s)'%(best['title'][:40],how)
            else:
                pm=[y for y in P if y['_date']]
                x['_pos']=(min(y['_pos'] for y in pm) if pm else 0)-0.5+1e-4*cnt
                x['order_basis']='release order, before earliest placed (appearances page, %s)'%how
            stats['appearances '+how]+=1; done=True
        if done: continue
        if x['_range']:
            same=[y for y in P if y['_range']==x['_range']]
            if same:
                best=max(same,key=lambda y:y['_pos']); x['_pos']=best['_pos']+0.3+1e-4*cnt
                x['order_basis']='relative bearing, same range as "%s"'%best['title'][:40]; stats['same range']+=1; continue
        same=[y for y in P if cls(y['media'])==cls(x['media'])]
        if same:
            before_=[y for y in same if y['title'].lower()<=x['title'].lower()]
            best=max(before_,key=lambda y:(y['title'].lower())) if before_ else min(same,key=lambda y:y['title'].lower())
            x['_pos']=best['_pos']+0.3+1e-4*cnt
            x['order_basis']='relative bearing, same media as "%s"'%best['title'][:40]; stats['same media']+=1; continue
        x['_pos']=1e6+cnt; x['order_basis']='alphabetical'; stats['alphabetical']+=1
    for x in rows:
        if x.get('_other') and x['order_basis'].startswith(('biography','release','relative','alphabetical')):
            x['order_tags']=(x['order_tags']+'; ' if x['order_tags'] else '')+'also in eyespider under '+', '.join(x['_other'])
out=[]
for d in sorted(groups,key=gkey):
    rows=sorted(groups[d],key=lambda x:(x['_pos'],x['title'].lower()))
    for i,x in enumerate(rows,1): x['order_group']=d; x['order_position']=i; out.append(x)
keys=keys0+['order_group','order_position','order_basis','order_tags']
after=Counter((x['doctor'],x['title'],x['eyespider_seq']) for x in out)
assert before==after
with open(D+'master_story_list_v0.1.0.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(out)
print(len(out),stats)
print(Counter(x['order_basis'].split(' (')[0].split(' "')[0] for x in out))
print(sum(1 for x in out if x['order_tags'].startswith('placeholder')))
