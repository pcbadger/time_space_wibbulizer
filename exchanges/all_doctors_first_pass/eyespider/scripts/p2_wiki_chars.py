# pass 2: date bearing from the century category of characters who appear only in a story (wiki "Nth century individuals" pages). Run from the repo root with python3 -I, after run_wiki_pass.py and a build.
import sys,os,re,csv,glob,collections
os.environ.setdefault('GL_REPO',os.getcwd())
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_wiki
from p2_wiki import *
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
PRIV=os.environ.get('GL_PRIVATE_TEXT','/home/claude/private_text_sources/')+'wiki_dumps/'
fs=sorted(glob.glob(PRIV+'*.xml'))
A=list(csv.DictReader(open(D+'pass2_assignments_v1.csv')))
allr={(r['beat id'],r['field']) for r in A}; chas={(r['beat id'],r['field']) for r in A if r['owner']=='Chas'}
W=load(fs);P=pool();M=match(W,P)
TRAV=re.compile(r"time travellers|Time Lords|inside the (?:Doctor|Master)'s TARDIS|Alternate timeline|companions|TARDIS pilots|time active",re.I)
CEN=re.compile(r'(\d{1,2})(?:st|nd|rd|th) century individuals')
def ibi(tx):
    m=re.search(r'\{\{Infobox Individual[^\n]*\n(.*?)\n\}\}',tx,re.S); d={}
    if not m: return d
    for line in m.group(1).split('\n'):
        mm=re.match(r'\|\s*([^=|]+?)\s*=\s*(.*)$',line)
        if mm: d[mm.group(1).strip().lower()]=mm.group(2).strip()
    return d
bystory=collections.defaultdict(lambda:collections.defaultdict(set));PY=collections.defaultdict(lambda:collections.defaultdict(set))
for f in fs:
    for t,ns,tx in pages(f):
        if ns!='0': continue
        cs=cats(tx); cn={int(m.group(1)) for c in cs for m in [CEN.fullmatch(c.strip())] if m}
        if not cn: continue
        if any(TRAV.search(c) for c in cs): continue   # time travellers (The Dude, 14 Dec 2026 12:29): their century is where they started, not where the story is
        ib=ibi(tx)
        if not ib: continue
        st=clean(ib.get('only','')) or (clean(ib.get('first','')) if not clean(ib.get('appearances','')).strip('{}appears ') else '')
        if st:
            bystory[st.strip()][t]|=cn
rows=list(csv.DictReader(open(D+'pass2_fills_v1.csv',encoding='utf-8')));have={(r['beat id'],r['field']) for r in rows}
cols=['beat id','field','location','y','year','yearLabel','source','listing','level','locator','fuzzy','band basis','note']
new=[];skip=collections.Counter()
for tier,t,ib,cs,b in M:
    if tier not in('doctor+title+media','doctor+title') or not b['pd'] or (b['id'],'date') in have: continue
    if (b['id'],'date') not in allr: continue
    ch=bystory.get(t)
    if not ch: skip['no characters tied only to this story']+=1; continue
    cn=set().union(*ch.values())
    if len(cn)!=1: skip['characters from several centuries']+=1; continue
    c=next(iter(cn)); lo,hi=(c-1)*100,c*100; mid=lo+50.0
    if b.get('year') is not None and lo<=b['year']<=hi: skip['pool value already inside that century']+=1; continue
    note=prov_note(tier,ib,t,b)+'; provisional: bearing only, from the century category of %d character(s) who appear only in this story (%s); not the story\'s own tag'%(len(ch),', '.join(sorted(ch)[:4]))
    if (b['id'],'date') in chas: note+='; Chas row, filled by Clive from the wiki dump at The Dude\'s request (14 Dec 2026); Chas to double-check'
    new.append({'beat id':b['id'],'field':'date','location':'','y':'','year':str(mid),'yearLabel':'the %s century (midpoint %.1f; character bearing: Tardis Wiki "%s century individuals" pages for characters who appear only in this story; story-level, scene not checked)'%('%d%s'%(c,'th' if 10<=c%100<=20 else {1:'st',2:'nd',3:'rd'}.get(c%10,'th')),mid,'%d'%c),'source':'fan wiki','listing':t+' (wiki dump, character pages)','level':'4','locator':'character pages in %s; match: %s'%(ib.get('_src','?'),tier),'fuzzy':'no','band basis':'','note':note}); have.add((b['id'],'date'))
print('character-century fills',len(new),dict(skip))
if '--write' in sys.argv:
    w=csv.DictWriter(open(D+'pass2_fills_v1.csv','w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(rows+new)
else:
    for r in new[:12]: print(r['beat id'],r['listing'][:40],r['year'],r['note'][-90:])
