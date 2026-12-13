import csv,re,unicodedata
from collections import defaultdict,Counter
W='/home/claude/eyespider_work/'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def idx(d): return ORD.index(d.split()[0]) if d.split()[0] in ORD else 99
PUB=re.compile(r'TV Comic|TV Action|Countdown',re.I)
SER=re.compile(r'^(TV Comic|TV Comic specials|TV Action|TV Action specials)$')
app=defaultdict(set)
for a in csv.DictReader(open(W+'doctor_appearances_all_v2.csv',encoding='utf-8-sig')):
    if SER.match(a['Series']): app[nk(a['Title'])].add(a['Doctor'])
rows=list(csv.DictReader(open(W+'combined_list_v4.csv',encoding='utf-8-sig')))
S=defaultdict(lambda:{'mine':set(),'es':set(),'pub':set(),'titles':set(),'ruled':set()})
KEYS=set()
tvc=lambda x: bool(PUB.search(x['eyespider_publication']) or PUB.search(x['title']) or PUB.search(x['my_titles']) or (x['media']=='Comic' and any(x['doctor'] in app.get(k,()) for k in [nk(x['title'])])))
for x in rows:
    if x['media']=='Comic' and tvc(x):
        for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; '): KEYS.add(nk(p))
AMB=set()
for x in rows:
    if x['media']=='Comic' and x['eyespider_publication'] and not PUB.search(x['eyespider_publication']):
        for p in [x['title']]+x['title'].split(' / '): AMB.add(nk(p))
KEYS-=AMB
for x in rows:
    if x['media']!='Comic': continue
    if nk(x['title']) not in KEYS: continue
    if x['eyespider_publication'] and not PUB.search(x['eyespider_publication']): continue
    k=nk(x['title']); s=S[k]; s['titles'].add(x['title'])
    if x['status']!='mine only' and x['eyespider_source']: s['es'].add(x['doctor']); s['pub'].add(x['eyespider_publication'])
    if x['status']=='mine only' or x['in_appearances_list'] or x['in_json'] or x['in_first_pass']: s['mine'].add(x['doctor'])
    if x['ruling_on_file']: s['ruled'].add(x['ruling_on_file'])
out=[]
for k,s in S.items():
    ds=s['mine']|s['es']
    if len(ds)<2: continue
    keep=min(ds,key=idx)
    rem_mine=sorted(s['mine']-{keep},key=idx); add=[] if keep in s['mine'] else [keep]
    es_extra=sorted(s['es']-{keep},key=idx)
    out.append(dict(story=sorted(s['titles'],key=len)[0],publication='; '.join(sorted(s['pub']))[:60],mine='; '.join(sorted(s['mine'],key=idx)),eyespider='; '.join(sorted(s['es'],key=idx)),keep=keep,remove_from_mine='; '.join(rem_mine),add_to_mine='; '.join(add),eyespider_rows_to_treat_as_reprint='; '.join(es_extra),earlier_ruling='; '.join(sorted(s['ruled']))[:80]))
out.sort(key=lambda o:(idx(o['keep']),o['story'].lower()))
with open(W+'reprint_single_doctor_v1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
print(len(S),len(out),Counter(o['keep'] for o in out))
print('earlier ruling differs from earliest:',[ (o['story'],o['keep'],o['earlier_ruling']) for o in out if o['earlier_ruling'] and o['keep'] not in o['earlier_ruling']][:15])
for o in out[:12]: print(o['story'][:35],'|',o['mine'],'|',o['eyespider'],'->',o['keep'],'|rm',o['remove_from_mine'],'|add',o['add_to_mine'])
