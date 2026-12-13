import re,json,csv,glob,os,html,collections
S='/tmp/claude-0/s/043799045171/scratchpad/'
R='/home/claude/af_wt/'
ORD={'First':'1st','Second':'2nd','Third':'3rd','Fourth':'4th','Fifth':'5th','Sixth':'6th','Seventh':'7th','Eighth':'8th','Ninth':'9th','Tenth':'10th','Eleventh':'11th','Twelfth':'12th','Thirteenth':'13th','Fourteenth':'14th','Fifteenth':'15th','War':'War'}
def dl(o): return 'War Doctor' if o=='War' else o+' Doctor'
norm=lambda s:re.sub(r'\W+',' ',html.unescape(s).lower()).strip()
def strip_par(t): return re.sub(r'\s*\(.*?\)\s*$','',t).strip()
# ---- doctor title sets and stored beats
titles=collections.defaultdict(set); beats=collections.defaultdict(list)
for f in sorted(glob.glob(R+'data/doctor_*.json')):
    d=json.load(open(f))
    for b in d['beats']:
        doc=b.get('doctor','')
        m=re.match(r'(\d+)(?:st|nd|rd|th) Doctor',doc)
        if not m: continue
        k=ORD_N=m.group(1)
        key={'1':'1st','2':'2nd','3':'3rd'}.get(k,k+'th')
        t=norm(strip_par(b['title']))
        titles[key].add(t); beats[(key,t)].append(b)
        t2=norm(re.sub(r'\s*\(\d.*$','',b['title']))
        titles[key].add(t2); beats[(key,t2)].append(b)
fn={'03':'3rd'}
def keyfor(d):
    d=d.lstrip('0')
    return {'1':'1st','2':'2nd','3':'3rd','WD':'War'}.get(d, d+'th' if d.isdigit() else d)
for f in glob.glob(R+'exchanges/all_doctors_first_pass/doctor_*_first_pass_v7.csv')+glob.glob(R+'exchanges/all_doctors_first_pass/doctor_1[04]_first_pass_v4.csv'):
    for r in csv.DictReader(open(f)): titles[keyfor(r['doctor'])].add(norm(r['title']))
for f in glob.glob('/home/claude/td_wt/exchanges/third_doctor/inventory/location_date_pass_v22.csv'):
    for r in csv.DictReader(open(f)): titles['3rd'].add(norm(r['title']))
# ---- pages
pages={}
def addpage(name,cats,text,src):
    pages.setdefault(name,{'cats':set(),'text':'','src':set()})
    p=pages[name];p['cats']|=cats;p['text']+=' '+text;p['src'].add(src)
for f in glob.glob(S+'p3/tardis_planets/*.txt')+glob.glob(S+'pm/tardis_planets/*.txt'):
    t=open(f,encoding='utf8',errors='ignore').read();name=t.split('\n')[0].strip()
    m=re.search(r'Categories: (.*)',t);cats=set(re.findall(r'Planets visited by the (\w+) Doctor',m.group(1))) if m else set()
    if 'War' in m.group(1) if m else False: cats.add('War')
    addpage(name,cats,t,os.path.basename(f))
for f in glob.glob(S+'pl/tardis.wiki/wiki/*')+glob.glob(S+'p1/tardis.wiki/wiki/*'):
    b=os.path.basename(f)
    if ':' in b: continue
    h=open(f,encoding='utf8',errors='ignore').read()
    cats=set(x for x in re.findall(r'Category:Planets_visited_by_the_(\w+)_Doctor',h))
    if 'Category:Planets_visited_by_the_War_Doctor' in h: cats.add('War')
    if not cats: continue
    tt=re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>','',h);tt=re.sub(r'<[^>]+>',' ',tt);tt=html.unescape(tt);tt=re.sub(r'\s+',' ',tt)
    name=re.sub(r' - Tardis Wiki.*','',re.search(r'<title>(.*?)</title>',h).group(1)).strip()
    addpage(html.unescape(name),cats,tt,b)
print(len(pages))
CITE=re.compile(r'\(\s*([A-Z][A-Z ]{1,14}?)\s*:\s*([^)]+?)\s*\)')
rows=[];
def ptype(name,text):
    t=text.lower()
    if re.match(r'^(mars|peladon)\b',name.lower()): return 'human'
    if re.match(r'^metebelis iii',name.lower()): return 'alien'
    far=re.search(r'another galaxy|other galaxy|andromeda|magellanic|e-space|exo-space|pocket (universe|dimension)|divergent universe|alternate universe|parallel (universe|earth)|another universe|another dimension|different dimension|beyond the universe|outside (normal )?(time and )?space|stranded|crashed|by accident|time warp',t)
    hum=re.search(r'human colon|colon(?:y|ies|ists|ised|ized)|mining (?:colony|operation|world|planet|base|station)|human(?:s)? (?:settle|settlement|outpost|base|population|miners|lived|inhabit)|settlement|outpost|space station|trading (?:post|planet|world)|spaceport|earth (?:empire|alliance|colony|base|federation)|human empire|galactic federation|federation|terran|resort|tourist|hotel|shop|human(?:s)? (?:and|or) ',t)
    if far: return 'alien'
    if hum: return 'human'
    if re.search(r'native|inhabited by|home ?world of|homeworld of|home of the|race of|civilisation of the|the \w+ people|planet of the',t): return 'alien'
    return 'unknown'
SKIP={'earth','gallifrey'}
out=collections.OrderedDict()
for name,p in pages.items():
    if norm(name) in SKIP or re.match(r'(?i)earth\b',name) and name.lower() in('earth','earth (planet)'): continue
    unnamed=bool(re.match(r'(?i)^(planet|unnamed)\b.*\(.+\)$',name)) or name.lower().startswith('unnamed')
    cites=[]
    for m in CITE.finditer(p['text']):
        for part in re.split(r'\s*,\s*',m.group(2)):
            part=re.sub(r'\[.*','',part).strip()
            if part: cites.append((m.group(1).strip(),part))
    for cat in p['cats']:
        if cat not in ORD: continue
        dk=ORD[cat]
        stories=[];dates=[]
        for med,t in cites:
            nt=norm(t);nt2=norm(strip_par(t))
            if nt in titles[dk] or nt2 in titles[dk]:
                if t not in stories: stories.append(t)
        # date: stored beats for those stories whose location names the planet
        base=norm(re.sub(r'\s*\(.*?\)','',name))
        for st in stories:
            for key in (norm(st),norm(strip_par(st))):
                for b in beats.get((dk,key),[]):
                    if b.get('category')!='tv': continue
                    loc=norm(b['location']); yl=b['yearLabel']
                    if base and base in loc and not re.search(r'~|approx|c\.|circa|\?|placeholder|inferred|unit dating|year unknown|era|relative|same campaign',yl,re.I) and re.search(r'\d{3,4}',yl):
                        if yl not in dates: dates.append(yl)
        pname=re.sub(r'\s*\((?:planet|world)\)$','',name)
        if unnamed:
            pn='alien planet' if ptype(name,p['text'])=='alien' else 'unknown planet'
            if not stories: continue   # need two of doctor/story/date
            pname=pn
        out[(dk,pname if not unnamed else pname+'|'+name)]=[dk,pname,'; '.join(stories),'; '.join(dates),ptype(name,p['text']) if not unnamed else ('alien' if pname=='alien planet' else 'unknown')]
print(len(out))
def sortkey(k):
    d=k[0];return (99 if d=='War' else int(d[:-2]),k[1].lower())
res=sorted(out.items(),key=lambda kv:sortkey(kv[0]))
w=csv.writer(open('pv5_main.csv','w',newline=''))
w.writerow(['Doctor','Planet','Story','Date','Type'])
for k,v in res: w.writerow([dl(v[0].replace('th','th')) if v[0]=='War' else v[0]+' Doctor']+v[1:])
c=collections.Counter(v[0] for k,v in res);print(c)
print(sum(1 for k,v in res if v[2]),sum(1 for k,v in res if v[3]),collections.Counter(v[4] for k,v in res))
