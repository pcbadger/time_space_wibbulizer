import csv,re,unicodedata
from collections import Counter
W='/home/claude/eyespider_work/'
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])  # nk, cls
R=list(csv.DictReader(open(W+'combined_list_v7.csv',encoding='utf-8-sig')));keys=list(R[0].keys())
def rk(x): return {nk(p) for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; ') if p}
c=Counter()
for x in R:
    x['needs_new_beat']='yes' if x['status']=='eyespider only' else ''
    x['adaptation_of']=''
    if x['applied_ruling'].startswith('adaptation'):
        m=re.search(r'of the (\w+) story',x['applied_ruling']); es=m.group(1).lower() if m else 'tv'
        src=[y for y in R if y is not x and y['doctor']==x['doctor'] and y['eyespider_source'] and cls(y['media'])==es and rk(y)&rk(x)]
        if src: x['adaptation_of']=' ; '.join('%s | %s | %s'%(y['doctor'],y['title'],y['media']) for y in src[:1]); c['linked']+=1
        else: x['adaptation_of']='source row not found'; c['not found']+=1
keys+=['needs_new_beat','adaptation_of']
R.sort(key=lambda x:(x['doctor'],x['title'].lower()))
with open(W+'combined_list_v8.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(R)
print(len(R),c,Counter(x['needs_new_beat'] for x in R))
for x in R:
    if x['adaptation_of']=='source row not found': print(x['doctor'],x['title'],x['media'])
