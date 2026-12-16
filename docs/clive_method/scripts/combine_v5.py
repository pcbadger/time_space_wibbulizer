"""Merge each story's candidate years into disjoint ranges: years closer than the tolerance at the earlier year join one range; range score = sum of member scores. Rank scores, not probabilities."""
import csv
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
rows=[]; n_merged=0
for i in ids:
    c=sorted(comb(parse(T[i]['top5']),parse(P[i]['top5']),0.75)[:5])   # by year
    rng=[]
    for y,s in c:
        if rng and y-rng[-1]['to']<=tol(rng[-1]['to']): rng[-1]['to']=y; rng[-1]['s']+=s; rng[-1]['n']+=1
        else: rng.append({'from':y,'to':y,'s':s,'n':1})
    if len(rng)<len(c): n_merged+=1
    rng.sort(key=lambda r:(-r['s'],r['from']))
    lb=lab(T[i]); top=rng[0]
    rows.append({'storyRef':i,'scope':'story','rankDenominator':'union of saved top-5 lists','residualOutsideTop5':'','reliable':'false','topAnswerConfidence':'',
      'ranges':' '.join(f"{r['from']}-{r['to']}:{r['s']:.2f}" for r in rng),'workingRange':f"{top['from']}-{top['to']}",
      'range_hit_top':int(any(top['from']-tol(top['from'])<=l<=top['to']+tol(top['to']) for l in lb)),
      'range_hit_any':int(any(any(r['from']-tol(r['from'])<=l<=r['to']+tol(r['to']) for l in lb) for r in rng))})
with open('combined_candidates_v1.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),'stories with merged ranges',n_merged,'top range hit',sum(r['range_hit_top'] for r in rows),'any range hit',sum(r['range_hit_any'] for r in rows))
