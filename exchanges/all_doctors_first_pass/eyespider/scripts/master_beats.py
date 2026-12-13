import csv,re,glob,json,statistics
from collections import defaultdict,Counter
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])  # nk, cls
REPO='/home/claude/af_wt/'; D=REPO+'docs/eyespider_combined_list/'
R=list(csv.DictReader(open(D+'master_story_list_v0.1.0.csv',encoding='utf-8-sig')))
ORDN=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def jdoc(d):
    m=re.match(r'(\d+)(st|nd|rd|th) Doctor$',d)
    return ORDN[int(m.group(1))-1]+' Doctor' if m else d
CODE={'%02d'%(i+1):ORDN[i]+' Doctor' for i in range(15)}; CODE.update({'WD':'War Doctor','FD':'Fugitive Doctor'})
JC={'tv':'tv','untelevised':'tv','novel':'prose','short':'prose','comic':'comic','audio':'audio','game':'game','stage':'live','spinoff':'other'}
# JSON beats
JB={}
for f in sorted(glob.glob(REPO+'data/archive_v1/doctor_*.json')):
    for b in json.load(open(f,encoding='utf-8'))['beats']: b['_doc']=jdoc(b['doctor']); JB[b['id']]=b
# spin-off beats (old spinoffs.json): linked rows in the spin-off groups; media is not recorded on them
for b in json.load(open(REPO+'data/archive_v1/spinoffs.json',encoding='utf-8'))['beats']:
    b['_doc']=b.get('doctor') or b.get('series'); JB.setdefault(b['id'],b)
# first-pass rows (latest versions)
latest={}
for f in glob.glob(REPO+'exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+?)_first_pass_v(\d+)\.csv',f)
    if m and (m.group(1) not in latest or int(m.group(2))>latest[m.group(1)][0]): latest[m.group(1)]=(int(m.group(2)),f)
FPR={}
for k,(v,f) in latest.items():
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        r['_doc']=CODE.get(k,k); FPR.setdefault(r['source_id'],r)
def fp_missing_loc(r): return re.match(r'(graphical placeholder|unknown|$)',r['location_basis']) is not None or r['location'] in('','Unknown')
def fp_missing_date(r): return re.match(r'(graphical placeholder|unknown|$)',r['date_basis']) is not None or r['year']==''
def fnum(v):
    try: return float(v)
    except: return None
def keyset(x): return [nk(p) for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; ') if p]
# beats dropped by ruling are never donors of a date or location (Chas, 13 Dec 23:37)
DROPPED_IDS={r['beat id'] for r in csv.DictReader(open(D+'dropped_old_beats_v1.csv',encoding='utf-8-sig'))}
# donors
LD=defaultdict(list);DD=defaultdict(list)  # location donors / date donors
def add(dd,doc,title,media,rec):
    k=nk(re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',title)); c=cls(media)
    dd[('1',doc,k,c)].append(rec);dd[('2',doc,k)].append(rec);dd[('3',k,c)].append(rec);dd[('4',k)].append(rec)
for b in JB.values():
    if b['id'] in DROPPED_IDS: continue
    if b.get('location') and b.get('y') is not None: add(LD,b['_doc'],b['title'],JC.get(b.get('category',''),'other'),('JSON beat '+b['id'],b))
    if b.get('year') is not None: add(DD,b['_doc'],b['title'],JC.get(b.get('category',''),'other'),('JSON beat '+b['id'],b))
MEDC={'audio':'audio','prose':'prose','comics':'comic','games':'game'}
for r in FPR.values():
    if not fp_missing_loc(r) and not r['location_basis'].startswith('LEAD ONLY') and fnum(r['y']) is not None: add(LD,r['_doc'],r['title'],r['medium'],('first-pass '+r['source_id'],r))
    if not fp_missing_date(r) and fnum(r['year']) is not None: add(DD,r['_doc'],r['title'],r['medium'],('first-pass '+r['source_id'],r))
def lookup(dd,doc,keys,c):
    for lvl,lab in (('1','Doctor+title+media'),('2','Doctor+title'),('3','title+media'),('4','title')):
        for k in keys:
            kk={'1':('1',doc,k,c),'2':('2',doc,k),'3':('3',k,c),'4':('4',k)}[lvl]
            if dd.get(kk): return lab,dd[kk][0],len(dd[kk])
    return None
# removed JSON beats (provenance file): an ID removed from the JSON is not carried as a source of a staged beat
REMOVED={r['beat id']:r for r in csv.DictReader(open('/home/claude/af_wt/docs/eyespider_combined_list/removed_json_beats_provenance_v1.csv',encoding='utf-8-sig'))}
# build beats
beats=[]
for x in R:
    ids=[i for i in re.split(r'[;\s]+',x['first_pass_ids']) if i]
    rem_ids=[i for i in ids if i in REMOVED and i not in JB]
    ids=[i for i in ids if i not in rem_ids]
    jb=[JB[i] for i in ids if i in JB]; fp=[FPR[i] for i in ids if i in FPR and i not in JB]
    b={'master_row':x['order_group']+' #'+x['order_position'],'doctor':x['doctor'],'title':x['title'],'media':x['media'],'order_position':int(x['order_position']),'order_group':x['order_group'],
       'location':'','y':'','transit':'','year':'','yearLabel':'','location_status':'','date_status':'','location_source':'','date_source':'','beat_source':'','source_ids':'; '.join(ids),'notes':''}
    if jb:
        j=jb[0]; b.update(location=j['location'],y=j['y'],transit=j.get('transit',''),year=j['year'],yearLabel=j['yearLabel'],location_status='existing',date_status='existing',location_source='JSON beat '+j['id'],date_source='JSON beat '+j['id'],beat_source='existing JSON beat')
        if len(jb)>1: b['notes']='%d JSON beats for this story; values from the first'%len(jb)
    elif fp:
        r=fp[0]; b['beat_source']='first-pass row'
        if not fp_missing_loc(r) or r['location_basis'].startswith('LEAD ONLY'):
            b.update(location=r['location'],y=r['y'],transit=r['transit'],location_status='existing (lead only)' if r['location_basis'].startswith('LEAD ONLY') else 'existing',location_source='first-pass '+r['source_id'])
        if not fp_missing_date(r): b.update(year=r['year'],yearLabel=r['yearLabel'],date_status='existing',date_source='first-pass '+r['source_id'])
    else: b['beat_source']='new beat (no JSON beat or first-pass row)'
    if rem_ids:
        b['notes']=('removed beat %s (ruled: %s) not carried as a source; %s, research record only; disposition reconciliation and scene evidence needed before promotion'%(', '.join(rem_ids),'; '.join(sorted({REMOVED[i]['outcome'] for i in rem_ids})),'the row keeps its other existing JSON beats' if jb else 'this is a new staged beat'))
    b['_x']=x; beats.append(b)
st=Counter()
for b in beats:
    x=b['_x']; keys=keyset(x); c=cls(x['media'])
    if not b['location']:
        m=lookup(LD,x['doctor'],keys,c)
        if m:
            lab,(src,rec),n=m; b.update(location=rec['location'],y=rec['y'],transit=rec.get('transit',''),location_status='matched: '+lab,location_source=src+(' (%d candidates, first used)'%n if n>1 else '')); st['loc '+lab]+=1
    if not b['year']:
        m=lookup(DD,x['doctor'],keys,c)
        if m:
            lab,(src,rec),n=m; b.update(year=rec['year'],yearLabel=rec['yearLabel'],date_status='matched: '+lab,date_source=src+(' (%d candidates, first used)'%n if n>1 else '')); st['date '+lab]+=1
for b in beats:
    x=b['_x']; notes=[]
    if x['multi_doctor_story']=='yes':
        for f,lab in (('location_status','location'),('date_status','date')):
            if b[f] in ('matched: title+media','matched: title'): notes.append('%s matched from another Doctor\'s beat of a multi-Doctor story; low confidence'%lab)
    if notes: b['notes']=(b['notes']+'; ' if b['notes'] else '')+'; '.join(notes)
    if x['notes'].startswith('UNRESOLVED'): b['notes']=(b['notes']+'; ' if b['notes'] else '')+x['notes']
# inference
med_all=statistics.median([float(b['y']) for b in JB.values() if b.get('y') is not None])
meddoc={}
for d in set(j['_doc'] for j in JB.values()): meddoc[d]=statistics.median([float(j['y']) for j in JB.values() if j['_doc']==d and j.get('y') is not None])
bygroup=defaultdict(list)
for b in beats: bygroup[b['order_group']].append(b)
for g,bs in bygroup.items():
    bs.sort(key=lambda b:b['order_position'])
    known=[(i,float(b['year'])) for i,b in enumerate(bs) if b['year']!='' and b['date_status']]
    for i,b in enumerate(bs):
        if b['year']=='' or not b['date_status']:
            p=[k for k in known if k[0]<i]; n=[k for k in known if k[0]>i]
            if p and n:
                (i1,y1),(i2,y2)=p[-1],n[0]; yr=y1+(y2-y1)*(i-i1)/(i2-i1); basis='interpolated between "%s" and "%s" in the master order'%(bs[i1]['title'][:35],bs[i2]['title'][:35])
            elif p: yr=p[-1][1]; basis='inferred: same year as the nearest earlier dated beat "%s"'%bs[p[-1][0]]['title'][:35]
            elif n: yr=n[0][1]; basis='inferred: same year as the nearest later dated beat "%s"'%bs[n[0][0]]['title'][:35]
            else: yr=None;basis='no dated beat in this group'
            if yr is not None:
                yr=int(round(yr)); b.update(year=yr,yearLabel='~%d (inferred, not a story date)'%yr,date_status='interpolated' if p and n else 'inferred',date_source=basis); st['date '+b['date_status']]+=1
            else: b.update(date_status='no date available',date_source=basis); st['date none']+=1
        if b['location']=='' or not b['location_status']:
            md=meddoc.get(b['doctor']); yv=md if md is not None else med_all
            b.update(location="Unnamed location (inferred: this Doctor's typical placement)" if md is not None else 'Unnamed location (inferred: median of all existing beats)',y=round(yv,2),location_status='inferred',location_source="graphical placeholder: median y of "+("this Doctor's existing JSON beats" if md is not None else 'all existing JSON beats')); st['loc inferred']+=1
# placeholders for beats with no date after interpolation (The Dude, 13 Dec 2026, 20:47)
REL={'Dr. Who and the Daleks':1965,"Daleks' Invasion Earth 2150 A.D.":1966,'Dr Who and the House on Oldark Moor':2000,'Daleks Versus the Martians':1996,'Dr. Who & the Mechonoids':2022}
CLUE={'Willkommen':'series clue not applied: set in 1930s Berlin (Blood and Steel)','Wulf':'series clue not applied: set in 1930s Berlin (Blood and Steel)','Übermensch':'series clue not applied: set in 1930s Berlin (Blood and Steel)','Auf Wiedersehen':'series clue not applied: set in 1930s Berlin (Blood and Steel)','Sustainable Energy':'series clue not applied: Short Trips: 2040, set in 2040','Dust Devil':'series clue not applied: set just after Genesis of the Daleks (1975), alternative timeline','Aftershocks':'series clue not applied: set just after Genesis of the Daleks (1975), alternative timeline','The Difference Office':'series clue not applied: set just after Genesis of the Daleks (1975), alternative timeline'}
B1=('1935','set in 1930s Berlin')
CLUEYR={'Willkommen':(1935,'1935 for 1930s Berlin (Blood and Steel)'),'Wulf':(1935,'1935 for 1930s Berlin (Blood and Steel)'),'Übermensch':(1935,'1935 for 1930s Berlin (Blood and Steel)'),'Auf Wiedersehen':(1935,'1935 for 1930s Berlin (Blood and Steel)'),'Sustainable Energy':(2040,'2040, Short Trips: 2040'),'Dust Devil':(1975,'1975, just after Genesis of the Daleks (Doctor of War: Genesis)'),'Aftershocks':(1975,'1975, just after Genesis of the Daleks (Doctor of War: Genesis)'),'The Difference Office':(1975,'1975, just after Genesis of the Daleks (Doctor of War: Genesis)')}
for b in beats:
    if b['date_status']!='no date available': continue
    t=b['title']
    if t=='The Infinity Doctors':
        yr=5300; why='placeholder: Gallifrey-based, far in the future; medium confidence (The Dude, 20:47); year borrowed from the far-future Gallifrey beat The Timeless Children (ruins)'
    elif b['order_group'].startswith('Cinematic Doctor') and t in REL:
        yr=REL[t]; why='placeholder: release year (The Dude, 20:47)'
    elif b['order_group']=='Rose Tyler':
        yr=2008; why='placeholder: 2008 for the Rose Tyler audios, set after Doomsday (The Dude, 20:47)'
    elif t in CLUEYR:
        yr,cl=CLUEYR[t]; why='placeholder: '+cl+' (The Dude, 20:47 and 20:50)'
    else:
        yr=2111; why='placeholder: 2111, no date clue (The Dude, 20:47)'
    b.update(year=yr,yearLabel='~%d (placeholder, not a story date)'%yr,date_status=why.split(' (The Dude')[0].split(':')[0]+': '+why.split(': ',1)[1].split(' (The Dude')[0][:60] if False else 'placeholder',date_source=why)
    if t in CLUE: b['notes']=(b['notes']+'; ' if b['notes'] else '')+CLUE[t].replace('not applied','used as the placeholder')
# researched overrides (The Dude supplied the pages, 13 Dec 2026, 22:12)
OVR=list(csv.DictReader(open(D+'location_date_overrides_v1.csv',encoding='utf-8-sig')))
for o in OVR:
    hit=[b for b in beats if b['doctor']==o['doctor'] and b['title']==o['title'] and b['_x']['media']==o['media']]
    assert len(hit)==1,(o['title'],len(hit))
    b=hit[0]
    if o['location']:
        b.update(location=o['location'],location_status='researched: one wiki page',location_source=o['source'])
        if o['y']: b['y']=float(o['y'])
    if o['year']:
        b.update(year=(int(o['year']) if re.fullmatch(r'\d+',o['year']) else float(o['year'])),yearLabel=o['yearLabel'],date_status='researched: one wiki page',date_source=o['source'])
    b['notes']=(b['notes']+'; ' if b['notes'] else '')+o['note']
H=['master_row','doctor','title','media','order_group','order_position','beat_source','source_ids','location','y','transit','location_status','location_source','year','yearLabel','date_status','date_source','notes']
with open(D+'master_beats_v0.1.0.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=H,extrasaction='ignore');w.writeheader()
    for g in sorted(bygroup,key=lambda g:min(b['_x']['order_position'] and 0 for b in bygroup[g])):pass
    order=[]
    seen=[]
    for x in R:
        if x['order_group'] not in seen: seen.append(x['order_group'])
    for g in seen: w.writerows(sorted(bygroup[g],key=lambda b:b['order_position']))
print(len(beats),Counter(b['beat_source'] for b in beats))
print(st)
print(Counter(b['location_status'].split(':')[0] for b in beats),Counter(b['date_status'].split(':')[0] for b in beats))
