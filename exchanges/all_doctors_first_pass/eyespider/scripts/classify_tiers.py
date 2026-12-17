import csv,json,glob,pickle,re,os,collections,math,sys
R='/home/claude/tf_wt/'
D=R+'docs/eyespider_combined_list/'
def tol(y):
    d=abs(y-2000); return max(1.0,0.1*d**0.85)
def n(s): return re.sub(r'[^a-z0-9]','',re.sub(r'^(the|a|an) ','',s.lower().replace('!','').replace('&','and')))
ent=list(csv.DictReader(open(D+'ahistory_entries_v1.csv',encoding='utf-8-sig')))
ah=collections.defaultdict(list)
for e in ent:
    if re.fullmatch(r'-?\d{1,10}',e['year']): ah[n(e['ahistory_title'])].append(int(e['year']))
idx=pickle.load(open('/tmp/wikiidx.pkl','rb'))
# our stories: group beats by normalised base title + media
MED={'TV':'TV story','Audio':'audio story','Comic':'comic story','Novel':'novel','Prose':'novelisation|novel|short story','Short story':'short story','Video':'home video|webcast','Interactive':'game','Other':'.*'}
stories=collections.defaultdict(list)
for f in sorted(glob.glob(R+'data/*.json')):
    if 'manifest' in f: continue
    d=json.load(open(f)); L=d['beats'] if isinstance(d,dict) else d
    for b in L:
        if not isinstance(b,dict) or 'title' not in b: continue
        v=b.get('v2') or {}; m=v.get('media') or '?'
        if m.startswith('footnote'): continue
        try: y=float(b['year'])
        except: continue
        stories[(n(re.sub(r'\s*\(\d.*$|\s*\([^)]*\)$','',b['title'])),m)].append((b['id'],y,b['title'],b.get('doctor') or b.get('series'),v.get('datePrecision'),v.get('dateStatus') or ''))
byn=collections.defaultdict(list)
for t in idx: byn[n(re.sub(r'\s*\([^)]*\)$','',t))].append(t)
def setting(x):
    m=re.search(r'\|\s*setting\s*=([^\n]*)',x)
    return re.sub(r'<[^>]+>|\{\{[^}]*\}\}|\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',lambda k:k.group(1) or '',m.group(1)).strip() if m else ''
def years(s):
    ys=[int(v) for v in re.findall(r'(?<![\d,])(\d{3,4})(?!\d)',s)]
    for m in re.finditer(r'(\d{1,2})(?:st|nd|rd|th)? century( BC)?',s,re.I): pass
    return ys
def plotwords(x):
    m=re.search(r'==\s*(?:Plot|Synopsis|Summary)\s*==(.*?)(?:\n==[^=]|\Z)',x,re.S|re.I)
    if not m: return 0
    t=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',m.group(1)); t=re.sub(r'\{\{[^}]*\}\}|<[^>]+>|\'\'+','',t)
    return len(t.split())
base='/home/claude/private_text_sources/'
files=collections.defaultdict(list)
for sd in ('nov','target','target_novelisations','scripts','telos','nsa','benny_nas','short_trips','decalogs','benny_audio_prose','ss','annual'):
    p=base+sd
    if not os.path.isdir(p): continue
    for fn in os.listdir(p):
        s=re.sub(r'\.txt$','',fn)
        for part in re.split(r' - ',s): files[n(re.sub(r'\(.*?\)','',part))].append(sd)
rows=[]
for (k,m),bs in stories.items():
    oy=sorted({round(y) for _,y,_,_,_,_ in bs})
    ay=ah.get(k,[])
    pages=[t for t in byn.get(k,[]) if re.search(r'\((%s)\)$'%MED.get(m,'.*'),t)]
    wy=[];st='';pw=0;pg=''
    for t in pages:
        s=setting(idx[t]); 
        if s or not pg: pg=t; st=s; wy=years(s); pw=max(pw,plotwords(idx[t]))
    def hit(a,b): return any(abs(x-z)<=tol(x) for x in a for z in b)
    ah_ok=bool(ay) and hit(oy,ay); wk_ok=bool(wy) and hit(oy,wy)
    anyd=bool(ay) or bool(wy)
    text=k in files
    rows.append(dict(story=bs[0][2],media=m,doctor=bs[0][3],ours=';'.join(map(str,oy[:4])),ah=';'.join(map(str,ay[:4])),wiki_setting=st[:80],wiki_years=';'.join(map(str,wy[:4])),plot_words=pw,has_wiki_page=bool(pages),text=text,ah_match=ah_ok,wiki_match=wk_ok,ahd=bool(ay),wkd=bool(wy),year=oy[0] if oy else 0,status=';'.join(sorted({s for *_,s in bs}))[:40]))
def tier(r):
    if r['ah_match'] and r['wiki_match']:
        if r['text']: return 'gold'
        return 'silver' if r['plot_words']>=150 else 'bronze (agree, thin wiki)'
    if r['ahd'] and r['wkd']: return 'bronze (conflict)'
    if r['ahd'] or r['wkd']:
        return 'bronze (one source, conflicts)' if (r['ahd'] and not r['ah_match']) or (r['wkd'] and not r['wiki_match']) else 'one source agrees'
    return 'no external date'
for r in rows: r['tier']=tier(r)
c=collections.Counter(r['tier'] for r in rows); print(len(rows),'stories'); 
for k,v in c.most_common(): print(' ',k,v)
w=csv.DictWriter(open('/home/claude/lists/story_tiers.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for t in ('gold','silver','bronze (agree, thin wiki)','bronze (conflict)','bronze (one source, conflicts)'):
    sub=[r for r in rows if r['tier']==t]
    print(t,len(sub),'media',collections.Counter(r['media'] for r in sub).most_common(5))
    era=collections.Counter('<1000' if r['year']<1000 else '1000-1899' if r['year']<1900 else '1900-1959' if r['year']<1960 else '1960-2030' if r['year']<=2030 else '2031-2999' if r['year']<3000 else '3000+' for r in sub); print('   era',sorted(era.items()))
