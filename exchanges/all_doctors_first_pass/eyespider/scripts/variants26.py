import csv,re,glob,json,difflib,unicodedata
from collections import defaultdict
exec(open('/home/claude/eyespider_scripts/footnote_titles3.py').read().split("# main-row index")[0].split("rows=list")[0]) if False else None
W='/home/claude/eyespider_work/';AF='/home/claude/af_wt/'
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
code2doc={'%02d'%(i+1):ORD[i]+' Doctor' for i in range(15)};code2doc.update({'WD':'War Doctor','FD':'Fugitive Doctor'})
ord2doc={str(i+1)+s:ORD[i]+' Doctor' for i,s in enumerate(['st','nd','rd']+['th']*12)}
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
mine=defaultdict(dict) # doctor -> title -> origin
for a in csv.DictReader(open(W+'doctor_appearances_all_v2.csv',encoding='utf-8-sig')): mine[a['Doctor']][a['Title']]='appearances list'
for f in glob.glob(AF+'data/doctor_*.json'):
    for b in json.load(open(f))['beats']:
        m=re.match(r'(\d+(?:st|nd|rd|th)) Doctor$',b['doctor']); d=ord2doc.get(m.group(1)) if m else b['doctor']
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',b['title']).strip()
        mine[d].setdefault(t,'app JSON')
D=AF+'exchanges/all_doctors_first_pass/'
for code,d in code2doc.items():
    fs=glob.glob(D+'doctor_%s_first_pass_v*.csv'%code)
    if not fs: continue
    f=max(fs,key=lambda p:int(re.search(r'_v(\d+)',p).group(1)))
    for r in csv.DictReader(open(f,encoding='utf-8-sig')): mine[d].setdefault(r['title'],'first-pass')
R=[x for x in csv.DictReader(open(W+'appearances_list_only_rows.csv',encoding='utf-8-sig')) if x['where the record lives']=='not found in my lists']
print(len(R))
out=[]
for r in R:
    t=r['story'];d=r['Doctor'];cands=[]
    for mt,o in mine.get(d,{}).items():
        a,b=nk(t),nk(mt)
        s=difflib.SequenceMatcher(None,a,b).ratio()
        cont=(a in b or b in a) and min(len(a),len(b))>=4
        if s>=0.7 or cont: cands.append((round(s,2),mt,o,cont))
    cands.sort(reverse=True)
    out.append((t,d,r['change needed'],r['my media'],cands[:3]))
    print(t,'|',d,'|',[(c[1],c[2],c[0]) for c in cands[:3]])
with open(W+'title_variants_26.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['eyespider_title','doctor','change_needed','media','closest_title_in_my_data_same_doctor','where','similarity'])
    for t,d,c,m,cs in out:
        if cs:
            for s,mt,o,_ in cs: w.writerow([t,d,c,m,mt,o,s])
        else: w.writerow([t,d,c,m,'','',''])
