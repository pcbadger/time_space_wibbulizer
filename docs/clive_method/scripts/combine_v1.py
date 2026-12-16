"""Pick prior weight w on the dev part only (extraction_test_v0 split column, family-split), report on holdout once."""
import csv,json,re,sys
sys.path.insert(0,'scripts')
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
def score(sel,w):
    h1=h5=0
    for i in sel:
        c=comb(parse(T[i]['top5']),parse(P[i]['top5']),w); L=lab(T[i])
        h1+=hit(c[0][0],L); h5+=any(hit(y,L) for y,_ in c[:5])
    return h1/len(sel),h5/len(sel)
dev=[i for i in ids if T[i]['split']=='dev']; ho=[i for i in ids if T[i]['split']!='dev']
grid=[0,0.1,0.25,0.5,0.75,1.0,1.5]
d={w:score(dev,w) for w in grid}
best=max(grid,key=lambda w:(d[w][1]+d[w][0],-w))
r={'dev_n':len(dev),'holdout_n':len(ho),'dev':{str(w):[round(x,3) for x in d[w]] for w in grid},'chosen_w_on_dev':best,
   'holdout_at_chosen':[round(x,3) for x in score(ho,best)],'holdout_text_only':[round(x,3) for x in score(ho,0)]}
json.dump(r,open('combine_v1_summary.json','w'),indent=1);print(json.dumps(r,indent=1))
