# pass 3: text date recheck report (dry run; writes date_recheck_target_v1.csv only)
import sys,re,json,glob,csv,collections,os
sys.path.insert(0,'/home/claude/eyespider_scripts'); os.environ.setdefault('GL_REPO','/home/claude/af_wt')
import p3_text_dates as T,p2_pool
from p2_pool import nk,textfiles
texts=textfiles(); gold=T.wiki_gold(); m=T.train(gold,[t for t in texts if '/target/' not in t[1]])   # trained on the earlier texts only, so the Target texts are a clean test
TG={nk(n) for n,f in texts if '/target/' in f}
wf={}
for r in csv.DictReader(open('docs/eyespider_combined_list/pass2_fills_v1.csv',encoding='utf-8-sig')):
    if r['field']=='date' and r['source']=='fan wiki' and r['year']: wf[r['beat id']]=float(r['year'])
tk=collections.defaultdict(list)
for n,f in texts: tk[nk(n)].append((n,f))
R={k:(l[0][0],T.ranked(m,open(l[0][1],encoding='utf-8',errors='replace').read())) for k,l in tk.items()}
pool={b['id'] for b in p2_pool.pool() if b['pd']}
DOC=re.compile(r'^\(\d+(st|nd|rd|th) Doctor\)$')
out=[];cat=collections.Counter()
for p in sorted(glob.glob('data/doctor_*.json'))+['data/spinoffs.json','data/variants_apocrypha.json']:
    for x in json.load(open(p))['beats']:
        mdl=(x['v2'].get('media') or '').lower()
        if 'footnote' in mdl or mdl in('audio','comic'): continue
        par=re.search(r'\(.*$',x['title']); 
        if par and not DOC.match(par.group(0).strip()): continue       # scene beats and other sub-rows are not story-level
        k=nk(re.sub(r'\s*\(.*$','',x['title']))
        if k not in TG or k not in R or not R[k][1] or k=='untitled': continue
        n,rk=R[k]; top=rk[0]; sec=rk[1] if len(rk)>1 else (0,None,0)
        ispool=x['id'] in pool; cur=float(x['year']) if x.get('year') not in (None,'') else None; w=wf.get(x['id']); ty=top[1]
        conf='high' if (top[0]>=0.7 and top[2]>=3) else 'medium' if top[0]>=0.5 else 'low'   # high needs 3 or more mentions: one or two mentions are often background years
        if ispool:
            if w is not None and abs(w-ty)>1.5 and conf!='low': c='CONFLICT text v wiki (pool beat)'
            elif conf=='low': c='HELD (text evidence weak)'
            elif w is not None and abs(w-ty)<=1.5: c='text agrees with wiki fill'
            elif conf=='high': c='PROPOSE text-only date'
            else: c='HELD (text evidence medium)'
        else:
            if cur is not None and abs(cur-ty)>1.5 and conf=='high': c='CONFLICT text v existing (existing kept)'
            elif cur is not None and abs(cur-ty)<=1.5: c='text agrees with existing'
            else: c='HELD (text evidence weak or medium)'
        cat[c]+=1
        out.append([x['id'],x['title'],x.get('doctor') or '',x['v2'].get('media') or '','pool' if ispool else 'not pool',x.get('year'),'%s'%(int(w) if w is not None else ''),ty,'%.2f'%top[0],top[2],sec[1] or '','%.2f'%sec[0],conf,c,('%.1f'%abs(cur-ty)) if cur is not None else ''])
with open('docs/eyespider_combined_list/date_recheck_target_v1.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['beat id','title','doctor','media','pool','current year','wiki fill year','text top year','text top P(right)','text top mentions','text second year','text second P','confidence','outcome','gap to current (years)']); w.writerows(out)
print(len(out),'story-level beat rows from',len(R),'texts')
for k,v in cat.most_common(): print(v,k)
