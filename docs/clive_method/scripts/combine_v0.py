"""Combine text-extractor top-5 and prior top-5 by weighted product of experts.
Fixed weights chosen before looking (text 1.0, prior w in a small sensitivity grid); no tuning on labels.
Uses only the saved top-5 strings (facts/counts). Exploratory; nothing enters a date fit."""
import csv, json, math, re, sys, collections
def parse(s):
    d={}
    for m in re.finditer(r'(-?\d+):(\d+)%',s or ''): d[int(m.group(1))]=int(m.group(2))/100
    return d
def tol(y):
    if 1960<=y<=2030: return 1
    if y<1960 and y>=1900: return 1+4*(1960-y)/60
    if 2030<y<=2100: return 1+4*(y-2030)/70
    return 0.1*abs(y-2000)**0.85
def hit(y,lab): return any(abs(y-l)<=tol(l) for l in lab)
T={r['story_id']:r for r in csv.DictReader(open('extraction_test_v0.csv'))}
P={r['story_id']:r for r in csv.DictReader(open('prior_test_v1.csv'))}
ids=[i for i in T if i in P and P[i]['has_features']=='True']
EPS=0.02
def comb(t,p,w):
    ys=set(t)|set(p); sc={y:(t.get(y,EPS)**1.0)*(p.get(y,EPS)**w) for y in ys}
    z=sum(sc.values()); return sorted(((y,v/z) for y,v in sc.items()),key=lambda x:(-x[1],x[0]))
def lab(r): return [int(x) for x in re.split(r'[;,]',r['label_years']) if x.strip()]
out={}
for name,sel in [('all',ids),('hand_confirmed',[i for i in ids if T[i]['hand_confirmed']=='True']),('TV',[i for i in ids if i.startswith('TV|')])]:
    res={}
    for w in (0,0.25,0.5,1.0,'prior_only'):
        h1=h5=0
        for i in sel:
            t=parse(T[i]['top5']); p=parse(P[i]['top5']); L=lab(T[i])
            if w=='prior_only': c=sorted(p.items(),key=lambda x:-x[1])
            else: c=comb(t,p,w)
            h1+=hit(c[0][0],L) if c else 0
            h5+=any(hit(y,L) for y,_ in c[:5])
        res[str(w)]={'n':len(sel),'top1':round(h1/len(sel),3),'top5':round(h5/len(sel),3)}
    out[name]=res
json.dump(out,open('combine_v0_summary.json','w'),indent=1); print(json.dumps(out,indent=1))
