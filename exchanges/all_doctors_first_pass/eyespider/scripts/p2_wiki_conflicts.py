# audit only (changes nothing): beats whose existing, non-pool date lies outside the date the wiki gives for the same story.
# Run from the repo root: python3 -I p2_wiki_conflicts.py  -> docs/eyespider_combined_list/wiki_date_conflicts_v1.csv
import sys,os,glob,csv,json,collections
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_wiki
from p2_pool import stat,POOL_DATE
from p2_wiki import *
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
fs=sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml'))
P=[]
for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']:
        v=x['v2']; yl=(x.get('yearLabel') or '').lower(); ds=v.get('dateStatus','')
        pd=stat(ds) in POOL_DATE or 'proxy' in yl or 'placeholder' in yl
        P.append(dict(id=x['id'],file=os.path.basename(p),doctor=x.get('doctor') or '',title=x['title'],media=v.get('media',''),year=x.get('year'),yl=x.get('yearLabel',''),pd=pd,ds=ds,dsrc=v.get('dateSource','') or '',p2=ds.startswith('pass 2')))
M=match(load(fs),P)
out=[];seen=set()
for tier,t,ib,cs,b in M:
    if tier=='title' or b['pd'] or b['p2'] or b['year'] is None or b['id'] in seen: continue
    st=clean(re.sub(r'<br\s*/?>',' / ',ib.get('setting','')))
    if BAD.search(st): continue
    d=date_from(st); lo=hi=None;kind=None
    if d: lo=hi=d[0];kind='year'
    else:
        ty=year_from_tags(cs); sp=period_from_setting(st)
        if sp in('qualifier','several'): continue
        if ty is not None: lo=hi=ty+0.5;kind='year tag'
        else:
            tpp=period_from_tags(cs)
            if tpp and not tags_consistent(cs,tpp): continue
            pr=sp or tpp
            if pr: lo,hi=pr[1],pr[2];kind='period '+pr[3]
    if lo is None: continue
    if kind=='year' or kind=='year tag':
        if abs(b['year']-lo)<=1.0: continue
    elif lo<=b['year']<=hi: continue
    seen.add(b['id'])
    out.append([b['id'],b['title'],b['media'],b['year'],b['yl'][:60],b['ds'],b['dsrc'][:60],t,kind,round(lo,2),round(hi,2),tier,ib.get('_src','')])
w=csv.writer(open(D+'wiki_date_conflicts_v1.csv','w',newline='',encoding='utf-8'));w.writerow(['beat id','beat title','media','existing year','existing yearLabel','dateStatus','dateSource','wiki page','wiki gives','wiki from','wiki to','match tier','dump and revision'])
w.writerows(out);print('conflicts',len(out),collections.Counter(r[5][:30] for r in out).most_common(8))
