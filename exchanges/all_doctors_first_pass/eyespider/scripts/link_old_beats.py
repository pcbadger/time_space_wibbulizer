import csv,re,json,sys
from collections import Counter
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])
D='/home/claude/af_wt/docs/eyespider_combined_list/'
APPLY='--apply' in sys.argv
R=list(csv.DictReader(open(D+'carried_beats_without_master_row_v3.csv',encoding='utf-8-sig')))
fh=open(D+'master_story_list_v0.1.0.csv',encoding='utf-8-sig'); rd=csv.DictReader(fh); FN=rd.fieldnames; M=list(rd)
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def grp(d):
    m=re.match(r'(\d+)(?:st|nd|rd|th) Doctor$',d); return ORD[int(m.group(1))-1]+' Doctor' if m else d
def base(t): return re.sub(r'\s*\((?:[^()]*)\)\s*$','',t).strip()
def brk(t):
    m=re.search(r'\(([^()]*)\)\s*$',t); return m.group(1) if m else ''
STOP={'doctor','comic','short','trips','the','and','story','prose','audio','tv','st','nd','rd','th'}
def toks(s): return {w for w in re.findall(r'[a-z0-9]+',s.lower()) if w not in STOP and len(w)>1}
ALLOW={'novel':{'prose'},'short':{'prose','tv','other'},'comic':{'comic'},'audio':{'audio'},'tv':{'tv'},'game':{'game','other'},'stage':{'live','other'},'untelevised':{'other','tv','prose'},'mini':{'tv'},'spinoff':None}
print(Counter(cls(m['media']) for m in M))
res=[];links=[]
for r in R:
    k=nk(base(r['title'])); g=grp(r['doctor']); al=ALLOW.get(r['category'],None); bt=toks(brk(r['title']))
    cand=[m for m in M if m['order_group']==g and (nk(base(m['title']))==k or any(nk(base(x))==k for x in m['my_titles'].split('; ') if x))]
    comp=[m for m in cand if al is None or cls(m['media']) in al]
    ctext=lambda m:' '.join([m['title'],m['eyespider_publication'],m['my_titles'],m['notes']])
    if len(comp)>1:
        pb=[m for m in comp if bt and bt&toks(ctext(m))]
        comp=pb if len(pb)==1 else comp
    if len(comp)==1: act='fold into row'; tgt=comp[0]
    elif len(comp)>1: act='leftover: several rows of the same title in this group'; tgt=None
    elif cand: act='leftover: same Doctor and title, but a different kind of media (needs a ruling)'; tgt=None
    else:
        other=[m for m in M if m['order_group']!=g and (nk(base(m['title']))==k)]
        act='leftover: title is on rows of other Doctors or groups only' if other else 'leftover: no row with this title'; tgt=None
    r['action']=act
    r['target_row']=('%s #%s %s [%s]'%(tgt['order_group'],tgt['order_position'],tgt['title'],tgt['media'])) if tgt else ''
    res.append(r)
    if tgt: links.append((r['beat_id'],tgt))
print(Counter(r['action'] for r in res))
# do not fold when the row already has a JSON beat as its base? keep as extra scene (still linked)
if APPLY:
    for bid,t in links:
        ids=[i for i in re.split(r'[;\s]+',t['first_pass_ids']) if i]
        if bid not in ids: ids.append(bid)
        t['first_pass_ids']='; '.join(ids); t['in_json']='yes'
    w=csv.DictWriter(open(D+'master_story_list_v0.1.0.csv','w',newline='',encoding='utf-8-sig'),fieldnames=FN); w.writeheader(); w.writerows(M)
    json.dump([b for b,_ in links],open('/tmp/folded.json','w'))
out=list(res[0].keys())
with open(D+'carried_beats_without_master_row_v4.csv','w',newline='',encoding='utf-8-sig') as fh:
    w=csv.DictWriter(fh,fieldnames=out);w.writeheader();w.writerows(res)
