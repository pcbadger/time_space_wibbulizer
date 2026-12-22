"""Earth place name -> region band (proposal only). GL_REPO=$PWD python3 -I tools/earth_region_scores.py"""
import csv,re,os,json,glob,collections,warnings
warnings.filterwarnings('ignore')
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from scipy.sparse import hstack, csr_matrix
REPO=os.environ.get('GL_REPO','.'); OUT=REPO+'/docs/eyespider_combined_list/'
CL={'1':'England','2':'England','3':'England','4':'UK and Ireland','5':'Europe','6':'Rest of Earth'}
G=[(r['place'].lower(),CL[r['band']]) for r in csv.DictReader(open(OUT+'gazetteer_v1.csv')) if r['band'] in CL]
# small hand lexicon (general geography; each word is a strong regional cue)
LEX={'England':'england english shire ford ham ton bury chester minster wick worth mouth cester sex thorpe borough bridge field london oxford cambridge surrey kent essex devon cornwall yorkshire lancashire somerset dorset norfolk suffolk sussex hampshire berkshire cumbria northumberland'.split(),
'UK and Ireland':'scotland scottish wales welsh ireland irish glen loch dun inver aber llan ben highland highlands isle edinburgh glasgow cardiff dublin belfast ulster'.split(),
'Europe':'france french paris germany german berlin italy italian rome spain spanish madrid portugal greece athens russia moscow poland prague vienna swiss switzerland netherlands amsterdam belgium sweden norway denmark austria hungary turkey istanbul venice'.split(),
'Rest of Earth':'america american usa york angeles chicago texas california canada mexico brazil peru china chinese japan tokyo india egypt cairo africa african australia sydney asia asian pacific atlantic antarctica arctic ocean sea jungle desert amazon'.split()}
def toks(n): return re.findall(r'[a-z]+',n.lower())
def lexf(n):
    t=toks(n); s=n.lower(); f=[]
    for c,w in LEX.items(): f.append(sum(1 for x in t if x in w)+sum(1 for x in w if len(x)<=4 and x in ('shire','ford','ton','bury','wick','worth','mouth','chester') and s.endswith(x)))
    return f
vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4),sublinear_tf=True)
names=[g[0] for g in G]; y=np.array([g[1] for g in G])
X=hstack([vec.fit_transform(names),csr_matrix(np.array([lexf(n) for n in names],float))]).tocsr()
clf=LogisticRegression(C=3,max_iter=3000,class_weight='balanced')
p=cross_val_predict(clf,X,y,cv=StratifiedKFold(4,shuffle=True,random_state=1))
acc=(p==y).mean(); base=max(collections.Counter(y).values())/len(y)
print('gazetteer 4-fold CV: accuracy %.2f (majority baseline %.2f), n=%d'%(acc,base,len(y)))
lexonly=[CL_ for CL_ in []]
# lexicon-only accuracy
def lexpred(n):
    f=lexf(n); return list(LEX)[int(np.argmax(f))] if max(f)>0 else None
hit=[(lexpred(n),c) for n,c in G if lexpred(n)]
print('lexicon fires on %d of %d names, correct %d'%(len(hit),len(G),sum(a==b for a,b in hit)))
clf.fit(X,y)
# apply: distinct Earth place strings in beats with imprecise bands (v2.placeRating unknown, none or low; the legacy locationConfidence label is not read)
seen={}
for f in glob.glob(REPO+'/data/doctor_*.json')+[REPO+'/data/spinoffs.json',REPO+'/data/variants_apocrypha.json']:
    for b in json.load(open(f))['beats']:
        loc=b['location']
        m=re.match(r'^(Earth|England|Greater London|Europe)\s+[—-]\s+(.+)$',loc)
        if not m or (b.get('v2') or {}).get('placeRating') not in('unknown','none','low'): continue
        nm=re.sub(r'\s*\(.*?\)','',m.group(2)).strip()
        seen.setdefault(nm,[]).append((b['id'],m.group(1),b['y']))
rows=[]
for nm,bs in sorted(seen.items()):
    x=hstack([vec.transform([nm.lower()]),csr_matrix(np.array([lexf(nm)],float))]).tocsr()
    pr=clf.predict_proba(x)[0]; i=int(pr.argmax()); lex=lexpred(nm)
    conf='lexicon cue' if lex else 'spelling only (weak)'
    rows.append([nm,len(bs),bs[0][1],clf.classes_[i] if lex else 'held (no lexicon cue)','%.2f'%pr[i],conf,';'.join(b[0] for b in bs[:5])])
with open(OUT+'earth_region_scores_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['place text in beat','beats','current prefix','proposed region','probability','basis','first beat ids']); w.writerows(rows)
print('place strings scored',len(rows),'beats',sum(r[1] for r in rows),collections.Counter(r[3] for r in rows),collections.Counter(r[5] for r in rows))
