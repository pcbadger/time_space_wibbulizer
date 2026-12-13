import csv,re,pickle
from collections import Counter,defaultdict
exec(open('/home/claude/eyespider_scripts/footnote_titles3.py').read().split("out=[];fncount")[0])
DOCS=set(ORD[i]+' Doctor' for i in range(15))|{'War Doctor','Fugitive Doctor'}
srcmedia={'TV episodes':'TV','Novels':'Novel','Comic strips':'Comic','Short stories':'Short story','Audio adventures':'Audio','Interactive material':'Interactive','Live performances':'Live','Additional video':'Video','Oddities':'Other'}
# story id of a main row: (nk(story_title), source)
def sid(x): return (nk(x['story_title'] or x['title']),x['source'])
main_by_doc=defaultdict(set)
for x in main:
    st=x['story_title'] or x['title']
    for p in {st}|set(st.split(' / ')): main_by_doc[x['doctor']].add((nk(p),x['source']))
cnt=Counter()
for d in info:
    if d['target']: d['sid']=sid(d['target']); cnt[(d['row']['doctor'],d['sid'])]+=1
sharing=defaultdict(set)
for x in main: sharing[nk(x['story_title'] or x['title'])].add((x['source'],x['Publication']))
flags_out=[]
for d in info:
    x=d['row']; doc=x['doctor']; F=[]
    if d['status']=='blank': F.append('NO LINK')
    elif d['status']=='multi': F.append('SEVERAL LINKS')
    else:
        tg=d['target']
        if tg is None: F.append('LINKED STORY NOT FOUND IN FILE')
        else:
            if d['status']=='anchor_title_differs': F.append('LINK TITLE DIFFERS FROM STORY AT LINK (%s)'%(tg['story_title']))
            if d['status']=='title_only': F.append('LINK ANCHOR NOT FOUND, MATCHED BY TITLE')
            if d['sid'] in main_by_doc.get(doc,set()): F.append('SAME DOCTOR ALREADY HAS MAIN ROW FOR THIS STORY')
            if cnt[(doc,d['sid'])]>1: F.append('REPEATED: %d footnote rows, same Doctor and story'%cnt[(doc,d['sid'])])
            if len(sharing[nk(d['title'])])>1 : F.append('TITLE SHARED WITH %d OTHER STORY(IES)'%(len(sharing[nk(d['title'])])-1))
    if doc not in DOCS: F.append('NOT A DOCTOR ROW (%s)'%doc)
    elif d['title'] and not mine.get((nk(d['title']),doc)): F.append('NOT IN MY DATA FOR THIS DOCTOR')
    d['flags']=F
pickle.dump((rows,info),open('/tmp/fn/info3.pkl','wb'))
c=Counter()
for d in info:
    for f in d['flags']: c[re.sub(r'\(.*','',f).split(':')[0].strip()]+=1
for k,v in c.most_common(): print(v,k)
print('rows with no flags',sum(1 for d in info if not d['flags']))
# whole-file duplicate keys before/after
before=Counter((x['doctor'],nk(x['story_title'] or x['title'])) for x in rows if x['source']!=FN)
dupb=sum(1 for v in before.values() if v>1)
after=Counter(before)
for d in info:
    if d['title'] and d['status'] not in('multi','blank'): after[(d['row']['doctor'],nk(d['title']))]+=1
dupa=sum(1 for v in after.values() if v>1)
print('doctor+title keys with >1 row: before',dupb,'after',dupa)
