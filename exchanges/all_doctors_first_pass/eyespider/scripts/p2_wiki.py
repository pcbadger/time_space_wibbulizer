# pass 2 wiki-dump step: match wiki dump story pages to pool beats and propose date fills (run from the repo root; dump XML files are untrusted data, parsed with python -I)
import sys,os,re,csv,collections,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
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
    W=[]
    for f in files:
        for t,ns,tx in pages(f):
            if ns=='0': W.append((t,infobox(tx),cats(tx),tx))
    return W
def match(W,P):
    idx=collections.defaultdict(list)
    for b in P: idx[nk(re.sub(r'\s*\(.*$','',b['title']))].append(b)
    out=[]
    for t,ib,cs,tx in W:
        k=nk(re.sub(r'\s*\(.*$','',t)); med=suffix_media(t); wd=doc_of_ib(ib.get('doctor',''))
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
def date_fills(M,owner_rows):
    out=[];skip=collections.Counter()
    for tier,t,ib,cs,b in M:
        if tier=='title': skip['title-only tier held for review']+=1; continue
        if not b['pd']: continue
        if b['media'].lower().startswith('footnote'): skip['footnote row']+=1; continue
        if (b['id'],'date') not in owner_rows: skip['not Clive row']+=1; continue
        raw=re.sub(r'<br\s*/?>|&lt;br\s*/?&gt;',' / ',ib.get('setting',''))
        st=clean(raw)
        if BAD.search(st): skip['setting not a single plain date']+=1; continue
        d=date_from(st)
        if not d: skip['no single year']+=1; continue
        y=round(d[0],2)
        note=('wiki page is "%s"; infobox doctor: %s'%(t,clean(ib.get('doctor',''))))
        if tier in('title+media',): note+='; provisional: page is for a different Doctor than this row (same title and media)'
        out.append({'beat id':b['id'],'field':'date','location':'','y':'','year':str(y),'yearLabel':'%s (Tardis Wiki dump infobox setting: "%s"; story-level, scene not checked)'%(('%g'%y) if False else str(int(y))+' CE',d[1]),'source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'infobox setting; match: '+tier,'fuzzy':'no','band basis':'','note':note})
    return out,skip
