"""Extended names pass: every person and place named in the wiki dumps and story data.
GL_REPO=$PWD python3 -I tools/name_species_extended.py  (private dumps needed; outputs hold names, labels, probabilities, counts only)"""
import sys,glob,re,csv,os,json,collections,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/claude/eyespider_scripts')
import numpy as np, wiki_parse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from scipy.sparse import hstack, csr_matrix
REPO=os.environ.get('GL_REPO','.'); OUT=REPO+'/docs/eyespider_combined_list/'
PAGES={}
for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')):
    for t,ns,tx in wiki_parse.pages(f):
        if ns=='0': PAGES[t]=tx
LOW={t.lower():t for t in PAGES}
def base(n): return re.sub(r'\s*\(.*$','',n.strip()).lower()
def ibox(tx,kind):
    m=re.search(r'\{\{Infobox '+kind+r'[^\n]*\n(.*?)\n\}\}',tx,re.S); d={}
    if m:
        for line in m.group(1).split('\n'):
            mm=re.match(r'\|\s*([^=|]+?)\s*=\s*(.*)$',line)
            if mm: d[mm.group(1).strip().lower()]=mm.group(2).strip()
    return d
TT=re.compile(r'time lord|gallifrey|hybrid|unknown|cyborg|time traveller|part.?human|half',re.I)
def lab_of(s):
    s=s.strip().lower()
    if not s: return None
    if s in('human','humans'): return 'human'
    if TT.search(s) or 'time lord' in s: return 'time traveller/hybrid'
    return 'alien'
# ---- people: every Individual page ----
people={}
for t,tx in PAGES.items():
    if '{{Infobox Individual' not in tx: continue
    ib=ibox(tx,'Individual'); s=wiki_parse.clean(ib.get('species','')).strip().lower()
    cats=[c.lower() for c in wiki_parse.cats(tx)]
    l=lab_of(s) if s else None
    if l is None and 'humans' in cats: l='human'
    people[t]={'label':l,'species':s}
# link target -> person page
def person_page(target):
    t=target.split('|')[0].strip()
    k=LOW.get(t.lower()); return k if k in people else None
# ---- stories: cast/characters sections ----
def sections(tx,names):
    out=[];cur=None
    for l in tx.split('\n'):
        m=re.match(r'^==\s*([^=].*?)\s*==\s*$',l)
        if m: cur=m.group(1).lower() if m.group(1).lower() in names else None; continue
        if cur: out.append((cur,l))
    return out
story={}
LINK=re.compile(r'\[\[([^\]|#]+)(?:\|[^\]]*)?\]\]')
for t,tx in PAGES.items():
    if '{{Infobox Story' not in tx: continue
    ppl=set(); locs=set()
    for sec,l in sections(tx,{'cast','characters','individuals','uncredited cast'}):
        if not l.startswith('*'): continue
        head=l.split(' - ')[0] if sec in('cast','uncredited cast') else l
        for m in LINK.findall(head):
            pp=person_page(m)
            if pp: ppl.add(pp)
    for sec,l in sections(tx,{'locations'}):
        if l.startswith('*'):
            for m in LINK.findall(l): locs.add(m.strip())
    ib=ibox(tx,'Story'); 
    for m in LINK.findall(ib.get('setting','')): locs.add(m.strip())
    story[t]=(ppl,locs)
# ---- person model ----
H=[base(t) for t,d in people.items() if d['label']=='human']; A=[base(t) for t,d in people.items() if d['label']=='alien']
ok=lambda n:n and not re.match(r'^(unidentified|unnamed|unknown|the )',n)
H=sorted({n for n in H if ok(n)}); A=sorted({n for n in A if ok(n)})
def struct(n):
    w=n.split(); return [len(w)>=2,len(w)>=3,"'" in n,'-' in n,bool(re.search(r'\b(dr|doctor|captain|sir|lord|lady|professor|colonel|mr|mrs|miss|general)\b',n)),len(n)/20]
vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(1,4),sublinear_tf=True)
def pf(names,fit=False):
    X=vec.fit_transform(names) if fit else vec.transform(names)
    return hstack([X,csr_matrix(np.array([struct(n) for n in names],float))]).tocsr()
names=H+A; y=np.array([1]*len(H)+[0]*len(A)); X=pf(names,True)
clf=LogisticRegression(C=2,max_iter=2000,class_weight='balanced')
pp=cross_val_predict(clf,X,y,cv=StratifiedKFold(5,shuffle=True,random_state=1),method='predict_proba')[:,1]
print('people model: %d human %d alien labelled names, CV AUC %.3f acc %.3f'%(len(H),len(A),roc_auc_score(y,pp),((pp>.5)==y).mean()))
clf.fit(X,y)
nst=collections.Counter()
for t,(ppl,_) in story.items():
    for p in ppl: nst[p]+=1
rows=[]; unl=0
for t,d in sorted(people.items()):
    b=base(t)
    if not ok(b): continue
    if d['label']: rows.append([t,nst.get(t,0),'wiki species',d['label'],d['species'][:40],'','labelled']); continue
    p=clf.predict_proba(pf([b]))[0,1]; unl+=1
    rows.append([t,nst.get(t,0),'name model','unlabelled','', '%.2f'%p,'human' if p>=.7 else 'alien' if p<=.3 else 'unknown (held)'])
with open(OUT+'name_species_people_all_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['person page','stories listing them','basis','wiki label','wiki species','P(human)','band']); w.writerows(rows)
bands=collections.Counter(r[6] for r in rows if r[2]=='name model'); print('person pages',len(rows),'unlabelled scored',unl,dict(bands))
# ---- story cast summary ----
srows=[]
for t,(ppl,locs) in sorted(story.items()):
    c=collections.Counter(people[p]['label'] or 'unlabelled' for p in ppl)
    srows.append([t,len(ppl),c['human'],c['alien'],c['time traveller/hybrid'],c['unlabelled'],len(locs)])
with open(OUT+'story_cast_species_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['story page','people linked in cast/characters','human','alien','time traveller/hybrid','unlabelled','places linked in locations/setting']); w.writerows(srows)
print('stories',len(srows),'with people',sum(r[1]>0 for r in srows),'with places',sum(r[6]>0 for r in srows))
# ---- places ----
GEN=re.compile(r'^(unknown planet|alien planet|planet( \(.*\))?|planetoid [a-z0-9]+|unnamed.*)$',re.I)
PL=list(csv.DictReader(open(REPO+'/exchanges/all_doctors_first_pass/planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')))
place={}
for r in PL:
    n=r['Planet'].strip(); b=base(n); place.setdefault(b,{'name':n,'type':r['Type'].strip().lower(),'src':'planets list','stories':set()})
    if r['Story']: place[b]['stories'].update(s.strip().lower() for s in r['Story'].split(';') if s.strip())
newp=0
def addp(t,src):
    global newp
    b=base(t)
    if b not in place and not GEN.match(t): place[b]={'name':t,'type':'','src':src,'stories':set()}; newp+=1
for t,tx in PAGES.items():
    if re.search(r'\{\{Infobox (Location|Planet)',tx): addp(re.sub(r'\s*\(.*$','',t),'wiki location page')
for st,(ppl,locs) in story.items():
    for l in locs:
        k=LOW.get(l.lower())
        if k and re.search(r'\{\{Infobox (Location|Planet)',PAGES[k]): addp(re.sub(r'\s*\(.*$','',k),'story locations/setting link')
print('places: list %d, new from wiki %d'%(len(place)-newp,newp))
STOP=set('the of and a in to is was it its on as by with for from that this which were are an be at or has had have their his her they also one into who after'.split())
def desc(b):
    for k in (b,b+' (planet)',b+' (location)'):
        t=LOW.get(k)
        if t:
            tx=PAGES[t]
            body=re.sub(r'\{\{[^{}]*\}\}','',tx); body=body[body.find("'''"):] if "'''" in body else body
            return wiki_parse.clean(body)[:1500].lower()," ".join(re.sub(r'\W+','_',c.lower()) for c in wiki_parse.cats(tx))
    return None
D={b:desc(b) for b in place}
lab=[b for b,p in place.items() if p['type'] in('human','alien') and not GEN.match(p['name'])]
yy=np.array([1 if place[b]['type']=='human' else 0 for b in lab]); have=np.array([D[b] is not None for b in lab])
nv=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4),sublinear_tf=True); Xn=nv.fit_transform(lab)
lv=TfidfVectorizer(stop_words=list(STOP),min_df=3,sublinear_tf=True,token_pattern=r'[a-z]{3,}'); Xl=lv.fit_transform([D[b][0] if D[b] else '' for b in lab])
cv_=TfidfVectorizer(min_df=3,token_pattern=r'[a-z_]{4,}'); Xc=cv_.fit_transform([D[b][1] if D[b] else '' for b in lab])
# story-level cast features for places (from story pages)
sn={t.lower():t for t in story}
def storyfeat(b):
    h=a=0
    for s in place[b]['stories']:
        for cand in (s,s+' (tv story)',s+' (novel)',s+' (audio story)',s+' (comic story)',s+' (short story)',s+' (video game)'):
            if cand in sn:
                c=story[sn[cand]][0]
                for p in c:
                    l=people[p]['label']; h+=l=='human'; a+=l=='alien'
    return [h,a,np.log1p(h)-np.log1p(a)]
def cvauc(X,m):
    p=cross_val_predict(LogisticRegression(C=1,max_iter=3000,class_weight='balanced'),X[m],yy[m],cv=StratifiedKFold(5,shuffle=True,random_state=1),method='predict_proba')[:,1]
    return roc_auc_score(yy[m],p),((p>.5)==yy[m]).mean()
SF=csr_matrix(np.array([storyfeat(b) for b in lab],float))
hasS=np.asarray(SF[:,0].sum(1)).ravel()+np.asarray(SF[:,1].sum(1)).ravel()>0
print('labelled named places %d, with page %d, with a story cast count %d'%(len(lab),have.sum(),hasS.sum()))
for k,(X_,m) in {'description+categories':(hstack([Xl,Xc]).tocsr(),have),'story cast species only':(SF,hasS),'description+categories+story cast':(hstack([Xl,Xc,SF]).tocsr(),have),'description+cats, same rows as story-cast test':(hstack([Xl,Xc]).tocsr(),have&hasS),'+story cast, same rows':(hstack([Xl,Xc,SF]).tocsr(),have&hasS)}.items():
    print('  %-48s n=%d AUC %.3f acc %.3f'%(k,m.sum(),*cvauc(X_,m)))
Xf=hstack([Xn,Xl,Xc]).tocsr()  # story cast tested: no signal (AUC 0.51), not used
mf=LogisticRegression(C=1,max_iter=3000,class_weight='balanced').fit(Xf[have],yy[have])
mn=LogisticRegression(C=1,max_iter=3000,class_weight='balanced').fit(Xn,yy)
cvp=cross_val_predict(LogisticRegression(C=1,max_iter=3000,class_weight='balanced'),Xf[have],yy[have],cv=StratifiedKFold(5,shuffle=True,random_state=2),method='decision_function')
cal=LogisticRegression().fit(cvp.reshape(-1,1),yy[have])
cvn=cross_val_predict(LogisticRegression(C=1,max_iter=3000,class_weight='balanced'),Xn,yy,cv=StratifiedKFold(5,shuffle=True,random_state=2),method='decision_function')
caln=LogisticRegression().fit(cvn.reshape(-1,1),yy)
labset=set(lab); out=[]
for b in sorted(place):
    p=place[b]
    if p['type']=='pocket universe': continue
    if GEN.match(p['name']): pr=0.03; basis='unnamed placeholder: prior only'
    elif D[b] is not None:
        x=hstack([nv.transform([b]),lv.transform([D[b][0]]),cv_.transform([D[b][1]])]).tocsr()
        pr=cal.predict_proba(mf.decision_function(x).reshape(-1,1))[0,1]; basis='name + wiki description + categories'
    else: pr=caln.predict_proba(mn.decision_function(nv.transform([b])).reshape(-1,1))[0,1]; basis='name spelling only (no wiki page): weak'
    band='human' if pr>=.7 else 'alien' if pr<=.3 else 'unknown (held)'
    if basis.startswith('name spelling'): band='unknown (held)'
    out.append([p['name'],p['src'],p['type'] or 'not in list','%.2f'%pr,band,basis,'in-sample, labelled' if b in labset else ''])
with open(OUT+'name_species_places_all_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['place','source','planets list type','P(human)','band','basis','note']); w.writerows(out)
nl=[r for r in out if r[2] in('unknown','not in list')]
print('places to judge (unknown or not in list)',len(nl),collections.Counter(r[4] for r in nl),'| new-from-wiki',sum(r[2]=='not in list' for r in out))
