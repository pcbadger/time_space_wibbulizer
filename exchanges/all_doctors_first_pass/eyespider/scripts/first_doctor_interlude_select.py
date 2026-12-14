# Selects First Doctor beats to move into the Massacre interlude (The Dude, 14 Dec 2026 15:07 and 15:2x answer). Dry run prints; writes first_doctor_interlude_moves_v1.csv
import json,re,csv,sys,collections
REPO='/home/claude/af_wt/'; D=REPO+'docs/eyespider_combined_list/'
d=json.load(open(REPO+'data/doctor_01.json'))['beats']
F=lambda b:b.get('flags') or []
GAL=re.compile(r'gallifrey',re.I)
EXPL=re.compile(r'before an unearthly|shortly before|prior to (?:the )?(?:arrival|an unearthly)|before (?:he|the doctor|they) (?:arriv|landed)|23 november 1963',re.I)
def text(b): return ' '.join(str(b.get(k) or '') for k in ('title','yearLabel','location','note','event','era'))
au=next(b['v2']['masterOrder'] for b in d if b['id']=='1a')   # An Unearthly Child (Pt. 1)
sel=[];keep=[]
for b in d:
    co=(b.get('companions') or '')+' '+(b.get('friends') or ''); t=text(b); mo=b['v2'].get('masterOrder')
    jg=bool(re.search(r'John Who|Gillian Who',co)); solo=bool(re.search(r'\bsolo\b',co,re.I)); blank=not co.strip()
    if not (jg or solo or blank): continue
    if jg:
        sel.append((b,'John and Gillian')); continue
    if mo is not None and mo<au and GAL.search(t): keep.append((b,'before arrival and mentions Gallifrey')); continue
    if GAL.search(t) and re.search(r'\b1963\b',b['yearLabel']): keep.append((b,'explicitly before arrival (Gallifrey, early 1963)')); continue
    if EXPL.search(t) or (mo is not None and mo<au and re.search(r'before',b['yearLabel'],re.I)): keep.append((b,'explicitly before arrival')); continue
    sel.append((b,'Solo (marked)' if solo else 'blank cast'))
ids={b['id'] for b,_ in sel}
# carried scene beats of a moved story travel with it (same title base, no master order)
base=lambda b:re.sub(r'\s*\(.*$','',b['title']).strip().lower()
bases={base(b) for b,c in sel if c=='blank cast'}|{base(b) for b,c in sel if c.startswith('Solo')}
for b in d:
    if b['id'] in ids or b['id'] in {k['id'] for k,_ in keep}: continue
    if b['v2'].get('masterOrder') is None and base(b) in bases and not re.search(r'\bsusan|ian\b|barbara|steven|vicki',(b.get('companions') or '')+(b.get('friends') or ''),re.I):
        sel.append((b,'scene of a moved story')); ids.add(b['id'])
# The Dude, 14 Dec 2026 15:28: Three Doctors scene is before the interlude; First Doctor companions named on the wiki page mean the story is not solo; Day of the Doctor goes last
import os
CC=D+'first_doctor_interlude_companion_check_v1.csv'
OUTIDS=set();ENDIDS=set()
if os.path.exists(CC):
    for r in csv.DictReader(open(CC,encoding='utf-8-sig')):
        if r['decision'].startswith('moved out'): OUTIDS.add(r['beat id'])
        if 'very end of the interlude' in r['decision']: ENDIDS.add(r['beat id'])
sel=[(b,c) for b,c in sel if b['id'] not in OUTIDS]
if __name__=='__main__':
    print('selected',len(sel),collections.Counter(c for _,c in sel)); print('kept in place (excluded)',len(keep),collections.Counter(c for _,c in keep))
    for b,c in keep: print('  KEEP',b['v2'].get('masterOrder'),b['title'][:40],'|',c)
    print('--- blank/solo selected not JG:')
    for b,c in sel:
        if c!='John and Gillian': print('  ',b['v2'].get('masterOrder'),b['id'][:14],b['title'][:42],'|',c,'|',b['yearLabel'][:24])

    if '--write' in sys.argv:
        order={b['id']:i for i,b in enumerate(d)}
        with open(D+'first_doctor_interlude_moves_v1.csv','w',newline='',encoding='utf-8') as f:
            w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','title','media','old master order','class','ruling'])
            for b,c in sorted(sel,key=lambda t:(t[0]['id'] in ENDIDS,order[t[0]['id']])): w.writerow([b['id'],b['title'],b['v2'].get('media') or '',b['v2'].get('masterOrder') or '',c,'The Dude, 14 Dec 2026 15:07 (John and Gillian and solo stories to the Massacre interlude); 15:2x answer: all blank-cast beats except before-arrival ones'])
        print('wrote',len(sel))
