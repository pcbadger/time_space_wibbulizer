import csv,json,glob,re,collections,unicodedata
R='/home/claude/af_wt/'; W='/home/claude/eyespider_work/'
def nk(t):
    t=t.replace('–','-')
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'\(.*?\)','',t); t=re.sub(r'[^a-z0-9 ]','',t); t=re.sub(r'^(the|a|an) ','',t.strip()); return t.replace(' ','')
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def jcode(d):
    for i,o in enumerate(ORD):
        if d.startswith(o+' '): return '%02d'%(i+1)
    return None
# JSON titles per doctor file
J=collections.defaultdict(set)
for f in glob.glob(R+'data/doctor_*.json'):
    c=re.search(r'doctor_(\d+)',f).group(1); data=json.load(open(f))
    def walk(o):
        if isinstance(o,dict):
            if 'title' in o and isinstance(o['title'],str): J[c].add(nk(o['title']))
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
    walk(data)
# first-pass latest
FP=collections.defaultdict(set); latest={}
for f in glob.glob(R+'exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)',f);c,v=m.group(1),int(m.group(2))
    if c not in latest or v>latest[c][0]: latest[c]=(v,f)
for c,(v,f) in latest.items():
    cc=c if c in('WD','FD') else c
    for r in csv.DictReader(open(f,encoding='utf-8')): FP[cc].add(nk(r['title']))
# appearances
AP=collections.defaultdict(list)
for r in csv.DictReader(open(R+'input_data/doctor_appearances_all.csv',encoding='utf-8-sig')): AP[(r['Doctor'],nk(r['Title']))].append(r)
res=list(csv.DictReader(open(W+'eyespider_resolutions.csv')))
out=[]
def ds(s): return [x.strip() for x in s.split(';') if x.strip()]
for r in res:
    st=r['outcome']
    if st in('confirmed','resolved by working titles'): continue
    M=ds(r['your doctor']); F=ds(r['final doctor(s)']); k=nk(r['Story title'].split(' (')[0])
    acts=[]
    for d in M:
        if d not in F: acts.append((d,'remove this Doctor'))
        elif 'media' in st: acts.append((d,'media change to '+r['final media']))
        elif st=='adaptation': acts.append((d,'mark as adaptation, link to the source'))
    for d in F:
        if d not in M and st!='adaptation': acts.append((d,'add this Doctor (new beat)'))
    for d,a in acts:
        code=jcode(d); c4={'War Doctor':'WD'}.get(d,code)
        inap=bool(AP.get((d,k))); inj=bool(code and k in J[code]); infp=bool(c4 and k in FP.get(c4,set()))
        if a.startswith('add'): where='new beat'
        else: where='first-pass' if infp else ('JSON' if inj else ('appearances list only' if inap else 'not found in my lists'))
        out.append([r['Story title'],d,a,r['outcome'],r['your media'],'yes' if inap else 'no','yes' if inj else 'no','yes' if infp else 'no',where])
cnt=collections.Counter(o[8] for o in out); print(cnt)
with open(W+'appearances_list_only_rows.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(['story','Doctor','change needed','outcome','my media','in appearances list','in data/*.json','in first-pass CSV','where the record lives']);w.writerows(out)
ao=[o for o in out if o[8]=='appearances list only']
print(len(ao)); print(collections.Counter(o[2][:12] for o in ao))
for o in ao[:12]: print(o[:3])
