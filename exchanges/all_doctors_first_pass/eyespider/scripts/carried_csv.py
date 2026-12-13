import csv,re,json
from collections import Counter
exec(open('/home/claude/eyespider_scripts/apply_open.py').read().split('P=list')[0])
D='/home/claude/af_wt/docs/eyespider_combined_list/'
R=list(csv.DictReader(open(D+'carried_beats_without_master_row_v2.csv',encoding='utf-8-sig')))
M=list(csv.DictReader(open(D+'master_story_list_v0.1.0.csv',encoding='utf-8-sig')))
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def grp(d):
    m=re.match(r'(\d+)(?:st|nd|rd|th) Doctor$',d); return ORD[int(m.group(1))-1]+' Doctor' if m else d
def base(t): return re.sub(r'\s*\((?:[^()]*)\)\s*$','',t).strip()
def brk(t):
    m=re.search(r'\(([^()]*)\)\s*$',t); return m.group(1) if m else ''
CATC={'novel':'prose','short':'prose','tv':'tv','comic':'comic','audio':'audio','game':'game','stage':'live','untelevised':'other','mini':'tv'}   # 'spinoff' = media not recorded: any media
STOP={'doctor','comic','short','trips','the','and','story','prose','audio','tv','st','nd','rd','th'}
def toks(s): return {w for w in re.findall(r'[a-z0-9]+',s.lower()) if w not in STOP and len(w)>1}
def ctext(m): return ' '.join([m['title'],m['eyespider_publication'],m['my_titles'],m['notes']])
out=[]
for r in R:
    k=nk(base(r['title'])); g=grp(r['doctor']); cc=CATC.get(r['category']); b=brk(r['title']); bt=toks(b)
    ok=lambda m: cc is None or cls(m['media'])==cc
    cand=[m for m in M if nk(base(m['title']))==k or any(nk(base(x))==k for x in m['my_titles'].split('; ') if x)]
    rec=lambda m:'%s: %s [%s] pub=%s (%s #%s)'%(m['doctor'],m['title'],m['media'],m['eyespider_publication'][:40],m['order_group'],m['order_position'])
    sg=[m for m in cand if m['order_group']==g]; sgm=[m for m in sg if ok(m)]
    pubhit=[m for m in sgm if bt and bt&toks(ctext(m))]
    anym=[m for m in cand if ok(m) and m['order_group']!=g]; anyp=[m for m in anym if bt and bt&toks(ctext(m))]
    nomedia=cc is None
    if pubhit: v='likely duplicate: same group, same media, bracket text matches the row'
    elif sgm and (not bt or nomedia): v='likely duplicate: same group and title, %s'%('media not recorded on the old beat' if nomedia else 'same media, no bracket text')
    elif sgm: v='possible duplicate: same group and media, bracket text not found on the row'
    elif sg: v='different media in the same group: probably a different story with the same title'
    elif anyp: v='same media and bracket text match a row in another group: possible wrong Doctor or group'
    elif anym: v='same media in another group, bracket text not matched: probably a different story with the same title'
    elif cand: v='title only matches rows of a different media in other groups'
    else: v='no row with this title'
    r['bracket_text']=b;r['title_without_bracket']=base(r['title']);r['verdict']=v
    r['same_group_same_media_rows']=' | '.join(rec(m) for m in sgm[:3]);r['same_group_other_media_rows']=' | '.join(rec(m) for m in sg if m not in sgm)[:400];r['other_group_rows']=' | '.join(rec(m) for m in cand if m['order_group']!=g)[:600]
    out.append(r)
print(Counter(o['verdict'] for o in out))
with open(D+'carried_beats_without_master_row_v3.csv','w',newline='',encoding='utf-8-sig') as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
