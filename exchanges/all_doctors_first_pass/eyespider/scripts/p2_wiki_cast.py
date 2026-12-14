# pass 2 cast from wiki dump infoboxes (companions, featuring, enemy), matched to cast_list.csv; run from the repo root with python3 -I
import sys,os,re,csv,json,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GL_REPO',os.getcwd())
from p2_wiki import *
from p2_cast import CP,side
D=os.environ['GL_REPO']+'/docs/eyespider_combined_list/'
beats={}
for p in sorted(glob.glob(os.environ['GL_REPO']+'/data/doctor_*.json'))+[os.environ['GL_REPO']+'/data/spinoffs.json',os.environ['GL_REPO']+'/data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']: beats[x['id']]=x
prior=collections.Counter()
for x in beats.values():
    s_=' ; '.join(filter(None,[x.get('companions') or '',x.get('friends') or '']))
    if not s_: continue
    g=x.get('doctor') or x.get('series') or ''
    for n,ps in CP.items():
        if any(re.search(r'(?<![\w])'+re.escape(q)+r'(?![\w])',s_) for q in ps): prior[(g,n)]+=1
def names(text,g):
    out=[]
    for n,ps in CP.items():
        if any(re.search(r'(?<![\w\'’-])'+re.escape(q)+r'(?![\w-])',text) for q in ps):
            if side[n]=='foes' or prior[(g,n)]>=2: out.append(n)
    return out
if __name__=='__main__':
    files=sorted(glob.glob(os.environ.get('GL_PRIVATE_TEXT','/home/claude/private_text_sources/')+'wiki_dumps/*.xml'))
    W=load(files)
    # all beats count, not just the date/location pool: cast is filled wherever friends and foes are both blank
    allp=[dict(id=b['id'],file=('doctor_%02d.json'%b['v2'].get('doctorIndex',0)) if False else '',doctor=b.get('doctor') or b.get('series') or '',title=b['title'],media=b['v2'].get('media',''),pl=0,pd=0,row=b['v2'].get('masterRow','')) for b in beats.values()]
    # recover file for doctor index
    fmap={}
    for p in sorted(glob.glob(os.environ['GL_REPO']+'/data/*.json')):
        for x in json.load(open(p,encoding='utf-8')).get('beats',[]): fmap[x['id']]=os.path.basename(p)
    for b in allp: b['file']=fmap.get(b['id'],'')
    M=match(W,allp)
    A={r['beat id'] for r in csv.DictReader(open(D+'pass2_assignments_v1.csv'))}   # beats in the pinned pass 2 pool (any field)
    existing={r['beat id'] for r in csv.DictReader(open(D+'pass2_cast_v1.csv',encoding='utf-8'))}
    chas={r['beat id'] for r in csv.DictReader(open(D+'pass2_assignments_v1.csv')) if r['field']=='cast' and r['owner']=='Chas'}
    out={};skip=collections.Counter()
    for tier,t,ib,cs,b in M:
        x=beats[b['id']]
        if tier=='title': skip['title-only']+=1; continue
        if b['id'] not in A: skip['outside the pass 2 pool (The Dude 09:56: do not populate every blank-cast beat)']+=1; continue
        if x.get('friends') or x.get('foes') or b['id'] in existing: skip['has cast already']+=1; continue
        if b['media'].lower().startswith('footnote'): skip['footnote row']+=1; continue
        g=b['doctor']
        fr=names(clean(ib.get('companions',''))+' ; '+clean(ib.get('featuring','')),g)
        fo=names(clean(ib.get('enemy','')),g)
        fr=[n for n in fr if side[n]=='friends']; fo=[n for n in dict.fromkeys(fo+[n for n in names(clean(ib.get('featuring','')),g) if side[n]=='foes'])]
        if not fr and not fo: skip['no cast-list names']+=1; continue
        note='story-level lead from the wiki infobox, not scene-checked; '+prov_note(tier,ib,t,b)
        if b['id'] in chas: note+='; Chas row, filled by Clive at The Dude\'s request (14 Dec 2026); Chas to double-check'
        r={'beat id':b['id'],'friends':'; '.join(fr),'foes':'; '.join(fo),'source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'infobox companions/featuring/enemy; %s; match: %s'%(ib.get('_src','?'),tier),'note':note}
        if b['id'] not in out or RANK.get(tier,9)<RANK.get(out[b['id']]['locator'].split('match: ')[-1],9): out[b['id']]=r
    rows=list(csv.DictReader(open(D+'pass2_cast_v1.csv',encoding='utf-8')))
    cols=['beat id','friends','foes','source','listing','level','locator','note']
    rows+=list(out.values())
    if '--write' in sys.argv:
        w=csv.DictWriter(open(D+'pass2_cast_v1.csv','w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(rows)
    print(len(out),dict(skip),'Chas rows',sum(1 for k in out if k in chas))
    for r in list(out.values())[:12]: print(r['beat id'],'|',r['listing'][:30],'|',r['friends'][:45],'|',r['foes'])
