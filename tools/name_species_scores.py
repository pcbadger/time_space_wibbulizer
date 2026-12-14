"""Human/alien probability for names (proposal data, writes only new CSVs).
Run: GL_REPO=$PWD python3 -I tools/name_species_scores.py
Needs the private wiki dumps; the outputs hold names, probabilities and word weights only (no wiki text)."""
import sys,glob,re,csv,os,json,collections,warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/claude/eyespider_scripts')
import numpy as np
import wiki_parse
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from scipy.sparse import hstack, csr_matrix
REPO=os.environ.get('GL_REPO','.'); OUT=REPO+'/docs/eyespider_combined_list/'
PAGES={}
for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')):
    for t,ns,tx in wiki_parse.pages(f):
        if ns=='0': PAGES[t.lower()]=(t,tx)
def base(n): return re.sub(r'\s*\(.*$','',n.strip()).lower()
TT=re.compile(r'time lord|gallifrey|hybrid|unknown|cyborg|time traveller|human.?time|part.?human|half',re.I)
# ---------------- people ----------------
sp={}
for k,(t,tx) in PAGES.items():
    if '{{Infobox Individual' not in tx: continue
    m=re.search(r'\|\s*species\s*=\s*([^\n|]+)',tx)
    if not m: continue
    s=wiki_parse.clean(m.group(1)).strip().lower(); n=base(t)
    if not n or re.match(r'^(unidentified|unnamed|unknown|the )',n): continue
    sp.setdefault(n,s)
H=[n for n,s in sp.items() if s in('human','humans')]
A=[n for n,s in sp.items() if s and not re.search(r'human|time lord|hybrid|unknown|cyborg|gallifreyan|^\W*$',s)]
def struct(n):
    w=n.split(); return [len(w)>=2,len(w)>=3,"'" in n,'-' in n,bool(re.search(r'\b(dr|doctor|captain|sir|lord|lady|professor|colonel|mr|mrs|miss|general)\b',n)),len(n)/20]
def pfeat(vec,names,fit=False):
    X=vec.fit_transform(names) if fit else vec.transform(names)
    S=csr_matrix(np.array([struct(n) for n in names],float)); return hstack([X,S]).tocsr()
names=H+A; y=np.array([1]*len(H)+[0]*len(A))
vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(1,4),lowercase=True,sublinear_tf=True)
X=pfeat(vec,names,True)
clf=LogisticRegression(C=2,max_iter=2000,class_weight='balanced')
cv=StratifiedKFold(5,shuffle=True,random_state=1)
pp=cross_val_predict(clf,X,y,cv=cv,method='predict_proba')[:,1]
auc_p=roc_auc_score(y,pp); acc_p=((pp>.5)==y).mean()
clf.fit(X,y)
# people to score: cast names in pass2 cast + companions in beats
cast=set()
import glob as _g
for _f in _g.glob(REPO+'/data/doctor_*.json')+[REPO+'/data/spinoffs.json',REPO+'/data/variants_apocrypha.json']:
    for _b in json.load(open(_f))['beats']:
        for _k in ('friends','foes'):
            _v=_b.get(_k)
            if isinstance(_v,str):
                for _n in re.split(r'[;]',_v):
                    _n=_n.strip()
                    if _n: cast.add(_n)
for r in csv.DictReader(open(OUT+'pass2_cast_v1.csv',encoding='utf-8-sig')):
    for c in (r['friends'],r['foes']):
        for n in c.split(';'):
            n=n.strip()
            if n: cast.add(n)
rows=[]
for n in sorted(cast):
    b=base(n)
    if b in sp:
        s=sp[b]; lab='human' if s in('human','humans') else ('time traveller/hybrid' if TT.search(s) or 'time lord' in s else 'alien (%s)'%s[:30])
        rows.append([n,'wiki species',lab,'','labelled']); continue
    p=clf.predict_proba(pfeat(vec,[b]))[0,1]
    band='human' if p>=.7 else ('alien' if p<=.3 else 'unknown (held)')
    rows.append([n,'name model','unlabelled','%.2f'%p,band])
with open(OUT+'name_species_people_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['name','basis','wiki label','P(human)','band']); w.writerows(rows)
sc=[r for r in rows if r[1]=='name model']
print('people: model CV AUC %.3f acc %.3f; cast names %d (labelled %d, scored %d: human %d alien %d held %d)'%(auc_p,acc_p,len(rows),len(rows)-len(sc),len(sc),sum(r[4]=='human' for r in sc),sum(r[4]=='alien' for r in sc),sum(r[4].startswith('unknown') for r in sc)))
# ---------------- places ----------------
PL=list(csv.DictReader(open(REPO+'/exchanges/all_doctors_first_pass/planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')))
GEN=re.compile(r'^(unknown planet|alien planet|planet( \(.*\))?|planetoid [a-z0-9]+|unnamed.*)$',re.I)
place={}
for r in PL:
    n=r['Planet'].strip(); t=r['Type'].strip().lower(); b=base(n)
    place.setdefault(b,{'name':n,'type':t,'gen':bool(GEN.match(n)),'stories':set()})
    if r['Story']: place[b]['stories'].add(r['Story'])
def locbox(tx):
    m=re.search(r'\{\{Infobox (?:Location|Planet)[^\n]*\n(.*?)\n\}\}',tx,re.S); d={}
    if m:
        for line in m.group(1).split('\n'):
            mm=re.match(r'\|\s*([^=|]+?)\s*=\s*(.*)$',line)
            if mm: d[mm.group(1).strip().lower()]=mm.group(2).strip()
    return d
def desc(b):
    for k in (b,b+' (planet)',b+' (location)'):
        if k in PAGES:
            t,tx=PAGES[k]; ib=locbox(tx)
            nat=wiki_parse.clean(ib.get('natives','')).lower()
            body=re.sub(r'\{\{[^{}]*\}\}','',tx); body=body[body.find("'''"):] if "'''" in body else body
            lead=wiki_parse.clean(body)[:1500].lower()
            cats=' '.join(re.sub(r'\W+','_',c.lower()) for c in wiki_parse.cats(tx))
            return lead,nat,cats,wiki_parse.clean(ib.get('type','')).lower()
    return None
D={b:desc(b) for b in place}
lab=[b for b,p in place.items() if p['type'] in('human','alien') and not p['gen']]
print('places: labelled named %d, of which wiki page %d'%(len(lab),sum(D[b] is not None for b in lab)))
# unnamed prior
g=collections.Counter(r['Type'].strip().lower() for r in PL if GEN.match(r['Planet'].strip())); ng=collections.Counter(place[b]['type'] for b in lab)
ph_gen=(g['human']+1)/(g['human']+g['alien']+2); ph_named=(ng['human']+1)/(ng['human']+ng['alien']+2)
print('generic/unnamed entries by type',dict(g),'| P(human | unnamed, labelled)=%.2f vs named %.2f'%(ph_gen,ph_named))
STOP=set('the of and a in to is was it its on as by with for from that this which were are an be at or has had have their his her they also one into who after'.split())
def docs(bs,kind):
    out=[]
    for b in bs:
        d=D[b]
        if d is None: out.append(''); continue
        lead,nat,cats,typ=d
        out.append({'lead':lead,'nat':nat+' '+typ,'cats':cats}[kind] if kind!='all' else lead+' '+nat+' '+cats)
    return out
yy=np.array([1 if place[b]['type']=='human' else 0 for b in lab])
have=np.array([D[b] is not None for b in lab])
def cvauc(X,mask=None,C=1.0):
    m=np.ones(len(lab),bool) if mask is None else mask
    Xm=X[m]; ym=yy[m]
    p=cross_val_predict(LogisticRegression(C=C,max_iter=3000,class_weight='balanced'),Xm,ym,cv=StratifiedKFold(5,shuffle=True,random_state=1),method='predict_proba')[:,1]
    return roc_auc_score(ym,p),((p>.5)==ym).mean()
nv=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4),sublinear_tf=True); Xn=nv.fit_transform(lab)
lv=TfidfVectorizer(stop_words=list(STOP),min_df=3,sublinear_tf=True,token_pattern=r'[a-z]{3,}'); Xl=lv.fit_transform(docs(lab,'lead'))
cvv=TfidfVectorizer(min_df=3,token_pattern=r'[a-z_]{4,}'); Xc=cvv.fit_transform(docs(lab,'cats'))
nav=TfidfVectorizer(min_df=2,token_pattern=r'[a-z]{3,}'); Xnat=nav.fit_transform([d if d.strip() else 'none' for d in docs(lab,'nat')])
res={}
res['name spelling only (all labelled)']=cvauc(Xn)
res['description lead text only (pages)']=cvauc(Xl,have)
res['wiki categories only (pages)']=cvauc(Xc,have)
res['description + categories (pages)']=cvauc(hstack([Xl,Xc]).tocsr(),have)
res['natives infobox only (pages)']=cvauc(Xnat,have)
res['name + description + categories (pages)']=cvauc(hstack([Xn,Xl,Xc]).tocsr(),have)
for k,v in res.items(): print('  %-45s AUC %.3f acc %.3f'%(k,*v))
# final place model: name+desc+cats (no natives, as natives nearly restates the label), fit on pages; fallback name-only
Xf=hstack([Xn,Xl,Xc]).tocsr()
mf=LogisticRegression(C=1,max_iter=3000,class_weight='balanced').fit(Xf[have],yy[have])
mn=LogisticRegression(C=1,max_iter=3000,class_weight='balanced').fit(Xn,yy)
# calibration: Platt on CV scores
from sklearn.linear_model import LogisticRegression as LR
cvp=cross_val_predict(LogisticRegression(C=1,max_iter=3000,class_weight='balanced'),Xf[have],yy[have],cv=StratifiedKFold(5,shuffle=True,random_state=2),method='decision_function')
cal=LR().fit(cvp.reshape(-1,1),yy[have])
cvn=cross_val_predict(LogisticRegression(C=1,max_iter=3000,class_weight='balanced'),Xn,yy,cv=StratifiedKFold(5,shuffle=True,random_state=2),method='decision_function')
caln=LR().fit(cvn.reshape(-1,1),yy)
unk=[b for b,p in place.items() if p['type']=='unknown' or (p['type'] in('human','alien') and p['gen'])]
out=[]
for b in sorted(place):
    p=place[b]
    if p['type']=='pocket universe': continue
    isl=b in set(lab)
    if p['gen']:
        pr=ph_gen; basis='unnamed placeholder: prior only'
    else:
        d=D[b]
        if d is not None:
            x=hstack([nv.transform([b]),lv.transform([d[0]]),cvv.transform([d[2]])]).tocsr()
            pr=cal.predict_proba(mf.decision_function(x).reshape(-1,1))[0,1]; basis='name + wiki description + categories'
        else:
            pr=caln.predict_proba(mn.decision_function(nv.transform([b])).reshape(-1,1))[0,1]; basis='name spelling only (no wiki page): weak'
    band='human' if pr>=.7 else ('alien' if pr<=.3 else 'unknown (held)')
    out.append([p['name'],p['type'],'yes' if p['gen'] else 'no','%.2f'%pr,band,basis,('labelled: ' + p['type']) if isl else 'not used for scoring' if p['type'] in('human','alien') else 'unlabelled'])
with open(OUT+'name_species_places_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['place','planets list type','unnamed placeholder','P(human)','band','basis','note (labelled rows show the in-sample score, not a prediction)']); w.writerows(out)
u=[r for r in out if r[1]=='unknown']
print('unknown places scored',len(u),collections.Counter(r[4] for r in u),collections.Counter(r[5] for r in u))
# description terms
ml=LogisticRegression(C=1,max_iter=3000,class_weight='balanced').fit(Xl[have],yy[have])
terms=lv.get_feature_names_out(); cnt=CountVectorizer(vocabulary=terms,binary=True,token_pattern=r'[a-z]{3,}',stop_words=None)
B=cnt.fit_transform(np.array(docs(lab,'lead'))[have]); yh=yy[have]
hc=np.asarray(B[yh==1].sum(0)).ravel(); ac=np.asarray(B[yh==0].sum(0)).ravel()
order=np.argsort(ml.coef_[0])
rows=[]
for i in list(order[:40])+list(order[-40:]):
    rows.append([terms[i],'%.2f'%ml.coef_[0][i],int(hc[i]),int(ac[i]),'human' if ml.coef_[0][i]>0 else 'alien'])
with open(OUT+'place_description_terms_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['term','weight (+ human, - alien)','human pages containing','alien pages containing','leans']); w.writerows(rows[::-1] if False else rows)
print('top human terms',[terms[i] for i in order[-12:][::-1]]); print('top alien terms',[terms[i] for i in order[:12]])
json.dump({'people_auc':auc_p,'people_acc':acc_p,'places':res},open('/tmp/ns_results.json','w'))
