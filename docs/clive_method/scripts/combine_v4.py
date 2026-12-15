"""Per-story combined candidates (rank scores, not probabilities) for the 122 stories with extractor and prior output.
Counts and years only, weight 0.75 fixed from combine_v1 (dev). Fields follow design 3.21."""
import csv,json
exec(open('scripts/combine_v0.py').read().split("out={}")[0])
rows=[]
for i in ids:
    c=comb(parse(T[i]['top5']),parse(P[i]['top5']),0.75)[:5]
    rows.append({'storyRef':i,'scope':'story','rankDenominator':'union of saved top-5 lists (extractor, prior)','residualOutsideTop5':'',
      'candidates':' '.join(f'{y}:{s:.2f}' for y,s in c),'workingCandidate':c[0][0],'reliable':'false','topAnswerConfidence':'',
      'method':'combine_v4 (extractor_v0 + prior_v1, prior weight 0.75)','hit_top1_label_check':int(hit(c[0][0],lab(T[i]))),'hit_top5_label_check':int(any(hit(y,lab(T[i])) for y,_ in c))})
with open('combined_candidates_v0.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),sum(r['hit_top1_label_check'] for r in rows),sum(r['hit_top5_label_check'] for r in rows))
