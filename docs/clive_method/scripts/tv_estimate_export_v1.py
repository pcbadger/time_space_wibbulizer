"""All TV stories: dates from each source, estimated date and % confidence (proposal v1; facts only).
Run from docs/clive_method. DATA_DIR env var = folder holding the current data/*.json (default ../../data)."""
import csv, math, collections, json, glob, os, re
DATA=os.environ.get('DATA_DIR','../../data')
W={'text_stated':1.0,'other_canon':0.8,'wiki':0.6,'wiki_circa':0.35,'wiki_local_calendar':0.3,'text_partial':0.3,'wiki_range':0.15,'ahistory':0.5,'ahistory_old':0.25,'dwm':0.3,'data':0.1}
def tol(y):
    y=abs(y)
    if y<1900: return 0.1*abs(y-2000)**0.85/3
    if y<1960: return 5-(y-1900)*4/60
    if y<=2030: return 1.0
    if y<2100: return 1+(y-2030)*4/70
    return 0.1*abs(y-2000)**0.85
def K(d,y): return math.exp(-0.5*(d/max(tol(y),0.5))**2)
def nk(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)','',s.lower()))
T={r['story_id']:r for r in csv.DictReader(open('story_tiers_v2.csv',encoding='utf-8')) if r['media']=='TV'}
R={r['story_id']:r for r in csv.DictReader(open('text_readings_v1.csv',encoding='utf-8'))}
CONF={r[0] for r in csv.reader(open('text_readings_confirmed_v1.csv',encoding='utf-8'))}
EX=collections.defaultdict(list)
for r in csv.DictReader(open('dwm_set_in_years_v1.csv',encoding='utf-8')): EX[r['story_id']].append(float(r['year stated']))
# tardis.wiki values read live on 16 Dec 2026 (only where differing from the Fandom page)
TW0={'TV|kinda':[(3984,'wiki'),(3026,'ahistory'),(2782,'ahistory_old')],'TV|snakedance':[(3426,'wiki_local_calendar')],'TV|christmascarol':[(4398,'wiki')],
    'TV|tombofthecybermen':[(2570,'wiki_circa')],'TV|enlightenment':[(1901,'text_partial')],'TV|twindilemma':[(2310,'other_canon')],'TV|piratePlanet'.lower():[(1978,'other_canon')],'TV|revelationofthedaleks':[(4590,'wiki')]}
TW={k.lower():v for k,v in TW0.items()}
NS=collections.defaultdict(list)
for r in csv.DictReader(open('text_stated_new_subs_v1.csv',encoding='utf-8')): NS[r['story_id']].append(float(r['year stated']))
EDIT={'The Curse of Fenric - The Special Edition':'The Curse of Fenric','Battlefield: Special Edition':'Battlefield','The Five Doctors: Special Edition':'The Five Doctors','Planet of Fire The Movie':'Planet of Fire','The Wheel in Space: Episode 1':'The Wheel in Space'}
MM=collections.defaultdict(set)
for r in list(csv.reader(open(os.environ.get('MASTER','../../docs/eyespider_combined_list/doctor_appearances_all_v4.csv'),encoding='utf-8')))[1:]: MM[nk(r[1])].add(r[2])
beats=collections.defaultdict(list)
for f in sorted(glob.glob(DATA+'/doctor_*.json')):
    for b in json.load(open(f))['beats']:
        if b['v2'].get('media')=='TV':
            base=re.sub(r'\s*\((Debut|Regeneration|Finale|[^)]*)\)\s*$','',b['title']); beats[nk(base)].append((float(b['year']),b['dateConfidence']))
def nums(s):
    return [float(x) for x in s.split(';') if x.strip().lstrip('-').replace('.','',1).isdigit()]
out=[]; FEAT=[]; ED=collections.defaultdict(list)
for sid,r in T.items():
    mine=beats.get(nk(r['title']),[])
    ours=sorted({y for y,_ in mine}) or nums(r['ours_years']); lvl=';'.join(sorted({c for _,c in mine}))
    src=[(y,'data') for y in ours]; wk=[]; ahy=nums(r['ahistory_years']); 
    for iv in r['wiki_intervals'].split(';'):
        if '..' in iv:
            try: a,b=map(float,iv.split('..'))
            except: continue
            if a==b: src.append((a,'wiki')); wk.append(a)
            elif b-a<=100: src.append(((a+b)/2,'wiki_range')); wk.append(a)
    for y in ahy: src.append((y,'ahistory'))
    rd=R.get(sid,{}); st=[]
    if rd.get('auto_verdict','').startswith('label year stated') or r['title'] in CONF or r.get('text_checked','').strip().lower() in ('true','1','yes'):
        st=nums(rd.get('label_years',''));  src+= [(y,'text_stated') for y in st]
    st+=NS.get(sid,[]); src+=[(y,'text_stated') for y in NS.get(sid,[])]
    for y,c in TW.get(sid.lower(),[]): src.append((y,c))
    if sid=='TV|enlightenment': src=[(y,'text_partial' if c=='wiki' else c) for y,c in src if not (c=='text_partial')]  # 1901 is the crew's period only
    for y in EX.get(sid,[]): src.append((y,'dwm'))
    cands=sorted({y for y,_ in src}); 
    if not cands: continue
    sc={y:sum(W[c]*K(y-yy,y) for yy,c in src) for y in cands}
    cl=[]
    for y in cands:
        if cl and y-cl[-1][-1]<=max(tol(y),0.5): cl[-1].append(y)
        else: cl.append([y])
    csc=[(sum(sc[y] for y in c),c) for c in cl]; tot=sum(v for v,_ in csc); best=max(csc)
    share=best[0]/tot; indep=sum(W[c] for _,c in src if c!='data'); conf=share*min(1.0,indep)
    wy=[(y,W[c]) for y,c in src if y in best[1]]; est=sum(y*w for y,w in wy)/sum(w for _,w in wy)
    ok=conf>=0.5
    ms=set().union(*[MM.get(nk(p),set()) for p in re.split(r'\s*/\s*',r['title'])]) or {'not in master list (spinoff or double-bill title)'}
    mm='TV' if 'TV' in ms else sorted(ms)[0]
    parent=EDIT.get(r['title'],'')
    kind='edition or re-release of a story already listed (merge candidate)' if mm=='Home video' else 'non-fiction feature or promo (not a story)' if mm=='Feature' else 'story or episode'
    if mm=='Feature': FEAT.append(r['title']); continue
    if parent: ED[parent].append(r['title']); continue
    out.append([sid,r['title'],r['doctors'],';'.join(f'{y:g}' for y in ours),lvl,';'.join(f'{y:g}' for y in sorted(set(wk))),';'.join(f'{y:g}' for y in sorted(set(ahy))),';'.join(f'{y:g}' for y in st),';'.join(f'{y:g}' for y,c in TW.get(sid.lower(),[])),';'.join(f'{y:g}' for y in EX.get(sid,[])),
        f'{est:.0f}' if ok else '', f'{round(conf*100)}%', '' if ok else 'Insufficient data. Unable to estimate time period reliably.', 'agrees with ours' if any(abs(est-y)<=max(tol(y),1) for y in ours) else 'differs from ours',mm,kind])
for o in out:
    o.append('; '.join(ED.get(o[1],[])))
hdr=['story id','title','doctors','our year (current data)','our evidence level','wiki years (Fandom page)','AHistory (2nd ed) years','year stated in held text','tardis.wiki / other canon checked 16 Dec 2026','Doctor Who Magazine statement','estimated date','confidence','note','estimate versus our year','master list medium','treat as','linked home-video editions (adaptations, same date)']
csv.writer(open('tv_dates_estimate_v1.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows([hdr]+out)
c=collections.Counter(o[13] for o in out if o[10]); print(len(FEAT),'features removed:',FEAT)
print(sum(len(v) for v in ED.values()),'editions linked:',dict(ED))
print(len(out),'stories;',sum(1 for o in out if o[10]),'with an estimate;',dict(c))
