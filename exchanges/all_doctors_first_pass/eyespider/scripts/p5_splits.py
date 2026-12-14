# pass 5: split strong candidates into extra beats from the wiki setting (one segment per place and year). Run from the repo root with python3 -I.
# Dry run prints; --write writes split_beats_v1.json (new beats) and pass2 fills for pool hosts. Order: 15th Doctor back to the 1st (The Dude, 14 Dec 2026).
import sys,os,re,csv,json,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('GL_REPO',os.getcwd())
from p2_wiki import *
R=os.environ['GL_REPO']+'/'; D=R+'docs/eyespider_combined_list/'
beats={};fmap={}
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']: beats[x['id']]=x; fmap[x['id']]=os.path.basename(p)
GZ={}
for r in csv.DictReader(open(D+'gazetteer_v1.csv',encoding='utf-8-sig')): GZ[r['place'].strip().lower()]=(float(r['band']),float(r['y']),r['basis'])
cand=[x for x in csv.DictReader(open(D+'split_candidates_v2.csv',encoding='utf-8-sig')) if x['strength']=='strong']
W=load(sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')))
allp=[dict(id=b['id'],file=fmap[b['id']],doctor=b.get('doctor') or b.get('series') or '',title=b['title'],media=b['v2'].get('media',''),pl=0,pd=0,row=b['v2'].get('masterRow','')) for b in beats.values()]
M=match(W,allp); RK={'doctor+title+media':0,'doctor+title':1,'title+media':2}; best={}
for tier,t,ib,cs,b in M:
    if tier=='title': continue
    if b['id'] not in best or RK[tier]<RK[best[b['id']][0]]: best[b['id']]=(tier,t,ib)
def st(s): return (s or '').split(':')[0].strip()
MON='january february march april may june july august september october november december'.split()
def segments(setting):
    s=clean(setting); s=re.sub(r'^\s*il\|','',s); items=[i.strip() for i in re.split(r'\||;',s) if i.strip()]
    out=[]
    for it in items:
        if re.search(r'\bB\.?C\.?\b|alternate|parallel|dream|simulat|virtual|\{\{|unnamed|unknown|matrix|\bTARDIS\b|time war|vortex|dimension',it,re.I): continue
        ys=[int(y) for y in re.findall(r'(?<![\d.])(\d{3,4})(?![\d,])',it) if 100<=int(y)<=9999]
        dec=[int(d)+5 for d in re.findall(r'\b(\d{3})0s\b',it)]
        if not ys and dec: ys=[d*10-45+45 if False else int(d) for d in dec]
        if not ys: continue
        parts=[p.strip() for p in re.split(r',',it) if p.strip()]
        place=None
        for p in parts:
            pl=re.sub(r'\s+','',p) 
            q=re.sub(r"^(the|an|a)\s+",'',p.lower()).strip()
            if q in GZ: place=(p,GZ[q]); break
        if not place: continue
        ys=[y for y in ys if str(y) not in place[0]]   # an address number such as 107 Baker Street is not a year
        for y in dict.fromkeys(ys): out.append((place[0],y,place[1][0],place[1][1],it))
    # unique per (place,year)
    seen=set(); res=[]
    for s in out:
        k=(s[0].lower(),s[1])
        if k not in seen: seen.add(k); res.append(s)
    return res
def label(p,y): return '%s — %d'%(p,y)
plan=[]; skip=collections.Counter()
def dkey(x):
    d=x['doctor']; m=re.match(r'(\d+)',d)
    return -(int(m.group(1)) if m else (15.5 if 'Fugitive' in d else 8.5 if 'War' in d else 0))
cand.sort(key=lambda x:(dkey(x),x['story']))
for c in cand:
    host=beats[c['beat id']]
    if (host['v2'].get('media') or '').lower().startswith('footnote') or host['v2'].get('multiDoctorStory') or re.search(r'embedded|\(\d+(st|nd|rd|th) Doctor|scene|Untitled|\((?!\d+\.)',host['title']): skip['scene, embedded or cross-Doctor row']+=1; continue
    if c['beat id'] not in best: skip['no wiki page']+=1; continue
    tier,t,ib=best[c['beat id']]
    segs=segments(ib.get('setting',''))
    if len(segs)<2: skip['fewer than two placed segments with a year']+=1; continue
    base=re.sub(r'\s*\(\d+\..*$','',host['title']).strip()
    sibs=[b for b in beats.values() if b['v2'].get('masterRow')==host['v2'].get('masterRow') and re.sub(r'\s*\(.*$','',b['title']).lower()==re.sub(r'\s*\(.*$','',host['title']).lower() and not (b['v2'].get('media') or '').lower().startswith('footnote')]
    def represented(s): return any(b.get('year') is not None and abs(float(b['year'])-s[1])<=10 for b in sibs)
    todo=[s for s in segs if not represented(s)]
    if not todo: skip['every segment already has a beat']+=1; continue
    hostpool_d=st(host['v2'].get('dateStatus')) in('interpolated','inferred','placeholder','matched') and all(st(b['v2'].get('dateStatus')) in('interpolated','inferred','placeholder','matched') for b in sibs)
    hostpool_l=st(host['v2'].get('locationStatus')) in('inferred','matched','existing (lead only)') and all(st(b['v2'].get('locationStatus')) in('inferred','matched','existing (lead only)') for b in sibs)
    hostfill=None
    if hostpool_d and hostpool_l and len(sibs)==1: hostfill=todo[0]; todo=todo[1:]
    if not todo: skip['only the host segment (host filled, no new beat)']+=1; 
    todo=todo[:5]
    plan.append(dict(c=c,host=host,tier=tier,page=t,ib=ib,hostfill=hostfill,new=todo,n_sib=len(sibs),base=base))
nb=sum(len(p['new']) for p in plan); print('stories',len(plan),'new beats',nb,'host fills',sum(1 for p in plan if p['hostfill']),dict(skip))
for p in plan[:22]: print(p['c']['doctor'][:4],'|',p['base'][:30],'| beats now',p['n_sib'],'| host fill',(p['hostfill'][0],p['hostfill'][1]) if p['hostfill'] else None,'| new',[(s[0],s[1]) for s in p['new']])
json.dump([{'id':p['host']['id'],'base':p['base'],'page':p['page'],'tier':p['tier'],'setting':clean(p['ib'].get('setting','')),'src':p['ib'].get('_src',''),'hostfill':p['hostfill'],'new':p['new'],'n_sib':p['n_sib'],'doctor':p['c']['doctor']} for p in plan],open('/tmp/p5_plan.json','w'))

if '--write' in sys.argv:
    out=[];fills=[]
    for p in plan:
        h=p['host']; setting=clean(p['ib'].get('setting',''))
        loc=lambda s:'%s (%d)'%(s[0],s[1])
        note='wiki infobox setting segment (page "%s", %s; match: %s); story-level lead, not scene-checked; cast copied from the first beat of the story; split from the strong candidate list at The Dude\'s request (14 Dec 2026)'%(p['page'],p['ib'].get('_src','?'),p['tier'])
        if p['hostfill']:
            s=p['hostfill']; chas=fmap[h['id']] in('spinoffs.json','variants_apocrypha.json') or (fmap[h['id']].startswith('doctor_') and int(fmap[h['id']][7:9])>=9)
            base={'source':'fan wiki','listing':p['page']+' (wiki dump)','level':'4','fuzzy':'no','band basis':'gazetteer_v1: '+GZ[re.sub(r"^(the|an|a)\s+",'',s[0].lower()).strip()][2],'note':'first segment of a multi-place wiki setting; the story is split into several beats'+('; Chas row, filled by Clive; Chas to double-check' if chas else '')}
            if st(h['v2'].get('dateStatus')) in('interpolated','inferred','placeholder','matched'): fills.append(dict(base,**{'beat id':h['id'],'field':'date','location':'','y':'','year':str(s[1]),'yearLabel':'%d CE (wiki infobox setting segment "%s")'%(s[1],s[4][:60]),'locator':'infobox setting: "%s"; %s; match: %s'%(setting[:200],p['ib'].get('_src','?'),p['tier'])}))
            if st(h['v2'].get('locationStatus')) in('inferred','matched','existing (lead only)'): fills.append(dict(base,**{'beat id':h['id'],'field':'location','location':loc(s),'y':str(s[3]),'year':'','yearLabel':'','locator':'infobox setting: "%s"; %s; match: %s'%(setting[:200],p['ib'].get('_src','?'),p['tier'])}))
        n0=2 if not p['hostfill'] else 2
        for i,s in enumerate(p['new'],start=2):
            out.append({'host':h['id'],'n':i,'title':'%s (%d. %s — %d)'%(p['base'],i,s[0],s[1]),'location':loc(s),'y':s[3],'year':s[1],'yearLabel':'%d CE (wiki infobox setting segment "%s")'%(s[1],s[4][:60]),'band basis':'gazetteer_v1: '+GZ[re.sub(r"^(the|an|a)\s+",'',s[0].lower()).strip()][2],'setting':setting[:300],'source':p['ib'].get('_src','?'),'page':p['page'],'tier':p['tier'],'note':note})
    json.dump(out,open(D+'split_beats_v1.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    P2F=D+'pass2_fills_v1.csv'; rows=list(csv.DictReader(open(P2F,encoding='utf-8-sig'))); cols=list(rows[0]); have={(r['beat id'],r['field']) for r in rows}
    add=[f for f in fills if (f['beat id'],f['field']) not in have]
    w=csv.DictWriter(open(P2F,'w',newline='',encoding='utf-8'),cols); w.writeheader(); w.writerows(rows+[{k:f.get(k,'') for k in cols} for f in add])
    print('wrote',len(out),'split beats and',len(add),'host fills')
