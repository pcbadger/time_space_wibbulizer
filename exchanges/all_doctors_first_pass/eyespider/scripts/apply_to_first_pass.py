import csv,glob,re,collections,unicodedata,copy
D='/home/claude/af_wt/exchanges/all_doctors_first_pass'
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t); t=re.sub(r'^(the|a|an) ','',t.strip()); return t.replace(' ','')
CODE={'Fourth':'04','Fifth':'05','Sixth':'06','Seventh':'07','Eighth':'08','Ninth':'09','Tenth':'10','Eleventh':'11','Twelfth':'12','Thirteenth':'13','Fourteenth':'14','Fifteenth':'15','War':'WD'}
def code(d):
    for k,v in CODE.items():
        if d.startswith(k): return v
    return None
COARSE={'audio':'audio','comic':'comics','short story':'prose','prose':'prose','novel':'prose','tv':'TV','video game':'games','video':'games','webcast':'webcast','home video':'webcast','game / interactive':'games','mini-episode / video':'webcast'}
def co(m): return COARSE.get(m.strip().lower())
files={};rows={};fields={}
for f in glob.glob(D+'/doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)\.csv',f); c,v=m.group(1),int(m.group(2))
    if c not in files or v>files[c][0]: files[c]=(v,f)
for c,(v,f) in files.items():
    rd=csv.DictReader(open(f,encoding='utf-8')); fields[c]=rd.fieldnames; rows[c]=list(rd)
touched=set(); newrows=collections.defaultdict(list); removed=[]; log=[]
STG=[]  # rows for Doctors with no first-pass file (1-3, Valeyard etc.) or frozen FD
def find(c,title,mine_media):
    if c not in rows or c=='FD': return None
    k=nk(title); h=[r for r in rows[c] if nk(r['title'])==k]
    if len(h)>1:
        cm={co(x) for x in mine_media.split(';')}-{None}
        h2=[r for r in h if r['medium'] in cm]
        if h2: h=h2
    return h
def note(r,t):
    r['eyespider_change']=(r.get('eyespider_change','')+' | ' if r.get('eyespider_change') else '')+t
    fl=[x for x in r.get('flags','').split(';') if x]
    if 'eyespider-13dec' not in fl: fl.append('eyespider-13dec')
    r['flags']=';'.join(fl)
for r in csv.DictReader(open('/home/claude/eyespider_work/eyespider_resolutions.csv')):
    st=r['outcome']
    if st=='confirmed' or st.startswith('open'): continue
    title=r['Story title']; mine=[x.strip() for x in r['your doctor'].split(';') if x.strip()]
    fin=[x.strip() for x in r['final doctor(s)'].split(';') if x.strip()]
    added=[d for d in fin if d not in mine]; rem=[d for d in mine if d not in fin]
    if st.startswith('split'): rem=[]   # splits only add; extra Doctors flagged for review
    fm=r['final media']; acts=[]
    # media / adaptation on existing rows kept
    for d in mine:
        if d in rem: continue
        c=code(d); h=find(c,title,r['your media']) if c else None
        if not h: acts.append('%s: no first-pass row (JSON or appearance list only)'%d); continue
        for x in h:
            if 'media' in st and co(fm) and co(fm)!=x['medium'] :
                old=x['medium']; x['medium']=co(fm); note(x,'media %s -> %s (eyespider; Dude rule)'%(old,x['medium']))
            elif 'media' in st and not co(fm): note(x,'eyespider media %s (no coarse code, medium unchanged)'%fm)
            if st=='adaptation': note(x,'adaptation, not a duplicate: source of truth is the %s; link to that retained story'%fm)
            if st.startswith('split') and r['proposed change to my data'].find('check my beat for')>=0 and d not in fin: note(x,'Doctor not listed by eyespider: to review')
            touched.add(c); acts.append('%s: updated row %s'%(d,x['source_id']))
    # doctors removed
    moved=list(added)
    for d in rem:
        c=code(d); h=find(c,title,r['your media']) if c else None
        if not h: acts.append('%s: removal not applied, no first-pass row'%d); continue
        for x in h:
            rows[c].remove(x); touched.add(c)
            if moved:
                tgt=moved.pop(0); y=copy.deepcopy(x); y['eyespider_change']=''; note(y,'moved from %s by eyespider doctor ruling'%d)
                tc=code(tgt)
                if tc and tc in rows and tc!='FD': y['doctor']=tc; newrows[tc].append(y)
                else: STG.append((tgt,y))
                acts.append('%s -> %s: row %s moved'%(d,tgt,x['source_id']))
            else:
                z=copy.deepcopy(x); z['eyespider_change']='removed: eyespider lists %s'%'; '.join(fin); removed.append((d,z)); acts.append('%s: row %s removed (not in eyespider set)'%(d,x['source_id']))
    # remaining added doctors get copies
    src=None
    for d in mine:
        c=code(d); h=find(c,title,r['your media']) if c else None
        if h: src=(c,h[0]); break
    for tgt in moved:
        if src is None: acts.append('%s: add not applied, no template row of mine in first-pass'%tgt); continue
        y=copy.deepcopy(src[1]); y['eyespider_change']=''; tc=code(tgt)
        y['source_id']=y['source_id']+'-ES'+(tc or re.sub(r'\W','',tgt)[:6])
        note(y,'new beat for %s: eyespider lists this Doctor (separate beats per Doctor)'%tgt)
        if 'media' in st and co(fm): y['medium']=co(fm)
        if tc and tc in rows and tc!='FD': y['doctor']=tc; newrows[tc].append(y); touched.add(tc)
        else: STG.append((tgt,y))
        acts.append('%s: new beat'%tgt)
    log.append([title,st,r['your doctor'],r['final doctor(s)'],r['your media'],fm,r['proposed change to my data'],' / '.join(acts) or 'nothing found'])
out=[]
for c in sorted(touched|set(newrows)):
    if c not in rows: continue
    v,f=files[c]; rows[c].extend(newrows[c]); fl=fields[c]+(['eyespider_change'] if 'eyespider_change' not in fields[c] else [])
    nf='%s/doctor_%s_first_pass_v%d.csv'%(D,c,v+1)
    with open(nf,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore'); w.writeheader(); w.writerows(rows[c])
    out.append((c,v+1,len(rows[c])))
fl=['doctor']+[x for x in fields['04'] if x!='doctor']+['eyespider_change']
def wr(name,data,hdr):
    with open(D+'/'+name,'w',newline='',encoding='utf-8') as fh: w=csv.writer(fh); w.writerow(hdr); w.writerows(data)
allf=sorted({k for c in fields for k in fields[c]})
with open(D+'/eyespider_new_rows_other_doctors_v1.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['target_doctor']+allf+['eyespider_change'],extrasaction='ignore'); w.writeheader()
    for t,y in STG: y=dict(y); y['target_doctor']=t; w.writerow(y)
with open(D+'/eyespider_removed_rows_v1.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['was_doctor']+allf+['eyespider_change'],extrasaction='ignore'); w.writeheader()
    for t,y in removed: y=dict(y); y['was_doctor']=t; w.writerow(y)
wr('eyespider_applied_changes_v1.csv',log,['Story title','outcome','your doctor','final doctor(s)','your media','final media','proposed change','what was done in the first-pass files'])
print(out); print(len(STG),'staged rows',len(removed),'removed rows',len(log),'log')
c=collections.Counter()
for l in log:
    c['no first-pass row' if 'no first-pass' in l[7] or l[7]=='nothing found' else 'applied']+=1
print(c)
