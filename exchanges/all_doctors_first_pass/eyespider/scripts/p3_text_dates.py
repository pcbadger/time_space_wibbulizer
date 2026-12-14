# pass 3 (recheck): every year candidate in a story text with context features, ranked; evaluated against wiki settings. No data writes.
import re,sys,os,glob,json,collections,csv
sys.path.insert(0,'/home/claude/eyespider_scripts')
os.environ.setdefault('GL_REPO','/home/claude/af_wt')
import wiki_parse
from p2_pool import nk,textfiles
W2N={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20}
MON='january|february|march|april|may|june|july|august|september|october|november|december'
NUM=re.compile(r'(?<![\d.,£$#/-])(\d{3,4})(?![\d,.]?\d)(?!\s*(?:miles|metres|meters|feet|years|men|people|words|km|kilos|kg|lbs|pounds|degrees|hours|days|light|rpm|volts|credits|dollars|cc|ft|mph))')
WORDY=re.compile(r'\b(nineteen|eighteen|seventeen|sixteen|fifteen|twenty)[ -](ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|oh[- ]\w+)(?:[ -](one|two|three|four|five|six|seven|eight|nine))?\b',re.I)
CUE=re.compile(r'(the year|year of|in the year|anno domini|\bA\.?D\.?\s*$|\bC\.?E\.?\b|dated|date:|it was|it is|now|\bon the \w+ of \w+ ?$|(?:'+MON+r')\s+\d{0,2},?\s*$|(?:'+MON+r')\s*$)',re.I)
BOIL=re.compile(r'(copyright|©|first published|published (?:in|by)|reprinted|isbn|printed|all rights reserved|bbc books|virgin publishing|big finish|originally broadcast|first broadcast|edition|illustrat|cover|typeset|produced by|series produced|written by|dedicat|acknowledg)',re.I)
def cands(tx):
    n=len(tx); out=[]
    for m in NUM.finditer(tx):
        y=int(m.group(1))
        if not (100<=y<=9999) or (y<1000 and not re.search(r'\bA\.?D\.?\s*$',tx[max(0,m.start()-8):m.start()])): continue
        pre=tx[max(0,m.start()-45):m.start()]; post=tx[m.end():m.end()+25]
        if BOIL.search(tx[max(0,m.start()-160):m.end()+160]): continue
        if re.match(r'\s*(?:[,.]\d|\))',post) and y<1500: continue
        cue=bool(CUE.search(pre)); mon=bool(re.search(r'(?:'+MON+r')[ ,]*\d{0,2}[ ,]*$',pre,re.I)) or bool(re.search(r'\b\d{1,2}(?:st|nd|rd|th)? (?:'+MON+r')[ ,]*$',pre,re.I))
        out.append((y,m.start()/n,cue,mon,bool(re.search(r'\b(in|of|since|until|by|from|during|around|circa|c\.)\s*$',pre,re.I))))
    for m in WORDY.finditer(tx):
        a,b,c=m.group(1).lower(),m.group(2).lower(),(m.group(3) or '').lower()
        try:
            hi={'nineteen':19,'eighteen':18,'seventeen':17,'sixteen':16,'fifteen':15,'twenty':20}[a]
            tens={'ten':10,'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
            if b.startswith('oh'): lo=W2N.get(re.split(r'[- ]',b)[1],0)
            else: lo=tens[b]+(W2N.get(c,0) if c else 0)
        except Exception: continue
        y=hi*100+lo; 
        if 1000<=y<=2999 and not BOIL.search(tx[max(0,m.start()-160):m.end()+160]): out.append((y,m.start()/n,False,False,True))
    return out
def features(cs):
    d=collections.defaultdict(lambda: dict(n=0,first=1.0,cue=0,mon=0,prep=0,head=0))
    for y,pos,cue,mon,prep in cs:
        f=d[y]; f['n']+=1; f['first']=min(f['first'],pos); f['cue']+=cue; f['mon']+=mon; f['prep']+=prep; f['head']+=pos<0.04
    return d
def score(y,f,all_):
    s=f['n']+3*f['cue']+2*f['mon']+4*f['head']+0.5*f['prep']
    s+=0.6*sum(g['n'] for yy,g in all_.items() if yy!=y and abs(yy-y)<=1)   # neighbours of the same year (cluster)
    return s
def rank(tx):
    d=features(cands(tx))
    return sorted(((score(y,f,d),y,f) for y,f in d.items()),key=lambda t:-t[0])

# ---------------- learned ranking (trained on wiki single-year settings of novels and short stories) ----------------
import numpy as np
def fvec(y,v,d,tot,mx):
    nb=sum(g['n'] for yy,g in d.items() if yy!=y and abs(yy-y)<=1)
    return [np.log1p(v['n']),v['n']/mx,v['cue']>0,v['mon']>0,v['prep']/v['n'],v['head']>0,v['first'],np.log1p(nb),y>2030,y<1500,1900<=y<=2030,np.log1p(tot)]
def text_feats(tx):
    d=features(cands(tx))
    if not d: return d,[],[]
    tot=sum(v['n'] for v in d.values()); mx=max(v['n'] for v in d.values()); ys=sorted(d)
    return d,ys,[fvec(y,d[y],d,tot,mx) for y in ys]
def wiki_gold():
    gold={}
    for f in glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml'):
        for t,ns,tx in wiki_parse.pages(f):
            if ns!='0' or '{{Infobox Story' not in tx or not re.search(r'\((novel|short story)\)$',t): continue
            s=wiki_parse.clean(wiki_parse.infobox(tx).get('setting','')); ys=set(re.findall(r'\b(\d{4})\b',s))
            if len(ys)==1 and ';' not in s: gold[nk(re.sub(r'\s*\(.*$','',t))]=int(ys.pop())
    return gold
def train(gold,texts):
    from sklearn.linear_model import LogisticRegression
    X=[];Y=[]
    for name,f in texts:
        k=nk(name)
        if k not in gold: continue
        d,ys,F=text_feats(open(f,encoding='utf-8',errors='replace').read())
        for y,fv in zip(ys,F): X.append(fv);Y.append(abs(y-gold[k])<=1)
    return LogisticRegression(C=1,max_iter=500).fit(np.array(X,float),np.array(Y))   # unweighted: absolute probability (checked: P>=0.7 is right 94% of the time, leave-one-text-out)
def ranked(model,tx):
    d,ys,F=text_feats(tx)
    if not ys: return []
    p=model.predict_proba(np.array(F,float))[:,1]
    return sorted(zip(p,ys,[d[y]['n'] for y in ys]),reverse=True)
