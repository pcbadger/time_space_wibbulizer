#!/usr/bin/env python3
"""Place names: does the text around a name (story texts, including the Target novelisations) say human or alien?
Run from the repo root: GL_REPO=$PWD python3 -I tools/name_species_text_context.py   (needs the private story texts)
Writes docs/eyespider_combined_list/name_species_places_text_v2.csv. Proposals only; nothing here changes any beat or planet type."""
import sys,os,re,csv,collections,json
sys.path.insert(0,'/home/claude/eyespider_scripts'); os.environ.setdefault('GL_REPO',os.getcwd())
from p2_pool import textfiles,nk
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
D=os.environ['GL_REPO']+'/docs/eyespider_combined_list/'
lab={}
for r in csv.DictReader(open(os.environ['GL_REPO']+'/docs/planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')):
    if r['Type'] in('human','alien'): lab[r['Planet'].strip().lower()]=r['Type']
prev={r['place'].strip().lower():r for r in csv.DictReader(open(D+'name_species_places_all_v1.csv',encoding='utf-8-sig'))}
names={n for n in set(lab)|set(prev) if len(n)>=4 and re.fullmatch(r"[a-z' .-]+",n)}
CAPS=re.compile(r"[A-Z][A-Za-z'’-]+(?:\s+[A-Z][A-Za-z'’-]+){0,3}"); TOK=re.compile(r"[A-Za-z']+")
STOP=set('the a an of and to in on at is was were it he she they his her their that this with for as by from be had has have but not or so there then what which who into out up down over under one two'.split())
ctx=collections.defaultdict(list); cnt=collections.Counter(); stories=collections.defaultdict(set)
for n,f in textfiles():
    tx=open(f,encoding='utf-8',errors='ignore').read()
    for m in CAPS.finditer(tx):
        w=m.group(0).replace('’',"'").split()
        for i in range(len(w)):
            for j in range(i+1,min(len(w),i+4)+1):
                p=' '.join(w[i:j]).lower()
                if p in names:
                    cnt[p]+=1; stories[p].add(nk(n))
                    if len(ctx[p])<60:
                        a=tx[max(0,m.start()-80):m.start()]; b=tx[m.end():m.end()+80]
                        ctx[p].append(' '.join(x.lower() for x in TOK.findall(a)[-6:]+TOK.findall(b)[:6] if x.lower() not in STOP and x.lower() not in p.split()))
# a name that is mostly an ordinary word is dropped when it appears far more often lowercase; keep names with 3+ capitalised mentions
X=[p for p in names if cnt[p]>=3]; doc={p:' '.join(ctx[p]) for p in X}
L=[p for p in X if p in lab]; y=np.array([lab[p]=='human' for p in L])
print('places with 3+ mentions:',len(X),'| labelled:',len(L),'human',int(y.sum()),'alien',int((~y).sum()))
vec=TfidfVectorizer(min_df=3,sublinear_tf=True,ngram_range=(1,1)); Xl=vec.fit_transform([doc[p] for p in L])
aucs=[];P=np.zeros(len(L))
for tr,te in StratifiedKFold(5,shuffle=True,random_state=1).split(Xl,y):
    m=LogisticRegression(C=2,max_iter=1000).fit(Xl[tr],y[tr]); P[te]=m.predict_proba(Xl[te])[:,1]
print('text-context 5-fold AUC %.3f accuracy %.0f%%'%(roc_auc_score(y,P),100*np.mean((P>.5)==y)))
# combine with the earlier wiki-description probability where both exist (labelled places, earlier P is cross-validated already)
both=[(i,float(prev[p]['P(human)'])) for i,p in enumerate(L) if p in prev and prev[p]['P(human)'] not in('','nan')]
if both:
    idx=[i for i,_ in both]; pv=np.array([v for _,v in both]); comb=(pv+P[idx])/2
    print('earlier model AUC %.3f | text context %.3f | average %.3f (n=%d)'%(roc_auc_score(y[idx],pv),roc_auc_score(y[idx],P[idx]),roc_auc_score(y[idx],comb),len(idx)))
m=LogisticRegression(C=2,max_iter=1000).fit(Xl,y)
top=sorted(zip(vec.get_feature_names_out(),m.coef_[0]),key=lambda t:t[1])
print('lean alien:',[w for w,_ in top[:15]]); print('lean human:',[w for w,_ in top[-15:]])
U=[p for p in X if p not in lab]; Pu=m.predict_proba(vec.transform([doc[p] for p in U]))[:,1] if U else []
rows=[]
for p in X:
    t=lab.get(p,'not in list'); pt=float(P[L.index(p)]) if p in L else float(Pu[U.index(p)])
    pr=prev.get(p,{}).get('P(human)',''); 
    try: pc=round((float(pr)+pt)/2,2) if pr not in('','nan') else round(pt,2)
    except ValueError: pc=round(pt,2)
    rows.append([p,t,cnt[p],len(stories[p]),round(pt,2),pr,pc])
with open(D+'name_species_places_text_v2.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\r\n'); w.writerow(['place','planets list type','mentions','stories','P(human) from text context','P(human) earlier (description + categories)','P(human) combined']); w.writerows(rows)
print('wrote',len(rows),'places; not in list:',sum(1 for r in rows if r[1]=='not in list'),'; of those combined P>=0.7:',sum(1 for r in rows if r[1]=='not in list' and r[6]>=.7),'<=0.3:',sum(1 for r in rows if r[1]=='not in list' and r[6]<=.3))
