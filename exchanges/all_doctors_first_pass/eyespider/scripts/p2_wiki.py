# pass 2 wiki-dump step: match wiki dump story pages to pool beats and propose date fills (run from the repo root; dump XML files are untrusted data, parsed with python -I)
import sys,os,re,csv,collections,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiki_parse
from wiki_parse import pages,infobox,clean,cats
from p2_pool import pool,nk
SUF={'audio story':'Audio','tv story':'TV','comic story':'Comic','short story':'Short story','novel':'Novel','novelisation':'Prose'}
def suffix_media(t):
    m=re.search(r'\(([^)]*)\)$',t); s=(m.group(1) if m else '').lower()
    for k,v in SUF.items():
        if s.endswith(k): return v
    return ''
DOC={'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,'eleventh':11,'twelfth':12,'thirteenth':13,'fourteenth':14,'fifteenth':15}
def doc_of_ib(v):
    m=re.search(r'(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth) doctor',clean(v).lower())
    return DOC[m.group(1)] if m else None
def doc_of_beat(b):
    m=re.search(r'doctor_(\d\d)',b['file']); return int(m.group(1)) if m else None
MON={m:i for i,m in enumerate('january february march april may june july august september october november december'.split())}
def date_from(st):
    s=clean(st)
    if len([x for x in s.split(';') if re.search(r'\d',x)])>1: return None   # several dated settings (a frame and a main story), not one date
    if re.search(r'century|millen|\bBC\b|BCE|\bAD\b|circa|c\.|~|\?|\d{4}s\b',s,re.I): return None
    ys=re.findall(r'(?<!\d)(\d{4})(?!\d)',s)
    if len(set(ys))!=1: return None
    y=int(ys[0])
    m=re.search(r'(\d{1,2})\s+('+'|'.join(MON)+r')\s+'+ys[0],s,re.I) or None
    if m: return y+(MON[m.group(2).lower()]+(int(m.group(1))-1)/31)/12,s
    m=re.search(r'('+'|'.join(MON)+r')\s+'+ys[0],s,re.I)
    if m: return y+(MON[m.group(1).lower()]+0.5)/12,s
    return y+0.5,s
def load(files):
    W=[];seen=set()
    for f in files:
        for t,ns,tx in pages(f):
            if ns=='0' and t not in seen and ('{{Infobox Story' in tx or suffix_media(t)):
                seen.add(t); ib=infobox(tx); ib['_src']='%s rev %s'%(os.path.basename(f),wiki_parse.LAST_REV.get(t,'?')); W.append((t,ib,cats(tx),tx))
    return W
def match(W,P):
    idx=collections.defaultdict(list)
    for b in P: idx[nk(re.sub(r'\s*\(.*$','',b['title']))].append(b)
    out=[]
    for t,ib,cs,tx in W:
        k=nk(re.sub(r'\s*\(.*$','',t))
        if k in ('untitled',''): continue   # 'Untitled' names many different stories: never matched on the title
        med=suffix_media(t); wd=doc_of_ib(ib.get('doctor',''))
        for b in idx.get(k,[]):
            bm=b['media'].lower(); same_media=bool(med) and (med.lower()==bm or (med=='Short story' and bm in('short story','prose')) or (med=='Prose' and bm=='prose') or (med=='Novel' and bm in('novel','prose')))
            same_doc=wd is not None and wd==doc_of_beat(b)
            tier=('doctor+title+media' if same_doc and same_media else 'doctor+title' if same_doc else 'title+media' if same_media else 'title')
            out.append((tier,t,ib,cs,b))
    return out
if __name__=='__main__':
    os.environ.setdefault('GL_REPO',os.getcwd())
    P=pool(); W=load(sys.argv[1:]); M=match(W,P)
    c=collections.Counter(m[0] for m in M); print('pages',len(W),'matches',len(M),dict(c))

BAD=re.compile(r'post-|pre-|alternate|parallel|dream|mind|simulat|virtual|\{\{|/|circa|approx|unknown|unspecified',re.I)
def year_from_tags(cs):
    """one 'Stories set in YYYY' tag, with every decade or century tag agreeing with it; otherwise None (more than one year means a likely split)"""
    ys=[int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in (\d{1,4})',c)] if m]
    ds=[int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in the (\d{3,4})s',c)] if m]
    cn=[int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in the (\d{1,3})(?:st|nd|rd|th) century',c)] if m]
    if len(set(ys))!=1: return None
    y=ys[0]
    if any(not(d<=y<d+10) for d in ds): return None
    if any(not((c-1)*100<y<=c*100) for c in cn): return None
    return y
def ordn(n): return '%d%s'%(n,'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th'))
def period_from_tags(cs):
    """no single year: one decade tag (century tag agreeing) -> decade midpoint; else one century tag -> century midpoint; several decades or centuries (a range) -> None. Returns (mid, lo, hi, text) """
    ds=sorted({int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in the (\d{3,4})s',c)] if m})
    cn=sorted({int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in the (\d{1,3})(?:st|nd|rd|th) century',c)] if m})
    if len(ds)==1 and len(cn)<=1 and (not cn or (cn[0]-1)*100<=ds[0]<=cn[0]*100-10): d=ds[0]; return d+5.0,d,d+9.99,'the %ds'%d
    if len(ds)==0 and len(cn)==1: c=cn[0]; return (c-1)*100+50.0,(c-1)*100+0.01,c*100,'the %s century'%ordn(c)
    return None
QUAL=re.compile(r'\b(early|mid|late|end of|beginning of|start of|turn of)\b|prehistor|\bBC\b|stone age|dawn of',re.I)
PER=re.compile(r'(?:the\s+)?(\d{1,3})(?:st|nd|rd|th)\s+century|(?:the\s+)?(\d{3,4})s\b',re.I)
def tags_consistent(cs,tp):
    """every 'Stories set in YYYY' tag lies inside the period tp=(mid,lo,hi,text); a story tagged 1066 and 1980 and the 30th century is a split story, not a 30th century story"""
    ys=[int(m.group(1)) for c in cs for m in [re.fullmatch(r'Stories set in (\d{1,6})',c)] if m]
    return all(tp[1]-0.5<=y<=tp[2]+0.5 for y in ys)
def period_from_setting(st):
    """one century or decade phrase, with or without a place ("Cornwall, 1970s"). Returns (mid,lo,hi,text); None if no period phrase;
    the string 'qualifier' if the setting narrows it (early/late/mid) or names prehistory; 'several' if it names more than one period or date."""
    ms=list(PER.finditer(st))
    rest=PER.sub(' ',st)
    yrs=set(re.findall(r'(?<![\d.])(\d{3,4})(?![\d])',rest))
    if len(ms)+len(yrs)>1: return 'several'
    if QUAL.search(st): return 'qualifier'
    if not ms: return None
    m=ms[0]
    if m.group(1): c=int(m.group(1)); return (c-1)*100+50.0,(c-1)*100+0.01,c*100,'the %s century'%ordn(c)
    d=int(m.group(2)); return d+5.0,d,d+9.99,'the %ds'%d
def within(a,b):
    """period a lies inside period b"""
    return a[1]>=b[1]-0.5 and a[2]<=b[2]+0.5
def _alldates(repo):
    import json
    A=[]
    for p in sorted(glob.glob(repo+'data/doctor_*.json'))+[repo+'data/spinoffs.json',repo+'data/variants_apocrypha.json']:
        for x in json.load(open(p,encoding='utf-8'))['beats']: A.append(x)
    return A
POOLSTAT=('interpolated','inferred','placeholder','matched','existing (lead only)')
def same_work_fills(M,owner_rows,repo):
    """a novelisation takes the date and place of the TV story it is a novelisation of (infobox 'novelisation of'), when that TV beat has a real, non-pool value and the novelisation beat is in the pool. Doctor+title tiers only."""
    A=_alldates(repo); out=[];skip=collections.Counter()
    tv=collections.defaultdict(list)
    for x in A:
        if (x.get('v2') or {}).get('media')=='TV': tv[nk(re.sub(r'\s*\(.*$','',x['title']))].append(x)
    for tier,t,ib,cs,b in M:
        nv=clean(ib.get('novelisation of',''))
        if not nv or tier not in('doctor+title+media','doctor+title'): continue
        cands=[x for x in tv.get(nk(re.sub(r'\s*\(.*$','',nv)),[]) if doc_of_beat({'file':x.get('doctor','')}) is not None or True]
        for field in ('date','location'):
            if (b['id'],field) not in owner_rows or not b['pd' if field=='date' else 'pl']: continue
            ok=[]
            for x in cands:
                v=x['v2']; st=(v.get('dateStatus' if field=='date' else 'locationStatus') or '').split(':')[0]
                lab=(x.get('yearLabel') or '').lower()
                if st in POOLSTAT or 'placeholder' in lab or 'proxy' in lab or st.startswith('no '): continue
                ok.append(x)
            if not ok: skip['no real TV value']+=1; continue
            vals={(x['year'] if field=='date' else x['y']) for x in ok}
            if len(vals)!=1: skip['TV beats disagree']+=1; continue
            x=ok[0]; note=prov_note(tier,ib,t,b)+'; same work: novelisation of "%s" (infobox "novelisation of"); value copied from TV beat %s'%(nv,x['id'])
            loc='' if field=='date' else re.split(r' \(|;',x['location'])[0]
            out.append({'beat id':b['id'],'field':field,'location':loc,'y':'' if field=='date' else str(x['y']),'year':str(x['year']) if field=='date' else '','yearLabel':('~%d CE (novelisation of the TV story %s; same date as that story)'%(round(x['year']),nv)) if field=='date' else '','source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'infobox "novelisation of"; %s; match: %s'%(ib.get('_src','?'),tier),'fuzzy':'no','band basis':'' if field=='date' else 'same place as the TV story beat %s'%x['id'],'note':note})
    return out,skip

HOLD_DATE={'NEW-1-014'}  # existing Jan/Feb 1994 dating; wiki gives year only
def date_fills(M,owner_rows):
    out=[];skip=collections.Counter()
    for tier,t,ib,cs,b in M:
        if tier=='title': skip['title-only tier held for review']+=1; continue
        if not b['pd']: continue
        if b['media'].lower().startswith('footnote'): skip['footnote row']+=1; continue
        if (b['id'],'date') not in owner_rows: skip['not Clive row']+=1; continue
        if b['id'] in HOLD_DATE: skip['held: wiki year only, existing date more precise']+=1; continue
        raw=re.sub(r'<br\s*/?>|&lt;br\s*/?&gt;',' / ',ib.get('setting',''))
        st=clean(raw)
        if BAD.search(st): skip['setting not a single plain date']+=1; continue
        d=date_from(st)
        src='infobox setting'; lab=None
        if not d:
            ty=year_from_tags(cs); pr=None; psrc='infobox setting'
            sp=period_from_setting(st)
            if sp=='qualifier': skip['held: setting narrows the period (early/late/mid) or names prehistory']+=1; continue
            if sp=='several': skip['held: setting names several periods or dates (range or split)']+=1; continue
            tp=period_from_tags(cs)
            if tp and not tags_consistent(cs,tp): skip['held: year tags fall outside the period tag (split or multi-era story)']+=1; continue
            if ty is not None:
                if sp and not (sp[1]<=ty<=sp[2]): skip['held: setting period and year tag disagree']+=1; continue
            elif sp and tp:
                if within(tp,sp): pr=tp; psrc='category tag'
                elif within(sp,tp): pr=sp
                else: skip['held: setting period and category tags disagree (conflict surfaced)']+=1; continue
            elif sp: pr=sp
            elif tp: pr=tp; psrc='category tag'
            else: skip['no single year or period']+=1; continue
            if pr:
                mid,lo,hi,txt=pr
                bear=None
                if txt=='the 20th century' and doc_of_ib(ib.get('doctor','')) in (2,3,4) and not re.search(r'prehistor|future|century|\d{3,4}',re.sub(r'20th century','',clean(ib.get('setting','')),flags=re.I)):
                    cp=clean(' '.join(v for k,v in ib.items() if k.startswith(('companions','featuring'))))
                    if re.search(r'Liz Shaw',cp): bear=(1970.0,1969,1971,'Liz Shaw bearing: Liz worked with UNIT and the Doctor in 1970')
                    elif re.search(r'Jo Grant',cp): bear=(1972.0,1971,1974,'Jo Grant bearing: Jo worked with UNIT 1971 to 1973')
                    elif re.search(r'Sarah Jane|Sarah\b',cp) and doc_of_ib(ib.get('doctor',''))>=3: bear=(1975.0,1974,1977,'Sarah Jane bearing: the Doctor met Sarah in 1974, so 1974 or later; Fourth Doctor era 1975 plotted')
                if bear: mid,lo,hi,txt=bear[0],bear[1],bear[2],'the 20th century, '+bear[3]
                if b.get('year') is not None and lo<=b['year']<=hi: skip['pool value already inside the wiki period (kept)']+=1; continue
                d=(mid,None); src=psrc
                ev='infobox setting' if psrc=='infobox setting' else 'category "Stories set in %s"'%txt
                lab='%s (midpoint %.1f; Tardis Wiki %s; period only, plotting proxy; story-level, scene not checked)'%(txt,mid,ev)
            else:
                d=(ty+0.5,None); src='category tag'; lab='%d CE (Tardis Wiki category "Stories set in %d"; year only, midpoint used; story-level, scene not checked)'%(ty,ty)
        y=round(d[0],2)
        note=prov_note(tier,ib,t,b)
        out.append({'beat id':b['id'],'field':'date','location':'','y':'','year':str(y),'yearLabel':lab or '%s (Tardis Wiki dump infobox setting: "%s"; story-level, scene not checked)'%(str(int(y))+' CE',d[1]),'source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'%s; %s; match: %s'%(src,ib.get('_src','?'),tier),'fuzzy':'no','band basis':'','note':note})
    return out,skip

RANK={'doctor+title+media':0,'doctor+title':1,'title+media':2}
AMBIG=[]
def best(F):
    # one fill per (beat, field): keep the best match tier; two different values at the same best tier = ambiguous, held (listed in AMBIG)
    d={};amb=set()
    val=lambda r:(r['year'],r['location'],r['y'])
    for r in F:
        k=(r['beat id'],r['field']); t=RANK.get(r['locator'].split('match: ')[-1],9)
        if k not in d or t<d[k][0]: d[k]=(t,r); amb.discard(k)
        elif t==d[k][0] and val(r)!=val(d[k][1]): amb.add(k)
    AMBIG.extend(sorted(amb))
    return [v[1] for k,v in d.items() if k not in amb]

GENERIC=re.compile(r'^(earth|space|spaceship|the tardis|tardis|space station|human colony|earth colony|colony|a planet|planet|unknown|unspecified|grey space|the future|future|vortex|the vortex)$',re.I)
REST=re.compile(r'^(?:\s*,?\s*(?:\d{1,2}\s+)?(?:(?:january|february|march|april|may|june|july|august|september|october|november|december)\s*)?(?:\d{3,4}s?|(?:\d{1,2}(?:st|nd|rd|th))\s+century|(?:early|mid|late)?\s*\d{1,2}(?:st|nd|rd|th)\s+century)?(?:\s*[-–]\s*\d{1,4})?\s*)*$',re.I)
def known_places(data_glob):
    import glob,json,statistics
    POOLSTAT=('inferred','placeholder','matched','existing (lead only)')
    tok=collections.defaultdict(list)
    for p in data_glob:
        for x in json.load(open(p,encoding='utf-8'))['beats']:
            st=x['v2'].get('locationStatus','')
            if st.split(':')[0] in POOLSTAT or st.startswith('no ') or st.startswith('pass 2'): continue
            for t in re.split(r'\s+—\s+|,|\(|\)|;|/',x['location']):
                t=t.strip()
                if 3<=len(t)<=40 and not re.search(r'unnamed|unknown',t,re.I): tok[t.lower()].append(x['y'])
    return tok
GZ=None
def location_fills(M,owner_rows,tok):
    import statistics
    out=[];skip=collections.Counter()
    for tier,t,ib,cs,b in M:
        if tier=='title': skip['title-only tier held for review']+=1; continue
        if not b['pl']: continue
        if b['media'].lower().startswith('footnote'): skip['footnote row']+=1; continue
        if (b['id'],'location') not in owner_rows: skip['not in this owner set']+=1; continue
        st=clean(re.sub(r'<br\s*/?>|&lt;br\s*/?&gt;',' / ',ib.get('setting','')))
        if not st or BAD.search(st) or re.search(r'\band\b|&',st,re.I): skip['setting not a single place']+=1; continue
        first=re.split(r',|\(',st)[0].strip(); rest=st[len(first):]
        if GENERIC.match(first) or not REST.match(rest): skip['generic place or extra text']+=1; continue
        ys=tok.get(first.lower()); basis=None
        if GZ and first.lower() in GZ and GZ[first.lower()][0]<0:
            band,y,gb=GZ[first.lower()]; basis='gazetteer_v1: '+gb; ys=None
        if ys and basis is None:
            bc=collections.Counter(int(y) for y in ys); band,cnt=bc.most_common(1)[0]
            if cnt/len(ys)>=0.75:
                y=round(statistics.median([v for v in ys if int(v)==band]),2); basis='same place as %d sourced beat(s) already placed (median y of the main band; %d of %d in that band)'%(len(ys),cnt,len(ys))
        if basis is None and GZ and first.lower() in GZ:
            band,y,gb=GZ[first.lower()]; basis='gazetteer_v1: '+gb
        if basis is None: skip['place not placed (not in data or gazetteer)' if not ys else 'place sits in two bands']+=1; continue
        note=prov_note(tier,ib,t,b)
        out.append({'beat id':b['id'],'field':'location','location':first,'y':str(y),'year':'','yearLabel':'','source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'infobox setting: "%s"; %s; match: %s'%(st,ib.get('_src','?'),tier),'fuzzy':'no','band basis':basis,'note':note})
    return out,skip

SAME_WORK={'V2-EIGHTH-0242':'The Dude, 14 Dec 2026 09:56: The Chimes of Midnight is an audio story with a novel adaptation; this row is the novel adaptation'}
def prov_note(tier,ib,t,b):
    """provenance note: separates a blank infobox Doctor (unknown) from an explicit different Doctor, and a different medium"""
    wd=doc_of_ib(ib.get('doctor',''))
    n='wiki page "%s" (%s); infobox doctor: %s'%(t,ib.get('_src','?'),clean(ib.get('doctor','')) or 'blank')
    if tier=='title+media':
        if wd is None: n+='; provisional: infobox Doctor is blank (unknown), so the Doctor is not confirmed (same title and media only)'
        else: n+='; provisional: page is for a different Doctor than this row (same title and media)'
    elif tier=='doctor+title' and b['id'] in SAME_WORK: n+='; same work confirmed (%s)'%SAME_WORK[b['id']]
    elif tier=='doctor+title':
        n+='; provisional: medium differs (row is %s, page is %s); same work not confirmed'%(b['media'],suffix_media(t) or 'unknown')
    elif tier=='doctor+title+media' and False: pass
    return n
