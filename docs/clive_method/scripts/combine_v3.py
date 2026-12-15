"""Repeated family-grouped CV for the combined text+prior ranker. Weight chosen inside training folds only;
Platt calibration fit on training folds only; scored on held-out fold. Writes a family-to-fold manifest."""
import csv,json,re,math,random,collections
import numpy as np
from sklearn.linear_model import LogisticRegression
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
# families: same union-find as prior_v1
def n(s): return re.sub(r"[^a-z0-9]","",re.sub(r"\s*\(.*?\)","",(s or "").split("|")[-1].lower().replace("&","and")))
rows=list(csv.DictReader(open('story_tiers_v2.csv',encoding='utf-8')))
par={}
def fd(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def un(a,b): par[fd(a)]=fd(b)
for r in rows:
    un("t:"+n(r["title"]),"s:"+r["story_id"])
    for tk in re.split(r"[;|]",r["family"]):
        if tk.strip(): un("t:"+n(r["title"]),"f:"+n(tk)); un("s:"+r["story_id"],"f:"+n(tk))
fam={i:fd("s:"+i) for i in ids}
fams=sorted(set(fam.values())); print('stories',len(ids),'families',len(fams))
GRID=[0,0.25,0.5,0.75,1.0]
cache={}
def cands(i,w):
    k=(i,w)
    if k not in cache: cache[k]=comb(parse(T[i]['top5']),parse(P[i]['top5']),w)
    return cache[k]
def hits(i,w):
    c=cands(i,w); L=lab(T[i]); return int(hit(c[0][0],L)),int(any(hit(y,L) for y,_ in c[:5]))
def logit(i,w):
    p=min(max(cands(i,w)[0][1],1e-3),1-1e-3); return math.log(p/(1-p))
K=5;R=20
pool=collections.defaultdict(list); manifest=[]; chosen=collections.Counter()
for rep in range(R):
    rnd=random.Random(1000+rep); order=fams[:]; rnd.shuffle(order)
    fold_of={f:j%K for j,f in enumerate(order)}
    for i in ids: manifest.append((rep,i,fam[i],fold_of[fam[i]]))
    for k in range(K):
        tr=[i for i in ids if fold_of[fam[i]]!=k]; te=[i for i in ids if fold_of[fam[i]]==k]
        assert not {fam[i] for i in tr}&{fam[i] for i in te}
        sc={w:sum(sum(hits(i,w)) for i in tr) for w in GRID}
        w=max(GRID,key=lambda w:(sc[w],-w)); chosen[w]+=1
        Xt=np.array([[logit(i,w)] for i in tr]); yt=np.array([hits(i,w)[0] for i in tr])
        m=LogisticRegression(C=1e6).fit(Xt,yt)
        for i in te:
            x=logit(i,w); raw=1/(1+math.exp(-x)); cal=float(m.predict_proba([[x]])[0,1])
            h1,h5=hits(i,w); h1t,h5t=hits(i,0)
            pool['y'].append(h1); pool['raw'].append(raw); pool['cal'].append(cal); pool['const'].append(float(yt.mean()))
            pool['h5'].append(h5); pool['h1_w0'].append(h1t); pool['h5_w0'].append(h5t)
y=np.array(pool['y']); b=lambda p:float(np.mean((np.array(p)-y)**2))
cal=np.array(pool['cal']); bins=[(0,.3),(.3,.5),(.5,.7),(.7,1.01)]
rel=[]
for lo,hi in bins:
    s=(cal>=lo)&(cal<hi); rel.append({'band':f'{lo}-{min(hi,1)}','n_story_folds':int(s.sum()),'mean_pred':round(float(cal[s].mean()),3) if s.sum() else None,'observed':round(float(y[s].mean()),3) if s.sum() else None})
res={'stories':len(ids),'families':len(fams),'repeats':R,'folds':K,'weight_chosen_counts':{str(k):v for k,v in sorted(chosen.items())},
 'top_answer_rate_combined':round(float(y.mean()),3),'top5_rate_combined':round(float(np.mean(pool['h5'])),3),
 'top_answer_rate_union_w0':round(float(np.mean(pool['h1_w0'])),3),'top5_rate_union_w0':round(float(np.mean(pool['h5_w0'])),3),
 'brier':{'constant_train_rate':round(b(pool['const']),4),'raw':round(b(pool['raw']),4),'calibrated':round(b(pool['cal']),4)},'reliability_calibrated':rel}
json.dump(res,open('combine_v3_summary.json','w'),indent=1); print(json.dumps(res,indent=1))
with open('combine_v3_family_folds.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['repeat','story_id','family_key','fold']); w.writerows(manifest)
