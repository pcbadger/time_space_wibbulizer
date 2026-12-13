import csv,re,unicodedata
from collections import defaultdict,Counter
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
FOOT=defaultdict(dict)
for e in csv.DictReader(open('eyespider_complete_adventures_with_story_title_v3.csv',encoding='utf-8')):
    if e['source']=='Unseen adventures and other footnotes' and e['title']:
        kind='appearance' if re.match(r'(Appearances?|Cameos?)\b',e['notes'],re.I) else 'flashback' if re.match(r'(Flashbacks?|Interludes?)\b',e['notes'],re.I) else 'scene'
        FOOT[nk(e['title'])].setdefault(e['doctor'],set()).add(kind)
r=list(csv.DictReader(open('combined_list_v5.csv',encoding='utf-8-sig'))); keys=list(r[0].keys())
c=Counter()
for x in r:
    if 'DOCTOR CONFLICT' in x['conflicts'] and not x['ruling_on_file'] and not x['applied_ruling'] and x['status']=='mine only':
        ks=set()
        for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; '): ks|=FOOT.get(nk(p),{}).get(x['doctor'],set())
        if ks&{'appearance','scene'}:
            x['applied_ruling']='eyespider lists this Doctor in a footnote appearance row (your 11:16 rule): supported';x['conflicts']=re.sub(r'DOCTOR CONFLICT[^;]*;? ?','',x['conflicts']).strip('; ');c['supported by footnote appearance']+=1
print(c)
with open('combined_list_v6.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(r)
T=('DOCTOR CONFLICT','EXTRA MEDIA','MEDIA CONFLICT')
open_=[x for x in r if any(t in x['conflicts'] for t in T) and not x['ruling_on_file'] and not x['applied_ruling']]
with open('combined_conflicts_left_v6.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(open_)
print(len(r),len(open_),Counter(x['status'] for x in open_))
print(Counter(x['doctor'] for x in open_).most_common(40))
for x in open_: print(x['doctor'],'|',x['title'][:45],'|',x['media'],'|',x['status'],'|',x['conflicts'][:100])
