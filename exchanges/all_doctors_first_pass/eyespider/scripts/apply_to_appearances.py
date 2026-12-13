import csv,re,unicodedata
from collections import Counter,defaultdict
W='/home/claude/eyespider_work/'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
A=list(csv.DictReader(open('/home/claude/af_wt/input_data/doctor_appearances_all.csv',encoding='utf-8-sig')))
R=[x for x in csv.DictReader(open(W+'appearances_list_only_rows.csv',encoding='utf-8-sig')) if x['where the record lives']=='appearances list only']
idx=defaultdict(list)
for i,a in enumerate(A): idx[(nk(a['Title']),a['Doctor'])].append(i)
newmed={'Game / interactive':'Video game','Mini-episode / video':'Minisode','Audio':'Audio','TV':'TV','Comic':'Comic','Short story':'Short story','Live':'Stage play','Novel':'Novel'}
remove=set();change={};adapt={};log=[];miss=[]
for r in R:
    ch=r['change needed'];cand=idx.get((nk(r['story']),r['Doctor']),[])
    mm=[i for i in cand if A[i]['Medium'].replace('NOTVALID ','')==r['my media']] or cand
    if not mm: miss.append(r);continue
    if len(mm)>1: log.append(('multiple rows matched, all taken',r['story'],r['Doctor'],len(mm)))
    for i in mm:
        if ch=='remove this Doctor': remove.add(i);log.append(('removed',A[i]['Title'],A[i]['Doctor'],A[i]['Medium'],''))
        elif ch.startswith('media change to '):
            m=ch[len('media change to '):];nm=newmed[m];change[i]=nm;log.append(('media changed',A[i]['Title'],A[i]['Doctor'],A[i]['Medium'],nm))
        elif ch.startswith('mark as adaptation'): adapt[i]=r['story'];log.append(('adaptation marked',A[i]['Title'],A[i]['Doctor'],A[i]['Medium'],''))
        else: log.append(('other',r['story'],ch,'',''))
out=[]
for i,a in enumerate(A):
    if i in remove: continue
    b=dict(a); b['eyespider_change']=''
    if i in change:
        b['eyespider_change']='media changed from %s (eyespider 13 Dec)'%a['Medium']; b['Medium']=change[i]
    if i in adapt: b['eyespider_change']=(b['eyespider_change']+'; ' if b['eyespider_change'] else '')+'adaptation: link to source story (eyespider 13 Dec)'
    out.append(b)
with open(W+'doctor_appearances_all_v2.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(A[0].keys())+['eyespider_change']);w.writeheader();w.writerows(out)
with open(W+'doctor_appearances_all_v2_changes.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['action','title','doctor','old_medium','new_medium']);w.writerows(log)
print(len(A),len(out),len(remove),len(change),len(adapt),'unmatched',len(miss),Counter(l[0] for l in log))
for m in miss[:15]: print('UNMATCHED',m['story'],m['Doctor'],m['change needed'],m['my media'])
