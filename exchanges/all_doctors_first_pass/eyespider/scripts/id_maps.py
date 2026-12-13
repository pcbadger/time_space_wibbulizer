import json,subprocess,glob,csv,collections
D='/home/claude/af_wt/docs/eyespider_combined_list/'; R='/home/claude/af_wt/'
files=[f'doctor_{i:02d}.json' for i in range(1,16)]+['spinoffs.json','variants_apocrypha.json']
cur={}
for f in files:
    for x in json.load(open(R+'data/'+f))['beats']: cur[x['id']]=(f,x)
bysrc=collections.defaultdict(list)
for i,(f,x) in cur.items():
    for s in x.get('v2',{}).get('sourceIds',[]): bysrc[str(s)].append((i,f,x))
drops={r['beat id']:r for r in csv.DictReader(open(D+'dropped_old_beats_v1.csv',encoding='utf-8-sig'))}
f2=set(json.load(open('/tmp/folded2.json')))-{'SS-2-TOTC'}; f3=set(json.load(open('/tmp/folded3.json')))
old={}
for f in sorted(glob.glob(R+'data/archive_v1/*.json')):
    d=json.load(open(f)); b=d['beats'] if isinstance(d,dict) and 'beats' in d else d
    if isinstance(b,list):
        for x in b:
            if isinstance(x,dict) and 'id' in x: old.setdefault(x['id'],[]).append((f.split('/')[-1],x))
rows=[]; unacc=[]
for oid,lst in sorted(old.items()):
    ofile=';'.join(sorted({n for n,_ in lst}))
    if oid in drops: rows.append([oid,ofile,'dropped','','','',drops[oid]['reason'][:200]]);continue
    outs=bysrc.get(oid,[])
    if not outs: unacc.append(oid); rows.append([oid,ofile,'NOT FOUND in v2','','','','']);continue
    for (i,f,x) in outs:
        v=x['v2']; role='retains original ID' if i==oid else 'suffixed copy (another row or file uses the original ID)'
        rows.append([oid,ofile,role+'; '+v['beatSource'].split(' (')[0],i,f,v.get('masterRow',''),''])
print('unaccounted',unacc)
csv.writer(open(D+'id_map_v1_to_v2.csv','w',newline='',encoding='utf-8-sig')).writerows([['old (v1) beat ID','v1 file','what happened','v2 beat ID','v2 file','master row','note']]+rows)
prev={}
for f in files:
    for x in json.loads(subprocess.check_output(['git','show','78b7011:data/'+f],cwd=R))['beats']: prev[x['id']]=(f,x)
out=[]
for i,(f,x) in sorted(prev.items()):
    if i in cur: out.append([i,f,'kept (same ID)',i,cur[i][0],'','']); continue
    mr=x.get('v2',{}).get('masterRow'); srcs=x.get('v2',{}).get('sourceIds',[])
    t=sorted({j for sid in srcs for (j,g,y) in bysrc.get(str(sid),[])}) or [j for j,(g,y) in cur.items() if mr and y.get('v2',{}).get('masterRow')==mr]
    if i in drops: out.append([i,f,'dropped',';'.join(t),'',drops[i]['reason'][:160],'dropped by owner ruling']);continue
    src={s for tt in t for s in cur[tt][1]['v2']['sourceIds']}
    if i=='V2-SARAHJ-0001': rel="same beat: K9 and Company is the single episode 'A Girl's Best Friend' (The Dude 22:26)"
    elif src&f3: rel='owner ruling (The Dude 22:05 and 22:41): the old beat had the wrong Doctor; the master row takes precedence'
    elif src&f2: rel='owner-approved grouping (The Dude 22:41: the master row is the accurate one); same Doctor and title, different medium'
    else: rel='unresolved: linked by Doctor group and title (52-beat relink, 21:45); scene identity not checked'
    out.append([i,f,'replaced by another beat of the same master row or source',';'.join(t[:6]),';'.join(sorted({cur[j][0] for j in t[:6]})),'row '+str(mr),rel])
csv.writer(open(D+'id_map_first_v2_to_current.csv','w',newline='',encoding='utf-8-sig')).writerows([['v2 beat ID at 78b7011 (first v2 build)','file then','status now','surviving v2 beat ID(s)','file now','note','relationship (pilot)']]+out)
print(collections.Counter(r[2] for r in out),collections.Counter(r[6][:22] for r in out if r[2].startswith('replaced')))
# carried changes
ch=[]
for f in files:
    for x in json.load(open(R+'data/'+f))['beats']:
        v=x.get('v2',{})
        if not v.get('beatSource','').startswith('carried'): continue
        sid=v['sourceIds'][0]; of,o=old[sid][0]
        diffs=[k for k in ('title','year','yearLabel','location','y','category','doctor','series','cast','flags','note','event','friends_or_companions') if o.get(k)!=x.get(k)]
        if of!=f or diffs or x['id']!=sid: ch.append([sid,of,x['id'],f,'; '.join(diffs),'; '.join('%s: %r -> %r'%(k,str(o.get(k))[:40],str(x.get(k))[:40]) for k in diffs if k in('y','year','category','doctor','location'))])
csv.writer(open(D+'carried_beat_changes_v1.csv','w',newline='',encoding='utf-8-sig')).writerows([['old beat ID','old file','v2 beat ID','v2 file','fields changed','old -> new (y, year, category, doctor, location)']]+ch)
print('carried changed',len(ch))
