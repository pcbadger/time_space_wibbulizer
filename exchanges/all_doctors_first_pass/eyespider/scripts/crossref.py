import csv,glob,re,json,collections,unicodedata
AF='/home/claude/af_wt'
W='/home/claude/eyespider_work'
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t).strip()
    t=re.sub(r'^(the|a|an) ','',t)
    return re.sub(r' ','',t)
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
code2doc={'%02d'%(i+1):ORD[i]+' Doctor' for i in range(15)}; code2doc.update({'FD':'Fugitive Doctor','WD':'War Doctor'})
ord2doc={str(i+1)+s:ORD[i]+' Doctor' for i,s in enumerate(['st','nd','rd']+['th']*12)}
# ---- media vocab
MY_COMPAT={'TV':{'TV'},'Minisode':{'TV','Video'},'Webcast':{'Video'},'Home video':{'Video'},'Feature':{'Video','Other'},
 'Theatrical film':{'Video'},'Novel':{'Novel','TV'},'Short story':{'Short story'},'Prose':{'Novel','Short story'},'Audio':{'Audio'},
 'Comic':{'Comic'},'Video game':{'Interactive'},'Game':{'Interactive'},'Video Game':{'Interactive'},'Stage play':{'Live'},
 'Reference book':{'Other'},'Illustration':{'Other'},'Poem':{'Other'},'Exhibit':{'Other'},'Untelevised':{'TV','Video','Audio','Novel','Short story','Comic','Interactive','Live','Other'}}
ES_MEDIA={'TV episodes':'TV','Novels':'Novel','Comic strips':'Comic','Short stories':'Short story','Audio adventures':'Audio',
 'Interactive material':'Interactive','Live performances':'Live','Additional video':'Video','Oddities':'Other'}
# ---- MY DATA
mine=collections.OrderedDict()   # (nk, doctor, medium) -> dict(title, origins)
def add(title,doc,med,origin):
    if not title or not doc or not med: return
    k=(nk(title),doc,med)
    if k not in mine: mine[k]={'title':title,'origins':set()}
    mine[k]['origins'].add(origin)
A=list(csv.DictReader(open(AF+'/input_data/doctor_appearances_all.csv',encoding='utf-8-sig')))
fine=collections.defaultdict(set)    # (nk,doc) -> fine media from appearances list
for a in A:
    m=a['Medium'].replace('NOTVALID ','')
    add(a['Title'],a['Doctor'],m,'appearance list'); fine[(nk(a['Title']),a['Doctor'])].add(m)
def prose_or_fine(t,doc,coarse_compat_fine):
    f=[m for m in fine.get((nk(t),doc),()) if m in coarse_compat_fine]
    return f
latest={}
for f in glob.glob(AF+'/exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)',f); k=m.group(1); v=int(m.group(2))
    if k not in latest or v>latest[k][0]: latest[k]=(v,f)
FP={'audio':{'Audio'},'comics':{'Comic'},'prose':{'Novel','Short story'},'games':{'Video game','Game','Video Game'},'webcast':{'Webcast'},'TV':{'TV'}}
for code,(v,f) in latest.items():
    for r in csv.DictReader(open(f,encoding='utf-8')):
        doc=code2doc.get(r['doctor'].zfill(2) if r['doctor'].isdigit() else r['doctor'])
        if not doc: continue
        comp=FP.get(r['medium'],set())
        got=prose_or_fine(r['title'],doc,comp)
        if got: 
            for m in got: add(r['title'],doc,m,'first-pass CSV')
        else:
            med={'audio':'Audio','comics':'Comic','prose':'Prose','games':'Video game','webcast':'Webcast','TV':'TV'}.get(r['medium'])
            add(r['title'],doc,med,'first-pass CSV')
JC={'novel':{'Novel','Short story'},'short':{'Short story'},'comic':{'Comic'},'audio':{'Audio'},'tv':{'TV','Minisode'},'game':{'Video game','Game','Video Game'},'stage':{'Stage play'}}
def jdoc(s):
    m=re.match(r'(\d+(?:st|nd|rd|th)) Doctor$',s)
    if m: return ord2doc.get(m.group(1))
    return {'War Doctor':'War Doctor','Fugitive Doctor':'Fugitive Doctor'}.get(s)
for f in sorted(glob.glob(AF+'/data/doctor_*.json')):
    for b in json.load(open(f))['beats']:
        doc=jdoc(b['doctor']); cat=b.get('category')
        if not doc or cat not in JC: continue
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',b['title']).strip()
        got=prose_or_fine(t,doc,JC[cat])
        if got:
            for m in got: add(t,doc,m,'app JSON')
        else:
            add(t,doc,{'novel':'Prose','short':'Short story','comic':'Comic','audio':'Audio','tv':'TV','game':'Video game','stage':'Stage play'}[cat],'app JSON')
print('my records',len(mine))
# ---- EYESPIDER
E=list(csv.DictReader(open('/home/claude/eyespider_work/eyespider_complete_adventures_with_story_title.csv',encoding='utf-8-sig')))
es=collections.defaultdict(list)   # nk -> list of (doctor, media, title)
for r in E:
    med=ES_MEDIA.get(r['source'])
    if not med or not r['title']: continue
    doc=r['doctor']
    keys={nk(r['story_title'])} if False else set()
    st=r['story_title'] if 'story_title' in r else r['title']
    keys.add(nk(st))
    if st==r['title']:
        for p in r['title'].split(' / '): keys.add(nk(p))
    for k in keys:
        if k and (doc,med,st) not in es[k]: es[k].append((doc,med,st))
print('eyespider keys',len(es))
# ---- footnote appearances: "Appearance/Flashback of the Nth Doctor in <story>" rows give that Doctor the main story's media
ORDW={w.lower():w+' Doctor' for w in ORD}; ORDW['war']='War Doctor'; ORDW['fugitive']='Fugitive Doctor'
anch={}
for r in E:
    if r['source'].startswith('Unseen') or not r['anchor_id']: continue
    for a in r['anchor_id'].split(): anch.setdefault(a,r)
FN_RE=re.compile(r'^(?:Appearances?|Flashbacks?|Interludes?|Cameos?)(?: and \w+)? of (?:the )?(\w+) Doctor',re.I)
fn_n=fn_ok=0; fn_bad=[]
for r in E:
    if not r['source'].startswith('Unseen'): continue
    m=FN_RE.match(r['notes'])
    if not m or m.group(1).lower() not in ORDW: continue
    fn_n+=1; doc=ORDW[m.group(1).lower()]
    links=[x for x in r['Linked story'].split('; ') if x]
    if not links: fn_bad.append(r['notes'][:80]); continue
    lt,lu=re.match(r'(.*?)\s*<(.*)>$',links[0]).groups()
    tgt=anch.get(lu.split('#')[-1]) if '#' in lu else None
    if not tgt:
        tgt=next((x for x in E if not x['source'].startswith('Unseen') and nk(x['story_title'])==nk(lt)),None)
    if not tgt: fn_bad.append(r['notes'][:80]); continue
    med=ES_MEDIA.get(tgt['source']); 
    if not med: fn_bad.append(r['notes'][:80]); continue
    fn_ok+=1
    keys={nk(lt),nk(tgt['story_title'])}
    if tgt['story_title']==tgt['title']: keys|={nk(p) for p in tgt['title'].split(' / ')}
    for k in keys:
        if k and (doc,med,tgt['story_title']) not in es[k]: es[k].append((doc,med,tgt['story_title']))
print('footnote appearance rows',fn_n,'resolved',fn_ok,'unresolved',len(fn_bad)); print(fn_bad[:6])


rows=[]; notin=0; ok_story=0
by=collections.defaultdict(list)
for (k,doc,med),v in mine.items(): by[k].append((doc,med,v['title']))
def order(ds): return sorted(ds,key=lambda d:(ORD.index(d.split()[0]) if d.split()[0] in ORD else 99,d))
for k,recs in by.items():
    cands=es.get(k)
    if not cands: notin+=1; continue
    cl=collections.defaultdict(list)       # eyespider media (or None) -> my records
    for doc,med,t in recs:
        comp=MY_COMPAT.get(med,{med}); em=[m for m in dict.fromkeys(m for _,m,_ in cands) if m in comp]
        cl[em[0] if em else None].append((doc,med,t))
    for em,rs in cl.items():
        Dm=set(r[0] for r in rs); title=rs[0][2]
        if em is not None:
            De=set(d for d,m,_ in cands if m==em)
            if Dm==De: ok_story+=1; continue
            rows.append((title,'doctor','; '.join(order(Dm)),'; '.join(order(De)),'; '.join(dict.fromkeys(r[1] for r in rs)),em,''))
        else:
            De=set(d for d,_,_ in cands)
            typ='media' if Dm&De else 'both'
            rows.append((title,typ,'; '.join(order(Dm)),'; '.join(order(De)),'; '.join(dict.fromkeys(r[1] for r in rs)),'; '.join(dict.fromkeys(m for _,m,_ in cands)),''))
print('stories agreeing',ok_story,'| mismatches',len(rows),'| my titles not in eyespider',notin)
print(collections.Counter(r[1] for r in rows))
import random
rows.sort(key=lambda r:(r[1],r[2],r[0].lower()))
with open(W+'/eyespider_mismatches.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['Story title','mismatch type','your doctor','eyespider doctor','your media','eyespider media'])
    for r in rows: w.writerow(r[:6])
random.seed(1)
for t in ('doctor','media','both'):
    sub=[r for r in rows if r[1]==t]; print('---',t,len(sub))
    for r in random.sample(sub,min(12,len(sub))): print(r)
