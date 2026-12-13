import csv,re,json,sys
from collections import Counter
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])
D='/home/claude/af_wt/docs/eyespider_combined_list/'
R=list(csv.DictReader(open(D+'carried_beats_without_master_row_v4.csv',encoding='utf-8-sig')))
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
rows=[];links=[]
for r in R:
    if not r['action'].startswith('leftover: title is on'): continue
    k=nk(base(r['title'])); g=grp(r['doctor']); al=ALLOW.get(r['category'])
    cand=[m for m in M if m['order_group']!=g and (nk(base(m['title']))==k or any(nk(base(x))==k for x in m['my_titles'].split('; ') if x))]
    cand=[m for m in cand if 'footnote' not in m['media'].lower()] or cand
    comp=[m for m in cand if al is None or cls(m['media']) in al]
    ctext=lambda m:' '.join([m['title'],m['eyespider_publication'],m['my_titles'],m['notes']])
    bt=toks(brk(r['title']))
    if len(comp)>1:
        pb=[m for m in comp if bt and bt&toks(ctext(m))]
        if len(pb)==1: comp=pb
    if len(comp)==1: t=comp[0]; act='folded into the row on another Doctor (master row takes precedence)'
    else: t=None; act='left carried: %d possible rows after media and bracket checks'%len(comp)
    rows.append([r['beat_id'],r['doctor'],r['title'],r['category'],act,('%s #%s %s [%s] %s'%(t['order_group'],t['order_position'],t['title'],t['media'],t['eyespider_publication'])) if t else ' | '.join('%s #%s [%s]'%(m['order_group'],m['order_position'],m['media']) for m in comp)])
    if t: links.append((r['beat_id'],t))
print(Counter(x[4][:20] for x in rows))
if '--apply' in sys.argv:
    for bid,t in links:
        ids=[i for i in re.split(r'[;\s]+',t['first_pass_ids']) if i]
        if bid not in ids: ids.append(bid)
        t['first_pass_ids']='; '.join(ids); t['in_json']='yes'
    w=csv.DictWriter(open(D+'master_story_list_v0.1.0.csv','w',newline='',encoding='utf-8-sig'),fieldnames=FN); w.writeheader(); w.writerows(M)
    json.dump([b for b,_ in links],open('/tmp/folded3.json','w'))
    csv.writer(open(D+'other_doctor_folds_v1.csv','w',newline='',encoding='utf-8-sig')).writerows([['old beat ID','old Doctor','old title','old category','what was done','master row it now belongs to (or the possible rows)']]+rows)
