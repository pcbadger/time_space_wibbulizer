"""Holdout comparators for combine_v1: counts (hits/n), three rankers."""
import csv,json,re
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
ho=[i for i in ids if T[i]['split']!='dev']
def run(mode):
    h1=h5=0
    for i in ho:
        t=parse(T[i]['top5']); p=parse(P[i]['top5']); L=lab(T[i])
        if mode=='extractor_only': c=sorted(t.items(),key=lambda x:(-x[1],x[0]))
        elif mode=='text_on_union': c=comb(t,p,0)
        else: c=comb(t,p,0.75)
        h1+=bool(c) and hit(c[0][0],L); h5+=any(hit(y,L) for y,_ in c[:5])
    return h1,h5
r={m:run(m) for m in ('extractor_only','text_on_union','combined_w075')}; r['n']=len(ho)
json.dump(r,open('combine_v1b_holdout_counts.json','w'));print(r)
