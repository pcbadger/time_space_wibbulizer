import csv,re,unicodedata,sys,collections,pickle
from collections import Counter,defaultdict
W='/home/claude/eyespider_work/'
FN='Unseen adventures and other footnotes'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
rows=list(csv.DictReader(open(W+'eyespider_complete_adventures_with_story_title.csv',encoding='utf-8')))
fields=list(rows[0].keys())
main=[x for x in rows if x['source']!=FN]
anch={}
for x in main:
    for a in x['anchor_id'].split(): anch.setdefault(a,x)
bytitle=defaultdict(list)
for x in main: bytitle[nk(x['story_title'] or x['title'])].append(x)
def parse(s): return [(m.group(1).strip(),m.group(2)) for m in re.finditer(r'(?:^|;\s*)(.*?)\s*<(http[^>]*)>',s)]
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
info=[]
for i,x in enumerate(rows):
    if x['source']!=FN: continue
    L=parse(x['Linked story']); d=dict(i=i,row=x,status='',title='',target=None,targets=[],links=L)
    if not x['Linked story']: d['status']='blank'
    elif len(L)>1: d['status']='multi'
    else:
        t,u=L[0]; a=u.split('#')[-1] if '#' in u else ''
        tg=anch.get(a)
        # a title typo check: anchor target's title should match the link title
        if tg and nk(tg['story_title'] or tg['title'])!=nk(t) and not set(nk(p) for p in (tg['title'] or '').split(' / ')) & {nk(t)}:
            d['status']='anchor_title_differs'; d['target']=tg
        elif tg: d['status']='ok'; d['target']=tg
        else:
            c=bytitle.get(nk(t),[])
            d['status']='title_only' if c else 'no_target'; d['targets']=c
            if c: d['target']=c[0]
        d['title']=t
    info.append(d)
pickle.dump((rows,info),open('/tmp/fn/info.pkl','wb'))
if __name__=='__main__':
    print(Counter(d['status'] for d in info))
    for d in info:
        if d['status'] in('anchor_title_differs','no_target','title_only'):
            tg=d['target']; print(d['status'],'|',d['row']['doctor'],'|',d['title'],'|',tg and (tg['story_title'],tg['source']),'|',len(d['targets']))
