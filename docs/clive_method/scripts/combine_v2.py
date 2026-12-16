"""Calibrate combined top-answer probability. Target: top answer is a hit under the tolerance. Fit on dev rows only (family-split from extractor test), score on holdout rows only (no scored family in the fit)."""
import csv,json,re,math
import numpy as np
from sklearn.linear_model import LogisticRegression
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
def rows(sel):
    X=[];y=[]
    for i in sel:
        c=comb(parse(T[i]['top5']),parse(P[i]['top5']),0.75); L=lab(T[i])
        p=min(max(c[0][1],1e-3),1-1e-3); X.append([math.log(p/(1-p))]); y.append(int(hit(c[0][0],L)))
    return np.array(X),np.array(y)
dev=[i for i in ids if T[i]['split']=='dev']; ho=[i for i in ids if T[i]['split']!='dev']
Xd,yd=rows(dev); Xh,yh=rows(ho)
m=LogisticRegression(C=1e6).fit(Xd,yd); ph=m.predict_proba(Xh)[:,1]
raw=1/(1+np.exp(-Xh[:,0])); base=yd.mean()
b=lambda p:float(np.mean((p-yh)**2))
bins=[(0,.3),(.3,.5),(.5,.7),(.7,1.01)]
rel=[]
for lo,hi in bins:
    k=(ph>=lo)&(ph<hi); rel.append({'band':f'{lo}-{min(hi,1)}','n':int(k.sum()),'mean_pred':round(float(ph[k].mean()),3) if k.sum() else None,'observed':round(float(yh[k].mean()),3) if k.sum() else None})
r={'target':'top answer hit under tolerance','dev_n':len(yd),'holdout_n':len(yh),'dev_top_rate':round(float(base),3),'holdout_top_rate':round(float(yh.mean()),3),
 'brier_holdout':{'constant_dev_rate':round(b(np.full(len(yh),base)),4),'raw_combined_prob':round(b(raw),4),'calibrated':round(b(ph),4)},
 'slope_intercept_on_dev':[round(float(m.coef_[0][0]),3),round(float(m.intercept_[0]),3)],'reliability_holdout':rel}
json.dump(r,open('combine_v2_summary.json','w'),indent=1);print(json.dumps(r,indent=1))
