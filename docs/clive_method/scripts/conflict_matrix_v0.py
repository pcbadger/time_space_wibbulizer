"""Weighted probability matrix for conflicting story dates (proposal, v0).
Input tv_conflict_sources_v0.csv. Output tv_conflict_matrix_v0.csv.
P(year) is proportional to the sum over sources of weight * kernel(distance / tolerance(year)).
Weights are proposed, not tuned. Confidence = share of the best cluster * min(1, independent evidence).
"""
import csv, math, collections
W={'text_stated':1.0,'other_canon':0.8,'other_canon_same_author':0.5,'ahistory_text':0.7,'ahistory_new':0.5,'ahistory_derived':0.2,
   'ahistory_old':0.25,'wiki':0.6,'wiki_circa':0.35,'wiki_local_calendar':0.3,'text_partial':0.3,'data':0.1}
def tol(y):
    y=abs(y)
    if y<=1900: return max(1.0,0.1*abs(y-2000)**0.85/ 3)
    if y<1960: return 5-(y-1900)*4/60
    if y<=2030: return 1.0
    if y<2100: return 1+(y-2030)*4/70
    return 0.1*abs(y-2000)**0.85
def K(d,y): return math.exp(-0.5*(d/tol(y))**2)
rows=collections.defaultdict(list)
for r in csv.DictReader(open('tv_conflict_sources_v0.csv',encoding='utf-8')):
    rows[r['story']].append((r['source'],float(r['year']),r['class']))
out=[]
for s,src in rows.items():
    cands=sorted({y for _,y,_ in src})
    sc={y:sum(W[c]*K(y-yy,y) for _,yy,c in src) for y in cands}
    # cluster years that lie within one tolerance of each other
    cl=[]
    for y in cands:
        if cl and y-cl[-1][-1]<=tol(y): cl[-1].append(y)
        else: cl.append([y])
    csc=[(sum(sc[y] for y in c),c) for c in cl]
    tot=sum(v for v,_ in csc); best=max(csc)
    share=best[0]/tot
    indep=sum(W[c] for _,_,c in src if c!='data')
    conf=share*min(1.0,indep)
    spread=max(cands)-min(cands)
    out.append([s,';'.join(f'{y:g}:{sc[y]/sum(sc.values()):.2f}' for y in cands),f'{min(best[1]):g}-{max(best[1]):g}' if len(best[1])>1 else f'{best[1][0]:g}',f'{share:.2f}',f'{indep:.2f}',f'{conf:.2f}',f'{spread:g}','estimate' if conf>=0.5 else 'Insufficient data. Unable to estimate time period reliably.'])
csv.writer(open('tv_conflict_matrix_v0.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows([['story','probability by candidate year','best cluster','cluster share','independent evidence','confidence','spread (years)','verdict at proposed threshold 0.5']]+out)
for o in out: print(o[0][:26].ljust(26),o[2].ljust(10),'share',o[3],'ev',o[4],'conf',o[5],'|',o[7][:14])
