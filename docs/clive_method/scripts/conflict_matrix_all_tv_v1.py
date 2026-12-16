"""Weighted source matrix over every TV story (proposal v1; facts and counts only).
Sources per story: story text (hand or automatic dated-context reading), Fandom wiki intervals,
AHistory (2nd edition) years, our carried years. Weights as in conflict_matrix_v0.py.
"""
import csv, math, collections
W={'text_stated':1.0,'wiki':0.6,'wiki_range':0.15,'ahistory':0.5,'data':0.1}
def tol(y):
    y=abs(y)
    if y<1900: return 0.1*abs(y-2000)**0.85/3
    if y<1960: return 5-(y-1900)*4/60
    if y<=2030: return 1.0
    if y<2100: return 1+(y-2030)*4/70
    return 0.1*abs(y-2000)**0.85
def K(d,y): return math.exp(-0.5*(d/max(tol(y),0.5))**2)
T={r['story_id']:r for r in csv.DictReader(open('story_tiers_v2.csv',encoding='utf-8')) if r['media']=='TV'}
R={r['story_id']:r for r in csv.DictReader(open('text_readings_v1.csv',encoding='utf-8'))}
CONF={(r[0],r[1]) for r in csv.reader(open('text_readings_confirmed_v1.csv',encoding='utf-8'))}
def nums(s):
    out=[]
    for x in s.split(';'):
        x=x.strip()
        if x.lstrip('-').replace('.','',1).isdigit(): out.append(float(x))
    return out
out=[]; summ=collections.Counter()
for sid,r in T.items():
    src=[]
    for y in nums(r['ours_years']): src.append((y,'data'))
    for iv in r['wiki_intervals'].split(';'):
        if '..' in iv:
            a,b=iv.split('..')
            try: a=float(a);b=float(b)
            except: continue
            if a==b: src.append((a,'wiki'))
            elif b-a<=100: src.append(((a+b)/2,'wiki_range'))
    ah=nums(r['ahistory_years']); 
    for y in ah: src.append((y,'ahistory'))
    rd=R.get(sid,{})
    stated=rd.get('auto_verdict','').startswith('label year stated')
    if stated or r.get('text_checked','').strip().lower() in ('true','1','yes') or (r['title'],'TV') in CONF:
        for y in nums(rd.get('label_years','')): src.append((y,'text_stated'))
    if not src: summ['no sources']+=1; continue
    cands=sorted({y for y,_ in src})
    sc={y:sum(W[c]*K(y-yy,y) for yy,c in src) for y in cands}
    cl=[]
    for y in cands:
        if cl and y-cl[-1][-1]<=max(tol(y),0.5): cl[-1].append(y)
        else: cl.append([y])
    csc=[(sum(sc[y] for y in c),c) for c in cl]; tot=sum(v for v,_ in csc); best=max(csc)
    share=best[0]/tot; indep=sum(W[c] for _,c in src if c!='data')
    conf=share*min(1.0,indep)
    data_in=any(c=='data' and min(best[1])-1e-9<=y<=max(best[1])+1e-9 for y,c in src)
    nonda=[y for y,c in src if c!='data']
    verdict='estimate' if conf>=0.5 else 'Insufficient data. Unable to estimate time period reliably.'
    kind=('agree' if data_in and len(cl)==1 else 'data inside best cluster, sources differ' if data_in else 'data outside best cluster' if nonda else 'data only')
    summ[verdict[:8]]+=1; summ[kind]+=1
    out.append([sid,r['title'],f'{min(best[1]):g}-{max(best[1]):g}' if len(best[1])>1 else f'{best[1][0]:g}',f'{conf:.2f}',f'{share:.2f}',f'{indep:.2f}',kind,verdict[:8]=='estimate' and 'estimate' or 'insufficient',';'.join(sorted({c for _,c in src}))])
csv.writer(open('tv_matrix_all_v1.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows([['story_id','title','best cluster','confidence','cluster share','independent evidence','relation to our year','verdict at proposed threshold 0.5','source classes']]+out)
print(len(out),dict(summ))
# disagreements needing attention
dis=[o for o in out if o[6]=='data outside best cluster' and float(o[3])>=0.5]
print('data outside best cluster with confidence>=0.5:',len(dis))
for o in dis[:60]: print(o[1][:32].ljust(32),o[2].ljust(12),o[3],o[8])
