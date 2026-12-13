import csv,re,unicodedata
from collections import Counter,defaultdict
r=list(csv.DictReader(open('eyespider_complete_adventures_with_story_title.csv',encoding='utf-8')))
FN='Unseen adventures and other footnotes'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
main=[x for x in r if x['source']!=FN]
byanch=defaultdict(list); bytitle=defaultdict(list)
for x in main:
    if x['anchor_id']: byanch[x['anchor_id']].append(x)
    bytitle[nk(x['story_title'] or x['title'])].append(x)
fn=[x for x in r if x['source']==FN]
def parse(s):
    return [(m.group(1).strip(),m.group(2)) for m in re.finditer(r'(?:^|;\s*)(.*?)\s*<(http[^>]*)>',s)]
res=[];cat=Counter()
for x in fn:
    L=parse(x['Linked story'])
    if not x['Linked story']: cat['blank']+=1; res.append((x,'blank',None));continue
    if len(L)>1: cat['multi']+=1; res.append((x,'multi',L));continue
    t,u=L[0]; a=u.split('#')[-1] if '#' in u else ''
    if a in byanch: cat['anchor_match']+=1; res.append((x,'anchor',(t,a)));continue
    if nk(t) in bytitle: cat['title_match_noanchor']+=1; res.append((x,'title',(t,u)));continue
    cat['unmatched']+=1; res.append((x,'unmatched',(t,u)))
if __name__=='__main__':
    print(cat)
    for k in ('unmatched','title'):
        print(k)
        for x,c,v in res:
            if c==k: print(' ',x['doctor'],'|',v,'|',x['notes'][:70])
