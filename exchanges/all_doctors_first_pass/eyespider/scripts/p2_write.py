import sys,csv,json,glob,re,hashlib,collections
sys.path.insert(0,'/home/claude/eyespider_scripts')
from p2_sources import *
D='/home/claude/af_wt/docs/eyespider_combined_list/'
P=pool(); byid={b['id']:b for b in P}
COLS=['beat id','field','location','y','year','yearLabel','source','listing','level','locator','fuzzy','band basis','note']
rows=[]
def row(**k):
    r={c:'' for c in COLS}; r.update(k); rows.append(r)
# existing y per place name
alloc={}
for p in glob.glob('/home/claude/af_wt/data/doctor_*.json')+['/home/claude/af_wt/data/spinoffs.json']:
    for x in json.load(open(p,encoding='utf-8'))['beats']:
        m=re.match(r'^(?:Planet |Alien world — )?([A-Z][\w\' -]+?)(?: \(| —|$)',x['location'])
        if m and x.get('y') is not None and 11<=x['y']<13 and 'Unnamed' not in x['location']: alloc.setdefault(m.group(1).lower(),x['y'])
# ---- 1. story text (read by Clive, 14 Dec 2026)
TX=[
 ('V2-FOURTH-0555',1930.5,'Summer 1930 CE (text: "the sweltering summer of 1930"; K9: "the Strand, London WC2 in the Earth year 1930 Anno Domini")','The English Way of Death (Missing Adventures novel)','novel text; this row is the Big Finish audio adaptation (medium differs)'),
 ('V2-SEVENT-0295',2680,'2680 CE (text: "one ordinary day in 2680")','The Highest Science (New Adventures novel)','novel text; this row is the Big Finish audio adaptation (medium differs)'),
 ('V2-SEVENT-0328',3985,'~3985 CE (text: a character\'s note "Date: 3985, or something close")','Theatre of War (New Adventures novel)','novel text; this row is the Big Finish audio adaptation (medium differs); the date is a character\'s estimate'),
 ('V2-SEVENT-0387',1987.54,'17 July 1987 CE (text: "The year is 1987"; first dated chapter 17 July 1987)','Damaged Goods (New Adventures novel)','novel text; this row is the Big Finish audio adaptation (medium differs)'),
 ('P41-0004/r104Eigh',1987.54,'17 July 1987 CE (text: "The year is 1987"; first dated chapter 17 July 1987)','Damaged Goods (New Adventures novel)','novel text; this row is on the Eighth Doctor (the novel is a Seventh Doctor story), Doctor differs'),
 ('V2-SEVENT-0271',1968.98,'23 December 1968 CE (text: "December 23, 1968", "Christmas 1968")','Nightshade (New Adventures novel)','novel text; this row is the Big Finish audio adaptation (medium differs); replaces the donor year 1969'),
 ('V2-SIXTHD-0510',2950,'~2950 CE (text: "Even though it was the thirtieth century"; 30th century, 2950 is a plotting proxy)','The Fall of Yquatine (Eighth Doctor Adventures novel)','novel text; this row is on the Sixth Doctor (the novel is an Eighth Doctor story), Doctor differs'),
 ('P31-1468',2950,'~2950 CE (text: "Even though it was the thirtieth century"; 30th century, 2950 is a plotting proxy)','The Fall of Yquatine (Eighth Doctor Adventures novel)',''),
 ('EDA-N11',2250,'~2250 CE (text: "this is the twenty-third century"; 23rd century, 2250 is a plotting proxy)','Dreamstone Moon (Eighth Doctor Adventures novel)',''),
 ('V2-THEVAL-0010',2000,'~2000 CE (text: "the year 2000"; the millennium changeover)','Millennial Rites (New Adventures novel)','novel text; this row is the Valeyard group (prose); medium and Doctor group differ'),
]
for bid,y,lab,listing,note in TX:
    b=byid.get(bid); assert b and b['pd'],bid
    row(**{'beat id':bid,'field':'date','year':y,'yearLabel':lab,'source':'story text','listing':listing,'level':'3' ,'locator':'private text file (epub, not in git); quote in the label','fuzzy':'no','note':note})
# ---- 2. planets list (locations where there is no place at all)
def yfor(name,typ):
    if name.lower() in alloc: return alloc[name.lower()]
    band=11 if typ=='human' else 12
    h=int(hashlib.md5(name.encode()).hexdigest(),16)%75
    return round(band+0.05+h/100.0,2)
used=set()
for f in planet_fills(P,{}):
    b=f['b']; y=yfor(f['planet'],f['type']); band=int(y)
    row(**{'beat id':f['beat'],'field':'location','location':'%s (planet; Tardis Wiki planets list)'%f['planet'],'y':y,'source':'planets list','listing':'planets visited by the %s: %s (story %s)'%(dlabel(b['doctor']),f['planet'],b['title'][:40]),'level':'2','locator':'planets_visited_high_confidence_v5.csv row for this Doctor and story; planet type %s'%f['type'],'fuzzy':'no','band basis':'band %d (%s); fraction %s'%(band,'human colony or known space' if band==11 else 'alien world',('reused from an existing beat at this planet' if f['planet'].lower() in alloc else 'new place: fraction spread by name hash to avoid stacking')),'note':'planets list names the planet for the story, not the scene'})
# ---- 3. timeline (dates)
excl=('The Curator','The Valeyard')
tf,_=timeline_fills(P)
import json as _j
mdoc={}
for p in glob.glob('/home/claude/af_wt/data/*.json'):
    if 'manifest' in p: continue
    for x in _j.load(open(p,encoding='utf-8'))['beats']: mdoc[x['id']]=x['v2'].get('multiDoctorStory')
have={(r['beat id'],r['field']) for r in rows}
for f in tf:
    b=f['b']
    if any(e in b['doctor'] for e in excl) or mdoc.get(f['beat']) or (f['beat'],'date') in have: continue
    row(**{'beat id':f['beat'],'field':'date','year':f['year'],'yearLabel':f['label'],'source':'timeline','listing':f['listing'],'level':str(f['level']),'locator':f['locator'],'fuzzy':'no','note':'story-level date from a community timeline page'})
if '--write' in sys.argv:
    w=csv.DictWriter(open(D+'pass2_fills_v1.csv','w',encoding='utf-8',newline=''),COLS);w.writeheader();w.writerows(rows)
print(len(rows),collections.Counter((r['source'],r['field']) for r in rows))
