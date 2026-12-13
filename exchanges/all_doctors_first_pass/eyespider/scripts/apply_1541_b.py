import csv,re,glob,copy,collections,pickle,unicodedata
exec(open('/home/claude/eyespider_scripts/apply_1541.py').read().split('# status')[0].split('decisions=[]')[0])
decisions,open_rows,ff=pickle.load(open('/tmp/d1541.pkl','rb'))
print('no original mine row:',[d['t'] for d in decisions if d.get('orig') is None])
files={}
for f in glob.glob(D+'doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)\.csv',f); c,v=m.group(1),int(m.group(2))
    if c not in files or v>files[c][0]: files[c]=(v,f)
CODE={'Fourth':'04','Fifth':'05','Sixth':'06','Seventh':'07','Eighth':'08','Ninth':'09','Tenth':'10','Eleventh':'11','Twelfth':'12','Thirteenth':'13','Fourteenth':'14','Fifteenth':'15','War':'WD'}
def code(d):
    for k,v in CODE.items():
        if d.startswith(k+' '): return v
rows={};fields={}
for c,(v,f) in files.items():
    if c=='FD': continue
    rd=csv.DictReader(open(f,encoding='utf-8')); fields[c]=rd.fieldnames; rows[c]=list(rd)
COARSE={'audio':'audio','comic':'comics','short story':'prose','prose':'prose','novel':'prose','tv':'TV','video game':'games','video':'webcast','mini':'webcast','game':'games','webcast':'webcast'}
def find(c,t):
    if c not in rows: return []
    return [x for x in rows[c] if nk(x['title'])==nk(t)]
def note(x,s):
    x['eyespider_change']=(x.get('eyespider_change','')+' | ' if x.get('eyespider_change') else '')+s
    fl=[y for y in x.get('flags','').split(';') if y]
    if 'eyespider-13dec' not in fl: fl.append('eyespider-13dec')
    x['flags']=';'.join(fl)
touched=set(); newrows=collections.defaultdict(list); removed=[]; STG=[]; log=[]
for d in decisions:
    t=d['t']; F=d['F']; M=d['M']; acts=[]
    if d['st']=='confirmed' and not d.get('ms')=='media change': 
        log.append([t,d['st'],'; '.join(M),'; '.join(F),'none','']); continue
    rem=[x for x in M if x not in F]; add=[x for x in F if x not in M]
    tmpl=None
    for x in M:
        c=code(x); h=find(c,t) if c else []
        if h and tmpl is None: tmpl=h[0]
    for x in rem:
        c=code(x); h=find(c,t) if c else []
        if not h: acts.append('%s: removal needs JSON/appearance edit (no first-pass row)'%x); continue
        for y in h:
            rows[c].remove(y); touched.add(c); z=dict(y); z['was_doctor']=x; z['eyespider_change']='removed 13 Dec 15:41: The Dude ruling, fewest Doctors / non-blank column'; removed.append(z); acts.append('%s: row removed'%x)
    for x in add:
        if x.startswith('Brigadier'): acts.append('Brigadier: not a Doctor, no beat'); continue
        if tmpl is None: acts.append('%s: add needs a template row (JSON/appearance-only story)'%x); continue
        y=copy.deepcopy(tmpl); y['eyespider_change']=''; c=code(x)
        y['source_id']=y['source_id']+'-ES'+(c or re.sub(r'\W','',x)[:6]); note(y,'new beat for %s (The Dude ruling 15:41)'%x)
        if c and c in rows: y['doctor']=c; newrows[c].append(y); touched.add(c); acts.append('%s: new beat'%x)
        else: y['doctor']=''; STG.append((x,y)); acts.append('%s: staged'%x)
    log.append([t,d['st'],'; '.join(M),'; '.join(F),' / '.join(acts) or 'none',''])
# Faithful Friends
ft=[x for x in rows['08'] if nk(x['title'])=='faithfulfriends']
if ft:
    x=ft[0]; x['title']='Faithful Friends part 3'; note(x,'renamed: Faithful Friends is a three-part story; this is part 3 (Eighth Doctor); part 1 is the Third Doctor, part 2 the Brigadier (not a Doctor); The Dude 15:41'); touched.add('08')
    y=copy.deepcopy(x); y['title']='Faithful Friends part 1'; y['eyespider_change']=''; y['source_id']=x['source_id']+'-ESP1'; y['doctor']='03'; note(y,'new beat: part 1, Third Doctor (The Dude 15:41)'); STG.append(('Third Doctor',y))
    log.append(['Faithful Friends','split into parts','Eighth Doctor','part 1 Third; part 2 Brigadier (no Doctor); part 3 Eighth','part 3 renamed on the Eighth Doctor row; part 1 staged for the Third Doctor; part 2 not a Doctor story',''])
for c in sorted(touched|set(newrows)):
    if c not in rows: continue
    v,f=files[c]; rows[c].extend(newrows[c]); fl=fields[c]+(['eyespider_change'] if 'eyespider_change' not in fields[c] else [])
    with open(D+'doctor_%s_first_pass_v%d.csv'%(c,v+1),'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore');w.writeheader();w.writerows(rows[c])
    print('wrote',c,v+1,len(rows[c]))
def append(p,items,col):
    ex=list(csv.DictReader(open(p,encoding='utf-8'))); f2=list(ex[0].keys())
    for t,y in items: y=dict(y); y[col]=t; ex.append(y)
    with open(p,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=f2,extrasaction='ignore');w.writeheader();w.writerows(ex)
append(D+'eyespider_new_rows_other_doctors_v1.csv',STG,'target_doctor')
append(D+'eyespider_removed_rows_v1.csv',[(z['was_doctor'],z) for z in removed],'was_doctor')
with open(D+'eyespider_applied_changes_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(['Story title','outcome','my Doctors before','final Doctors','what was done in the first-pass files','']);w.writerows(log)
# resolutions / still open
names={d['t'].split(' (')[0] for d in decisions}|{'Faithful Friends'}
res=[x for x in res if x['Story title'] not in names]
for d in decisions:
    o=d.get('orig'); r=d['r']
    res.append(dict(zip(hdr,[d['t'],o['mismatch type'] if o else r[1],'; '.join(d['M']),r[3] if r[3] else '',r[4],r[5],d['st'],'; '.join(d['F']),d['fm'] if d.get('fm') else r[5],('doctors: %s -> %s'%('; '.join(d['M']),'; '.join(d['F']))) if d['st']!='confirmed' else 'none',(d.get('note') or 'The Dude 15:41 ruling: blank column -> the non-blank one; both filled -> the fewest Doctors'),''])))
res.append(dict(zip(hdr,['Faithful Friends','doctor','Eighth Doctor','Third Doctor; Eighth Doctor','Prose','Short story','split','Third Doctor (part 1); Brigadier (part 2, not a Doctor); Eighth Doctor (part 3)','Short story','three separate parts, titles "Faithful Friends part 1/2/3"','The Dude 15:41',''])))
with open(W+'eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=hdr);w.writeheader();w.writerows(res)
openset={r[0] for r,_ in open_rows}
keep=[x for x in mine if x['Story title'] in openset]
# rows of mine not mentioned in his file stay open
his_titles={d['t'].split(' (')[0] for d in decisions}|{'Faithful Friends'}|openset
keep+= [x for x in mine if x['Story title'] not in his_titles]
seen=set();k2=[]
for x in keep:
    key=(x['Story title'],x['your doctor']); 
    if key in seen: continue
    seen.add(key);k2.append(x)
with open(W+'eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(mine[0].keys()));w.writeheader();w.writerows(k2)
print(len(res),'resolution rows;',len(k2),'open:',[x['Story title'] for x in k2])
print(collections.Counter(a.split(': ',1)[-1][:40] for l in log for a in l[4].split(' / ')).most_common(8))
