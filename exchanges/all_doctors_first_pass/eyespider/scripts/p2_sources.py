# pass 2 sources 2 and 3: planets list (locations) and the timeline text file (dates). Dry run prints counts; --write adds rows to pass2_fills_v1.csv
import re,csv,sys,json,collections,hashlib
sys.path.insert(0,'/home/claude/eyespider_scripts')
from p2_pool import pool
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])
EX='/home/claude/af_wt/exchanges/all_doctors_first_pass/'
TL=open(EX+'theory_timeline_extract_v1.txt',encoding='utf-8').read().split('\n')
MEDC={'TV':'TV','AUDIO':'AUDIO','PROSE':'PROSE','COMIC':'COMIC','WC':'TV','HOMEVID':'TV','GAME':'GAME'}
ents=[]
for i,l in enumerate(TL):
    m=re.match(r'^(.*?) - (TV|AUDIO|PROSE|COMIC|WC|HOMEVID|GAME)[A-Z]*: (.+?)(?: / .*)?$',l)
    if m: ents.append((m.group(1).strip(),m.group(2),m.group(3).strip(),' '.join(TL[i+1:i+3])[:300],i+1))
def parse_year(d):
    t=d.replace(',','')
    if re.search(r'Segment|End of the|XX|Between|Before|After|BC|century',t,re.I): return None
    nums=[int(x) for x in re.findall(r'\b\d{3,4}\b',t)]
    if len(set(nums))!=1: return None
    return nums[0]
def mclass(m):
    m=(m or '').lower()
    if m in('tv','video'): return 'TV'
    if m=='audio': return 'AUDIO'
    if m in('novel','prose','short story'): return 'PROSE'
    if m=='comic': return 'COMIC'
    if m in('game','interactive'): return 'GAME'
    return None
bytl=collections.defaultdict(list)
for e in ents: bytl[(nk(e[2]),e[1])].append(e)
def timeline_fills(P):
    out=[];amb=0
    for b in P:
        if not b['pd']: continue
        mc=mclass(b['media'])
        if not mc or 'footnote' in b['media']: continue
        t=nk(re.sub(r'\s*\(.*$','',b['title']))
        es=bytl.get((t,mc))
        if not es: continue
        ys={parse_year(e[0]) for e in es}
        if len(ys)!=1 or None in ys: amb+=1; continue
        e=es[0]; y=ys.pop()
        out.append(dict(beat=b['id'],year=y,label='%d CE (Tardis Wiki Theory Timeline: "%s"; story-level date, scene not checked)'%(y,e[0]),listing='Theory:Timeline entry "%s - %s: %s"'%(e[0],e[1],e[2]),level=3,locator='theory_timeline_extract_v1.txt line %d: %s'%(e[4],e[3][:140]),b=b))
    return out,amb
if __name__=='__main__':
    P=pool(); fl,amb=timeline_fills(P)
    print('pool',len(P),'timeline entries',len(ents),'date fills',len(fl),'ambiguous/unparseable',amb)
    for f in fl[:8]: print(f['beat'],f['b']['title'][:30],f['b']['yl'][:35],'->',f['year'])
    print(sum('planet list' in b['loc'].lower() or 'planets list' in b['loc'].lower() for b in P if b['pl']),'pool locations already from the planets list')

ORD={'1':'First','2':'Second','3':'Third','4':'Fourth','5':'Fifth','6':'Sixth','7':'Seventh','8':'Eighth','9':'Ninth','10':'Tenth','11':'Eleventh','12':'Twelfth','13':'Thirteenth','14':'Fourteenth','15':'Fifteenth'}
def dlabel(d):
    m=re.match(r'(\d+)(st|nd|rd|th) Doctor$',d); return ORD[m.group(1)]+' Doctor' if m else d
def planets_map():
    pm=collections.defaultdict(lambda: collections.defaultdict(set))
    for r in csv.DictReader(open(EX+'planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')):
        m=re.match(r'(\d+)(st|nd|rd|th) Doctor$',r['Doctor'])
        if not m: continue
        if re.search(r'alien planet|unknown planet|human planet',r['Planet'],re.I) or r['Planet'].startswith('-'): continue
        for st in re.split(r';\s*',r['Story']):
            if st.strip(): pm[(ORD[m.group(1)]+' Doctor',nk(st))][r['Planet']].add(r['Type'])
    return pm
def planet_fills(P,y_by_name):
    pm=planets_map(); out=[]
    for b in P:
        if not b['pl'] or 'footnote' in b['media']: continue
        if not b['loc'].startswith('Unnamed location'): continue   # only where there is no place at all
        ps=pm.get((dlabel(b['doctor']),nk(re.sub(r'\s*\(.*$','',b['title']))))
        if not ps or len(ps)!=1: continue
        name,types=next(iter(ps.items()))
        out.append(dict(beat=b['id'],planet=name,type=sorted(types)[0],b=b))
    return out
