# Stories set outside time and space / in dreams / entirely in the TARDIS (The Dude, 14 Dec 2026 13:14).
# No explicit wiki or text date -> outside time and dreams take the date of the previous story in the Doctor's master order;
# entirely-in-the-TARDIS stories take an interpolated date between the previous and next dated story.
# Usage (repo root): python3 -I p2_special_settings.py [--write]
import sys,os,glob,csv,json,re,collections
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_wiki
from p2_pool import stat,POOL_DATE
from p2_wiki import *
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
OUT=re.compile(r'^(?:Audio |Comic |Short |Prose )?stories set (?:outside time and space|entirely in the Time Vortex)$',re.I)
DREAM=re.compile(r'set in dreams$',re.I)
TARDIS=re.compile(r'^(?:\w+ )?stories set entirely in the TARDIS$',re.I)
def kind(cs):
    ks=set()
    for c in cs:
        if OUT.match(c): ks.add('out')
        elif DREAM.search(c): ks.add('dream')
        elif TARDIS.match(c): ks.add('tardis')
    return ks
fs=sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml'))
A=list(csv.DictReader(open(D+'pass2_assignments_v1.csv')))
own={(r['beat id'],r['field']) for r in A}; chas={(r['beat id'],r['field']) for r in A if r['owner']=='Chas'}
rows=list(csv.DictReader(open(D+'pass2_fills_v1.csv',encoding='utf-8')))
have={(r['beat id'],r['field']) for r in rows}
# all beats with order
beats={};groups=collections.defaultdict(list)
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']:
        v=x['v2']; yl=(x.get('yearLabel') or '').lower(); st=v.get('dateStatus','')
        ip=stat(st) in POOL_DATE or 'proxy' in yl or 'placeholder' in yl
        if v.get('dateStatus','').startswith('pass 2'): ip=False
        b=dict(id=x['id'],title=x['title'],year=x.get('year'),yl=x.get('yearLabel',''),pool=ip,order=v.get('masterOrder'),group=v.get('masterGroup'),st=st,file=os.path.basename(p),media=v.get('media',''))
        beats[b['id']]=b
        if b['order'] is not None and b['group']: groups[(b['file'],b['group'])].append(b)
for g in groups.values(): g.sort(key=lambda b:b['order'])
def real(b): return not b['pool'] and b['year'] is not None
W=load(fs);P=pool();M=match(W,P)
pc=collections.defaultdict(int)
for b in beats.values():
    if b['order'] is not None: pc[(b['file'],b['group'],b['title'].split(' (')[0])]+=1
out=[];skip=collections.Counter();seen=set()
for tier,t,ib,cs,b0 in M:
    ks=kind(cs)
    if not ks: continue
    if tier=='title': skip['title-only tier held']+=1; continue
    b=beats[b0['id']]
    if b['id'] in seen: continue
    if not b0['pd']: continue
    if b['order'] is None: skip['scene beat or unordered, held']+=1; continue
    if (b['id'],'date') not in own: skip['not in pass 2 assignments']+=1; continue
    if (b['id'],'date') in have: skip['already has a pass 2 date (explicit wiki date or period)']+=1; continue
    if p2_wiki.BAD.search(clean(ib.get('setting',''))) and date_from(clean(ib.get('setting',''))): pass
    st=clean(ib.get('setting',''))
    if date_from(st) or year_from_tags(cs) is not None or isinstance(period_from_setting(st),tuple) or period_from_tags(cs): skip['explicit wiki date or period (normal rule applies)']+=1; continue
    g=groups[(b['file'],[x for x in groups if x[0]==b['file'] and b in groups[x]][0][1])]
    i=g.index(b)
    prev=next((x for x in reversed(g[:i]) if real(x)),None); nxt=next((x for x in g[i+1:] if real(x)),None)
    k='tardis' if 'tardis' in ks and not ({'out','dream'}&ks) else 'out'
    if prev is None and nxt is None: skip['no dated neighbour']+=1; continue
    if k=='out':
        src=prev or nxt; y=src['year']
        lab='%s (set %s: date of the %s story, %s; Tardis Wiki category; plotting placeholder, not a story date)'%(('%.2f'%y).rstrip('0').rstrip('.'),'outside time and space' if 'out' in ks else 'in a dream','previous' if prev else 'next',src['title'][:40])
    else:
        if prev and nxt and nxt['year']>=prev['year']:
            f=(b['order']-prev['order'])/(nxt['order']-prev['order']); y=prev['year']+(nxt['year']-prev['year'])*f
            lab='%s (set entirely in the TARDIS: interpolated between %s and %s; Tardis Wiki category; plotting placeholder, not a story date)'%(('%.2f'%y).rstrip('0').rstrip('.'),prev['title'][:30],nxt['title'][:30])
        else:
            src=prev or nxt; y=src['year']
            lab='%s (set entirely in the TARDIS: date of the %s story, %s, neighbours not in date order; Tardis Wiki category; plotting placeholder)'%(('%.2f'%y).rstrip('0').rstrip('.'),'previous' if prev else 'next',src['title'][:40])
    y=round(y,2); seen.add(b['id'])
    note=prov_note(tier,ib,t,b0)+('; Chas row, filled by Clive from the wiki dump at The Dude\'s request (14 Dec 2026); Chas to double-check' if (b['id'],'date') in chas else '')
    out.append({'beat id':b['id'],'field':'date','location':'','y':'','year':str(y),'yearLabel':lab,'source':'fan wiki','listing':t+' (wiki dump)','level':'4','locator':'category tag %s; %s; match: %s'%(sorted(ks),ib.get('_src','?'),tier),'fuzzy':'no','band basis':'','note':note})
print('candidates',len(out),dict(skip),collections.Counter(tuple(sorted(kind(cs))) for t,ib,cs,tx in W if kind(cs)))
if '--write' in sys.argv:
    cols=list(rows[0].keys())
    w=csv.DictWriter(open(D+'pass2_fills_v1.csv','w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(rows+out);print('written',len(out))
else:
    for r in out[:25]: print(r['beat id'],'|',r['listing'][:40],'|',r['year'],'|',r['yearLabel'][:110])
