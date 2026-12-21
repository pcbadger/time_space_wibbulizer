"""Pass 6: scene-by-scene monster tagging and new cast names (The Mara, Black Guardian, White Guardian, Sutekh).
Monsters are DATA ONLY (The Dude 14 Dec 2026 18:09): never used for beat splitting. Run from the repo root after p6_cache.py.
Sources per beat: wiki infobox, wiki plot paragraphs, Doctor biography paragraphs (Doctor-specific), story text (novels, annuals, Target), the beat's own fields.
Every source is matched to the right Doctor AND medium (Empire of Death lesson); comics never take text, audio takes the prose text only as a flagged adaptation of the same Doctor."""
import sys,os,re,csv,json,glob,pickle,collections,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from p2_pool import textfiles,nk,REPO
R=REPO
MON=collections.OrderedDict([
 ('Daleks',r'\bDaleks?\b'),('Cybermen',r'\bCyber-?[Mm]en\b|\bCyberman\b'),('Cyberleader',r'\bCyber-?\s?[Ll]eaders?\b'),
 ('Ice Warriors',r'\bIce Warriors?\b'),('Draconians',r'\bDraconians?\b'),('Sontarans',r'\bSontarans?\b'),('Rutans',r'\bRutans?\b'),
 ('Silurians',r'\bSilurians?\b'),('Sea Devils',r'\bSea[- ]Devils?\b'),('Zarbi',r'\bZarbi\b'),('Zygons',r'\bZygons?\b'),
 ('The Silence',r'\b[Tt]he Silence\b|\bSilents\b'),('Weeping Angels',r'\bWeeping Angels?\b'),('Mechanoids',r'\bMechanoids?\b'),
 ('Time Lords',r'\bTime Lords\b|\bTime Ladies\b|\bTime Lady\b|\bHigh Council\b|\bLord President\b|\bPanopticon\b|\bGallifreyans?\b'),
 ('Judoon',r'\bJudoon\b'),('Vampires',r'\b[Vv]ampir(?:e|es)\b'),('Ogrons',r'\bOgrons?\b'),('Faction Paradox',r'\bFaction Paradox\b'),
 ('Autons',r'\bAutons?\b'),('Nestene',r'\bNestenes?\b')])   # Autons and Nestene added 21 Dec 2026 (The Dude)
CASTNEW=collections.OrderedDict([('The Mara',r'\b[Tt]he Mara\b'),('The Black Guardian',r'\bBlack Guardian\b'),('The White Guardian',r'\bWhite Guardian\b'),('Sutekh',r'\bSutekh\b')])
CASTSIDE={'The Mara':'foes','The Black Guardian':'foes','The White Guardian':'friends','Sutekh':'foes'}
ALL=collections.OrderedDict(list(MON.items())+list(CASTNEW.items()))
RX={n:re.compile(p) for n,p in ALL.items()}
TEXTMIN={'Time Lords':4,'Vampires':4,'The Silence':4,'The Mara':3}   # whole-story text count; default 3 (scene segments: one less)
def cnt(t): return {n:len(r.findall(t)) for n,r in RX.items()}
def add(a,b):
    for n,v in b.items(): a[n]=a.get(n,0)+v
ORD={1:'First',2:'Second',3:'Third',4:'Fourth',5:'Fifth',6:'Sixth',7:'Seventh',8:'Eighth',9:'Ninth',10:'Tenth',11:'Eleventh',12:'Twelfth',13:'Thirteenth',14:'Fourteenth',15:'Fifteenth'}
def mclass(m):
    m=(m or '').lower()
    if m in('audio','big finish','audio story'): return 'audio'
    if m in('tv','tv story','television'): return 'tv'
    if m.startswith('comic'): return 'comic'
    if m in('novel','prose','short story','novelisation','novella','annual'): return 'prose'
    if 'game' in m: return 'game'
    return m or '?'
def pclass(m): return mclass(m)
# ---------- sources
WIKI=pickle.load(open('/tmp/p6_wiki.pkl','rb'))
PG=collections.defaultdict(list)
for t,p in WIKI.items(): PG[nk(re.sub(r'\s*\(.*$','',t))].append(p)
TXT={}
for n,f in textfiles(): TXT.setdefault(nk(n),[]).append((n,f))
TC={}
def textinfo(f):
    if f not in TC:
        lines=[l.strip() for l in open(f,encoding='utf-8',errors='ignore') if l.strip()]
        TC[f]=(lines,[cnt(l) for l in lines])
    return TC[f]
BIO=collections.defaultdict(list)   # (doc,key,class) -> [(paragraph text counts, text)]
ORDNUM={v.lower():k for k,v in ORD.items()}
def lm(s): return re.sub(r'\[([^\]]*)\]\([^)]*(?:\([^)]*\))?[^)]*\)',r'\1',s)
for f in glob.glob(R+'input_data/markdown/*Doctor Biography.md'):
    d=ORDNUM.get(os.path.basename(f).split()[0].lower())
    if not d: continue
    for para in open(f,encoding='utf-8').read().split('\n\n'):
        tg=[urllib.parse.unquote(x).replace('_',' ') for x in re.findall(r'tardis\.fandom\.com/wiki/([^\s)]*(?:\([^)]*\))?)',para)]
        st=[x for x in tg if re.search(r'\((?:[^)]*story|novel|novelisation|webcast|comic|audio|TV|game)[^)]*\)$',x)]
        if not st or len(set(st))>2: continue
        txt=lm(para)+' '+' '.join(x for x in tg if x not in st)
        for x in set(st): BIO[(d,nk(re.sub(r'\s*\(.*$','',x)),pclass(re.search(r'\(([^)]*)\)$',x).group(1)))].append((cnt(txt),txt))
STOP=set('the and with from into over under that this their there where when after before released departs arrival arrives divergent timeline timelines headquarters remembered london earth tardis doctor part scene space station world planet city centre center island house road street ship base'.split())
def doc_of(path):
    m=re.search(r'doctor_(\d\d)',path); return int(m.group(1)) if m else None
def label(title):
    m=re.search(r'\((\d+[a-z]?)\.\s*(.*)\)?$',title)
    return m.group(2) if m else None
def tokens(lab):
    toks=[]
    for part in re.split(r'\s+[—–-]\s+|,|/|;|\(|\)',lab or ''):
        for w in re.findall(r"[A-Z][\w'’-]{3,}",part):
            if w.lower() not in STOP and not re.match(r'^\d',w): toks.append(w)
    return list(dict.fromkeys(toks))
def pick_pages(b,doc,multi,bc):
    cands=PG.get(nk(re.sub(r'\s*\(.*$','',b['title'])),[])
    if not cands: return [],''
    sm=[p for p in cands if pclass(p['medium'])==bc]
    ok=[p for p in sm if (doc in p['doctors']) or not p['doctors']] if doc else sm
    if ok: return ok[:1] if len(ok)==1 else ok,'same Doctor and medium'
    if multi and len(sm)==1: return sm,'multi-Doctor row, same medium'
    if doc is None and len(sm)==1: return sm,'same medium'
    ad=[p for p in cands if doc and doc in p['doctors'] and pclass(p['medium'])!=bc]
    if ad: return ad[:1],'adaptation: same Doctor, other medium (%s)'%ad[0]['medium']
    return [],''
def text_for(b,doc,multi,bc,pages):
    k=nk(re.sub(r'\s*\(.*$','',b['title'])); fs=TXT.get(k)
    if not fs or bc=='comic' or bc=='game': return None,''
    prose=[p for p in PG.get(k,[]) if pclass(p['medium'])=='prose']
    docok=any(doc in p['doctors'] for p in prose) if doc else bool(prose)
    if prose and not docok and not multi: return None,''
    n,f=fs[0]
    if '/target/' in f:
        tv=[p for p in PG.get(k,[]) if pclass(p['medium'])=='tv' and (doc in p['doctors'] or not doc)]
        if bc=='tv' and tv: return f,'Target novelisation text of the TV story'
        if bc=='prose': return f,'same medium'
        return None,''
    if bc=='prose': return f,'same Doctor and medium' if docok else 'prose text (no wiki prose page to check the Doctor)'
    if bc=='audio' and docok: return f,'adaptation: prose text of the same Doctor (audio beat)'
    return None,''
def main():
    beats=[]
    for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
        d=doc_of(p)
        for x in json.load(open(p,encoding='utf-8'))['beats']: beats.append((x,d,os.path.basename(p)))
    grp=collections.Counter(); allk=collections.defaultdict(list)
    for x,d,fn in beats:
        k=nk(re.sub(r'\s*\(.*$','',x['title'])); grp[(fn,k)]+=1; allk[k].append(fn)
    rows=[];mon_rows=[];cast_rows=[];GI=collections.defaultdict(list)
    for x,d,fn in beats:
        k=nk(re.sub(r'\s*\(.*$','',x['title'])); v=x['v2']; multi=bool(v.get('multiDoctorStory'))
        bc=mclass(v.get('media') or x.get('category'))
        lab=label(x['title']); scene_label=lab is not None or bool(v.get('splitFrom'))
        nsame=grp[(fn,k)]; multirow=multi and len(set(allk[k]))>1 and d is not None
        pages,pw=pick_pages(x,d,multi,bc); tf,tw=text_for(x,d,multi,bc,pages)
        toks=tokens(lab) if lab else []
        scope='whole story'; ev={}; srcs=[]; seg={'plot':0,'text':0,'bio':0}
        if scene_label or nsame>=2 or multirow:
            if toks: pat=re.compile('|'.join(re.escape(t) for t in toks))
            elif multirow and d: pat=re.compile(r'\b%s(?: Doctor)?\b'%ORD[d])
            else: pat=None
            located=False
        else: pat=None
        # wiki plot
        plot_total=0
        for p in pages:
            paras=p['paras']; plot_total+=len(paras)
            if pat and paras:
                hit=[i for i,(s,t) in enumerate(paras) if pat.search(t) or pat.search(s)]
                if hit and len(hit)<=0.8*len(paras) or (hit and len(paras)<=3):
                    for i in hit:
                        c=cnt(paras[i][1]); [ev.setdefault(n,{}).__setitem__('plot',ev.get(n,{}).get('plot',0)+c[n]) for n in c if c[n]]
                    seg['plot']+=len(hit); located=True; continue
            for s,t in paras:
                c=cnt(t); [ev.setdefault(n,{}).__setitem__('plot',ev.get(n,{}).get('plot',0)+c[n]) for n in c if c[n]]
            seg['plot']+=len(paras)
        # biography paragraphs (Doctor-specific)
        if d:
            for (c0,t) in BIO.get((d,k,bc),[])+(BIO.get((d,k,'prose'),[]) if bc=='audio' else []):
                if pat and not pat.search(t) and len(BIO.get((d,k,bc),[]))>1: continue
                seg['bio']+=1; [ev.setdefault(n,{}).__setitem__('bio',ev.get(n,{}).get('bio',0)+c0[n]) for n in c0 if c0[n]]
        # story text
        if tf:
            lines,lc=textinfo(tf); sel=None
            if pat:
                hit=[i for i,l in enumerate(lines) if pat.search(l)]
                if hit and len(hit)<=0.6*len(lines):
                    sel=set()
                    for i in hit: sel.update(range(max(0,i-2),min(len(lines),i+3)))
            idx=sorted(sel) if sel is not None else range(len(lines))
            tot={}
            for i in idx: add(tot,lc[i])
            seg['text']=len(idx)
            for n,vv in tot.items():
                if vv: ev.setdefault(n,{})['text']=vv
            text_scene=sel is not None
        else: text_scene=False
        scene_loc=(pat is not None) and ((seg['plot'] and located) or text_scene)
        if scene_label or nsame>=2 or multirow: scope='scene (located in the wiki plot or the text)' if scene_loc else 'story level (scene not located)'
        # infobox (story level only)
        if not (scene_label or nsame>=2 or multirow) or not scene_loc:
            for p in pages:
                t=' '.join(p['ib'].get(f,'') for f in('enemy','featuring','characters','villains','species','monsters','enemies','antagonists'))
                t+=' '+p.get('chars','')
                for n,c in cnt(t).items():
                    if c: ev.setdefault(n,{})['infobox']=ev.get(n,{}).get('infobox',0)+c
                for n,c in cnt(p.get('blurb','')).items():
                    if c: ev.setdefault(n,{})['blurb']=ev.get(n,{}).get('blurb',0)+c
        # beat fields
        ft=' '.join(str(x.get(f,'')) for f in('title','friends','foes','note','event','companions'))+' '+str(v.get('notes',''))
        for n,c in cnt(ft).items():
            if c: ev.setdefault(n,{})['fields']=c
        minq=lambda n:(TEXTMIN.get(n,3)-(1 if scene_loc else 0))
        got=[]
        for n,e in ev.items():
            if e.get('infobox',0)>=1 or e.get('plot',0)>=1 or e.get('bio',0)>=1 or e.get('blurb',0)>=1 or e.get('fields',0)>=1 or e.get('text',0)>=minq(n): got.append(n)
        mons=[n for n in MON if n in got]; newc=[n for n in CASTNEW if n in got]
        readsrc=bool(seg['plot'] or seg['bio'] or seg['text'] or any(p['ib'].get('enemy') or p['ib'].get('featuring') or p['blurb'] or p['chars'] for p in pages))
        srcs=[s for s,q in(('wiki plot',seg['plot']),('Doctor biography',seg['bio']),('story text',seg['text']),('wiki infobox',any('infobox' in e or 'blurb' in e for e in ev.values()))) if q]
        basis=('%s; page: %s; text: %s'%(scope,pages[0]['title'] if pages else 'none',tw or 'none'))
        evs='; '.join('%s [%s]'%(n,', '.join('%s %d'%(s,q) for s,q in ev[n].items())) for n in mons+newc)
        GI[(fn,k)].append(dict(i=len(rows),read=readsrc,loc=scene_loc,mons=mons,newc=newc,ev=evs,x=x))
        rows.append({'beat id':x['id'],'title':x['title'][:80],'file':fn,'media':v.get('media') or x.get('category',''),'scope':scope,'page':pw,'text':tw,'plot paras read':seg['plot'],'bio paras':seg['bio'],'text lines read':seg['text'],'analysed':'yes' if readsrc else 'no (no wiki plot, biography paragraph or text for this beat)','monsters':'; '.join(mons),'new cast':'; '.join(newc),'evidence':evs})
        rows[-1]['_basis']=basis; rows[-1]['_ev']={n:ev[n] for n in mons+newc}
    # beats with no source of their own copy the story-level tags of sibling beats (same Doctor file, same story), as for cast in pass 4
    for g,L in GI.items():
        pool=[m for m in L if m['read'] and not m['loc']]
        un=[n for n in list(MON)+list(CASTNEW) if any(n in m['mons'] or n in m['newc'] for m in pool)]
        for m in L:
            if m['read'] or not un: continue
            r=rows[m['i']]
            r['monsters']='; '.join(n for n in un if n in MON); r['new cast']='; '.join(n for n in un if n in CASTNEW)
            r['analysed']='yes (copied from a sibling beat)'; r['scope']='copied from a sibling beat of the same story (story level)'; r['_basis']=r['scope']; r['evidence']='copied; see the sibling beats'
            r['_ev']={n:{'sibling':1} for n in un}
    byid={x['id']:x for x,d,fn in beats}
    for r in rows:
        mons=[n for n in r['monsters'].split('; ') if n]; newc=[n for n in r['new cast'].split('; ') if n]
        if mons: mon_rows.append({'beat id':r['beat id'],'monsters':'; '.join(mons),'basis':r['_basis'],'evidence':r['evidence']})
        x=byid[r['beat id']]
        for n in newc:
            have=(x.get('friends','') or '')+';'+(x.get('foes','') or '')
            if n in have: continue
            cast_rows.append({'beat id':r['beat id'],'name':n,'side':CASTSIDE[n],'basis':r['_basis'],'evidence':'; '.join('%s %d'%(s,q) for s,q in r['_ev'].get(n,{}).items())})
        r.pop('_basis',None); r.pop('_ev',None)
    D=R+'docs/eyespider_combined_list/'
    def wr(f,rs):
        with open(D+f,'w',encoding='utf-8',newline='') as fh:
            w=csv.DictWriter(fh,list(rs[0].keys()),lineterminator='\r\n'); w.writeheader(); w.writerows(rs)
    wr('scene_analysis_v1.csv',rows); wr('pass6_monsters_v1.csv',mon_rows); wr('pass6_cast_additions_v1.csv',cast_rows)
    c=collections.Counter(); [c.update(r['monsters'].split('; ')) for r in mon_rows]
    print('beats',len(rows),'with monsters',len(mon_rows),'cast additions',len(cast_rows)); print(c.most_common())
    print(collections.Counter(r['scope'][:12] for r in rows)); print(collections.Counter(r['name'] for r in cast_rows))
if __name__=='__main__': main()
