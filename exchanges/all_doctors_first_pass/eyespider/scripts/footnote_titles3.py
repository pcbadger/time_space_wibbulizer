import csv,re,glob,json,pickle,unicodedata,os
from collections import Counter,defaultdict
exec(open('/home/claude/eyespider_scripts/footnote_titles2.py').read().split("if __name__")[0])
AF='/home/claude/af_wt/'
ORDW=ORD+[]
code2doc={'%02d'%(i+1):ORD[i]+' Doctor' for i in range(15)}; code2doc.update({'WD':'War Doctor','FD':'Fugitive Doctor'})
ord2doc={str(i+1)+s:ORD[i]+' Doctor' for i,s in enumerate(['st','nd','rd']+['th']*12)}
mine=defaultdict(set)   # (nk,doctor)->origins
for a in csv.DictReader(open(AF+'input_data/doctor_appearances_all.csv',encoding='utf-8-sig')):
    mine[(nk(a['Title']),a['Doctor'])].add('appearances list')
for f in glob.glob(AF+'data/doctor_*.json'):
    for b in json.load(open(f))['beats']:
        m=re.match(r'(\d+(?:st|nd|rd|th)) Doctor$',b['doctor']); d=ord2doc.get(m.group(1)) if m else b['doctor']
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',b['title']).strip()
        mine[(nk(t),d)].add('app JSON')
D=AF+'exchanges/all_doctors_first_pass/'
for code in list(code2doc):
    fs=glob.glob(D+'doctor_%s_first_pass_v*.csv'%code)
    if not fs: continue
    f=max(fs,key=lambda p:int(re.search(r'_v(\d+)',p).group(1)))
    if code=='FD': pass
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',r['title']).strip()
        mine[(nk(t),code2doc[code])].add('first-pass')
# main-row index: (nk story, doctor) -> list of (source)
mainidx=defaultdict(list)
for x in main:
    st=x['story_title'] or x['title']
    for p in {st}|set(st.split(' / ')): mainidx[(nk(p),x['doctor'])].append(x['source'])
out=[];fncount=Counter();
for d in info:
    if d['target']:
        tg=d['target']; d['sid']=(nk(tg['story_title'] or tg['title']),tg['source'])
        fncount[(d['row']['doctor'],d['sid'])]+=1
for d in info:
    x=d['row']; doc=x['doctor']; notes=[]
    if d['status']=='blank': notes.append('no linked story')
    elif d['status']=='multi': notes.append('several linked stories')
    else:
        tg=d['target']
        if tg is None:
            d['notes']=['linked story not found elsewhere in the file']; continue
        if d['status']=='anchor_title_differs': notes.append('link title differs from the story at that link: '+(tg['story_title']))
        if d['status']=='title_only': notes.append('link anchor not found; matched by title only')
        sid=d['sid']
        # same doctor already has this story in main rows
        if (nk(tg['story_title'] or tg['title']),doc) in mainidx and any(True for _ in mainidx[(nk(tg['story_title'] or tg['title']),doc)]):
            notes.append('DUPLICATE: this Doctor already has a main row for this story')
        if fncount[(doc,sid)]>1: notes.append('REPEAT: %d footnote rows for same Doctor and story'%fncount[(doc,sid)])
        srcs={s for s in mainidx_titles.get(nk(d['title']),set())} if False else None
        same=[y for y in bytitle.get(nk(d['title']),[])]
        if len({(y['source'],y['anchor_id'] or y['Publication']) for y in same})>1 and d['status']!='no_target':
            notes.append('TITLE SHARED by %d different main stories'%len({(y['source'],y['Publication']) for y in same}))
        if mine.get((nk(d['title']),doc)): notes.append('in my data: '+'+'.join(sorted(mine[(nk(d['title']),doc)])))
        elif doc in ORD_DOCS if False else doc.endswith('Doctor'): notes.append('NOT in my data for this Doctor')
    d['notes']=notes
pickle.dump((rows,info),open('/tmp/fn/info2.pkl','wb'))
c=Counter()
for d in info:
    for n in d['notes']:
        c[n.split(':')[0].split(' (')[0][:40]]+=1
print(c)
