import csv,re,unicodedata
from collections import defaultdict,Counter
W='/home/claude/eyespider_work/'
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])  # nk, cls
R=list(csv.DictReader(open(W+'combined_list_v11.csv',encoding='utf-8-sig')));keys=list(R[0].keys())
# 1 poker rows: one row each, host 100 Days of the Doctor, other story as placement note
out=[]
for x in R:
    if x['doctor']=='Eighth Doctor' and x['title'].startswith('Poker with His') :
        if 'linked story:' in x['title']: continue
        other='Remain in Light (short story, Snapshots)' if 'Future' in x['title'] else 'Memory Lane (audio)'
        x['notes']=re.sub(r'; split into one row per linked story.*$','',x['notes'])+'; host story is 100 Days of the Doctor; eyespider also links %s, which marks where this Eighth Doctor scene sits (placement note, not a second host story) (The Dude 19:27)'%other
        x['applied_ruling']=re.sub(r'; split into one row per linked story[^;]*','',x['applied_ruling'])+'; kept as one row, other linked story is a placement note (The Dude 19:27)'
    out.append(x)
R=out
# 2 multi-Doctor labelling
STD=re.compile(r'^(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth) Doctor$|^War Doctor$|^Fugitive Doctor$')
types={}
for r in csv.DictReader(open('/home/claude/af_wt/exchanges/all_doctors_first_pass/eyespider/eyespider_mismatches_with_multi_doctor_type.csv',encoding='utf-8-sig')):
    if r['type of multi doctor story']: types[nk(r['Story title'])]=r['type of multi doctor story']
for r in csv.DictReader(open('/home/claude/af_wt/exchanges/all_doctors_first_pass/eyespider/eyespider_resolutions.csv',encoding='utf-8-sig')):
    t=r['your multi-doctor type / notes']
    if t and nk(r['Story title']) not in types: types[nk(r['Story title'])]=t
def keyset(x): return {nk(p) for p in [x['title']]+x['title'].split(' / ') if p}
g=defaultdict(lambda: defaultdict(list))
for x in R:
    if STD.match(x['doctor']) and not x['media'].startswith('footnote'):
        for k in keyset(x): g[(k,cls(x['media']))][x['doctor']].append(x)
order=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth','War','Fugitive']
def o(d): return order.index(d.split()[0])
keys+=['multi_doctor_story','story_doctors','multi_doctor_type','multi_doctor_check']
c=Counter()
for x in R:
    x['multi_doctor_story']=x['story_doctors']=x['multi_doctor_type']=x['multi_doctor_check']=''
    if not STD.match(x['doctor']) or x['media'].startswith('footnote'): continue
    ds=set();pubs=set()
    for k in keyset(x):
        grp=g.get((k,cls(x['media'])),{})
        ds|=set(grp)
        for rows in grp.values(): pubs|={r['eyespider_publication'] for r in rows if r['eyespider_publication']}
    if len(ds)>1:
        x['multi_doctor_story']='yes'; x['story_doctors']='; '.join(sorted(ds,key=o))
        for k in keyset(x):
            if k in types: x['multi_doctor_type']=types[k]
        if len(pubs)>1: x['multi_doctor_check']='rows list different publications; may be separate stories sharing a title'; c['check']+=1
        c['rows']+=1
    else: x['story_doctors']=x['doctor']
R.sort(key=lambda x:(x['doctor'],x['title'].lower()))
with open(W+'master_story_list_v0.1.0.csv','w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(R)
print(len(R),c,sum(1 for x in R if x['multi_doctor_type']),len({x['story_doctors'] for x in R if x['multi_doctor_story']}))
print(Counter(len(x['story_doctors'].split('; ')) for x in R if x['multi_doctor_story']))
print(sum(1 for x in R if ' ; ' in x['doctor'] or ';' in x['doctor']))
