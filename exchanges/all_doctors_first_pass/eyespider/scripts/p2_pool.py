# builds the pass 2 pool list (beat, statuses) from data/ and matches pool beats to the private text files
import glob,json,os,re,csv,difflib
import os,re,unicodedata
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
REPO=os.environ.get('GL_REPO',os.getcwd()).rstrip('/')+'/'  # run from the repo root, or set GL_REPO
P=os.environ.get('GL_PRIVATE_TEXT','/home/claude/private_text_sources/')  # outside git (copyright); set GL_PRIVATE_TEXT
def stat(s): return (s or '').split(':')[0].strip()
POOL_LOC=('inferred','placeholder','matched','existing (lead only)'); POOL_DATE=('inferred','placeholder','interpolated','matched','no date available')
def pool(repo=None):
    repo=repo or REPO
    PROV=set()
    for fn in ('pass2_fills_v1.csv','pass2_fills_chas_v1.csv'):
        fp=repo+'docs/eyespider_combined_list/'+fn
        if os.path.exists(fp):
            for r in csv.DictReader(open(fp,encoding='utf-8-sig')):
                if 'provisional' in r['note']: PROV.add((r['beat id'],r['field']))
    out=[]
    for p in sorted(glob.glob(repo+'data/doctor_*.json'))+[repo+'data/spinoffs.json',repo+'data/variants_apocrypha.json']:
        for x in json.load(open(p,encoding='utf-8'))['beats']:
            v=x['v2'];yl=(x.get('yearLabel') or '').lower()
            pl=stat(v.get('locationStatus')) in POOL_LOC
            pd=stat(v.get('dateStatus')) in POOL_DATE or 'proxy' in yl or 'placeholder' in yl
            p2l=v.get('locationStatus','').startswith('pass 2'); p2d=v.get('dateStatus','').startswith('pass 2')
            if p2l: pl=False
            if p2d: pd=False
            rev=[f for f,st in (('location',v.get('locationStatus','')),('date',v.get('dateStatus',''))) if st.startswith('pass 2 fuzzy') or (x['id'],f) in PROV]
            if pl or pd or rev: out.append(dict(review=rev,id=x['id'],file=os.path.basename(p),doctor=x.get('doctor') or x.get('series') or '',title=x['title'],media=v.get('media',''),loc=x['location'],y=x.get('y'),year=x.get('year'),yl=x.get('yearLabel',''),pl=pl,pd=pd,row=v.get('masterRow','')))
    return out
TARGET_TITLES={'The Abom':'The Abominable Snowmen','The Auton Invasion':'Spearhead from Space','The Cave Monsters':'Doctor Who and the Silurians','The Crusaders':'The Crusade','The Cybermen':'The Moonbase','The Daemons':'Doctor Who and the Dæmons','The Dinosaur Invasion':'Invasion of the Dinosaurs','The Doomsday Weapon':'Colony in Space','The Giant Robot':'Robot','The Loch Ness Monster':'Terror of the Zygons','The Space War':'Frontier in Space','The Threoctors':'The Three Doctors','The Zarbi':'The Web Planet','Planet o Peter Grimwade & British Broadcasting Corporation':'Planet of Fire'}
def textfiles():
    T=[]
    for f in glob.glob(P+'nov/*.txt')+glob.glob(P+'ss/*.txt')+glob.glob(P+'target/*.txt'):
        n=os.path.basename(f)[:-4].split('__',1)[1]
        n=re.sub(r'^\d+\s*-\s*','',n); n=re.sub(r'\s+-\s+[^-]+$','',n); n=re.sub(r'^Doctor Who - ','',n).replace('_',"'")
        n=TARGET_TITLES.get(n,n)   # Target Novelisations (uploaded 14 Dec 2026): some book titles differ from the TV story title
        T.append((n,f))
    return T
if __name__=='__main__':
    pl=pool(); print(len(pl), sum(x['pl'] for x in pl), sum(x['pd'] for x in pl))
    T=textfiles(); tk={nk(n):(n,f) for n,f in T}
    ex=[];fz=[]
    for b in pl:
        t=re.sub(r'\s*\(.*$','',b['title'])
        if nk(t) in tk: ex.append((b,tk[nk(t)]))
        else:
            c=difflib.get_close_matches(nk(t),list(tk),n=1,cutoff=0.88)
            if c and b['media'] in('Novel','Prose','Short story','Short Story'): fz.append((b,tk[c[0]]))
    print('exact',len(ex),'fuzzy',len(fz))
    json.dump([(b,t) for b,t in ex],open('/tmp/p2_exact.json','w'));json.dump([(b,t) for b,t in fz],open('/tmp/p2_fuzzy.json','w'))
    for b,t in ex[:100]: print(b['doctor'][:9],'|',b['title'][:45],'|',b['media'],'| L',int(b['pl']),'D',int(b['pd']),'|',t[0][:30])
