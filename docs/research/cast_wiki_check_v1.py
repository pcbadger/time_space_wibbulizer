import csv,json,glob,re,collections,sys
D='docs/eyespider_combined_list/'
# 1. wiki pages needed
cv={r['beat id']:r for r in csv.DictReader(open(D+'cast_verify_v1.csv',encoding='utf-8-sig'))}
ids={}
for f in glob.glob('data/doctor_*.json')+['data/spinoffs.json','data/variants_apocrypha.json']:
    for b in json.load(open(f))['beats']: ids[b['id']]=b
src=list(csv.DictReader(open('/home/claude/Transcript cast list matches by story.csv')))
cand=[]  # every (beat,name,count,era) candidate after the medium/doctor filter
for x in src:
    docs=[d.strip() for d in x['doctors'].split('/')]
    for i in x['beat_ids'].split():
        b=ids.get(i)
        if not b or b['v2'].get('media')!=x['media']: continue
        if b.get('doctor') not in docs and b['v2'].get('masterGroup') not in docs: continue
        for n in x['characters_not_yet_on_beat'].split(';'):
            n=n.strip()
            if not n: continue
            era='[era]' in n; m=re.search(r' x(\d+)',n); cnt=int(m.group(1)) if m else 0
            nm=re.sub(r'\s*\[[^\]]*\]','',n); nm=re.sub(r' x\d+$','',nm).strip()
            if nm=='The Master / Missy': nm='The Master'
            if nm: cand.append((i,nm,cnt,era,x['story']))
def pg_of(i,story):
    return cv[i]['wiki page'] if i in cv and cv[i]['wiki page'] else story+' (audio story)'
pages={pg_of(i,st) for i,_,_,_,st in cand}
text={}
for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/Tardis*.xml')):
    t=open(f,errors='ignore').read()
    for m in re.finditer(r'<title>([^<]+)</title>',t):
        if m.group(1) in pages and m.group(1) not in text:
            j=t.find('</page>',m.start()); text[m.group(1)]=t[m.start():j]
print(len(pages),'pages needed',len(text),'found',file=sys.stderr)
def clean(s): return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r'\1',s)
def info(pg):
    out={}
    for k in ('companions','featuring','enemy','doctor'):
        out[k]=' '.join(clean(m.group(1)) for m in re.finditer(r'\|\s*'+k+r'\d*\s*=\s*([^\n|]*(?:\{\{[^}]*\}\}[^\n|]*)*)',pg))
    return out
ALIAS={'The Master':['master','missy'],'Daleks':['dalek'],'Time Lords':['time lord','gallifrey'],'Bernice Summerfield':['bernice','benny'],'Sontarans':['sontaran'],'Cybermen':['cyberm'],'Mechanoids':['mechanoid'],'The Black Guardian':['black guardian'],'The White Guardian':['white guardian'],'Brigadier Lethbridge-Stewart':['brigadier','lethbridge'],"Molly O'Sullivan":['molly'],'Susan Foreman':['susan'],'Evelyn Smythe':['evelyn'],'Liv Chenka':['liv '],'Ace':[' ace','ace ']}
def toks(nm):
    if nm in ALIAS: return ALIAS[nm]
    p=[t.lower() for t in re.split(r'\s+',nm) if len(t)>3]
    return [p[0]] if p else [nm.lower()]
res=[]
for i,nm,cnt,era,story in cand:
    pg=text.get(pg_of(i,story))
    if pg is None: res.append((i,nm,cnt,era,story,'no wiki page',''));continue
    inf=info(pg); body=clean(pg).lower()
    t=toks(nm); level='none'; side=''
    for k in ('companions','featuring','enemy'):
        if any(x in inf[k].lower() for x in t): level='infobox'; side=k;break
    if level=='none' and any(x in body for x in t): level='plot'
    res.append((i,nm,cnt,era,story,level,side))
json.dump(res,open('/tmp/cast_check.json','w'))
print(collections.Counter((r[5],r[2]>=5) for r in res))
