# Classifies Eighth Doctor beats into the shared opening / Timeline A / Timeline B per build guide 7.8 (G.U.T.T.E.D.). Dry run prints; --write writes eighth_timeline_v1.csv
import json,re,csv,sys,collections
REPO='/home/claude/af_wt/'; D=REPO+'docs/eyespider_combined_list/'
d=json.load(open(REPO+'data/doctor_08.json'))['beats']
# the file may already be in A/B order: recover the eyespider-based master order from before the split (masterOrderBeforeTimelineSplit; sub-beats inherit their parent's)
_prev=0
for _i,_b in enumerate(d):
    _o=_b['v2'].get('masterOrderBeforeTimelineSplit',_b['v2'].get('masterOrder'))
    if _o is not None: _prev=_o
    _b['_eo']=(_prev,_i)
d.sort(key=lambda b:b['_eo'])
NL=re.compile(r'\b(Fitz|Anji|Trix|Sam Jones|Izzy|Izzy Sinclair|Compassion)\b',re.I)
TW=re.compile(r'time war|\bwar doctor\b|night of the doctor|valeyard|dalek emperor',re.I)
SHARED=re.compile(r'^(162a-8|162b-8|163|V2-EIGHTH-0002|V2-EIGHTH-0003|EDA-01[ab]|VNA-61B[ab])$')
# The Dude 15:57: the War in Heaven (The Taking of Planet 5, Faction Paradox) is not the Time War; the old label 'Time War Preview' on that beat does not count
def tx(b): return re.sub(r'Time War Preview','War in Heaven',' '.join(str(b.get(k) or '') for k in('title','era','location','yearLabel','note','event')),flags=re.I)
def comp(b): return ' '.join(str(b.get(k) or '') for k in('friends','companions'))
def dwm(era):
    m=re.search(r'DWM (\d+)',era); return int(m.group(1)) if m else None
import glob,os
os.environ.setdefault('GL_REPO',REPO); sys.path.insert(0,'/home/claude/eyespider_scripts')
import wiki_parse
from p2_pool import nk
REL=collections.defaultdict(list)
for f in glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml'):
    for t,ns,wtx in wiki_parse.pages(f):
        if ns=='0' and '{{Infobox Story' in wtx:
            m=re.search(r'(\d{4})',wiki_parse.clean(wiki_parse.infobox(wtx).get('release date','')))
            if m and re.search(r'\((novel|short story|comic story|audio story|webcast|prose|novella|[^)]*story)\)$',t): REL[nk(re.sub(r'\s*\(.*$','',t))].append(int(m.group(1)))
def relyear(b):
    ys=REL.get(nk(re.sub(r'\s*\(.*$','',b['title'])))
    return min(ys) if ys else None
rows=[]
for b in d:
    t=tx(b); c=comp(b); era=b['era']; media=b['v2'].get('media') or ''; i=b['id']
    if SHARED.match(i): tl,rule,note='shared','guide: shared opening (TV movie, The Eight Doctors, Dying Days)',''
    elif re.search(r'Sometime Never|Gallifrey Chronicles|Scream of the Shalka|Curse of Fatal Death',b['title']):
        tl='A'; rule='guide rule 5: out of scope for the audio rule, Timeline A per the endings (plan fails: Shalka; plan succeeds: Fatal Death)'; note='Shalka and Fatal Death are placed after The Gallifrey Chronicles'
    elif re.search(r'Death Comes to Time',b['title']): tl,rule,note='B','guide rule 7: left where it is (probably B, unclear)','unclear: one timeline only'
    elif re.search(r'^Shada|Night of the Doctor',b['title']) : tl,rule,note='B','guide: Timeline B list',''
    elif NL.search(c) and TW.search(t): tl,rule,note='B','guide rule 3: novel-line companion but refers to the Time War','' 
    elif NL.search(c): tl,rule,note='A','guide rule 3: novel-line companion',''
    elif 'EDA' in era: tl,rule,note='A','guide: BBC Eighth Doctor Adventures',''
    elif re.search(r'Big Finish|Audio|8th •',era) or media=='Audio': tl,rule,note='B','guide rule 2: Big Finish audio default B',''
    elif relyear(b) is not None: ry=relyear(b); tl='A' if ry<2005 else 'B'; rule='guide rule 4: publication date fallback (wiki release year %d: %s)'%(ry,'before 2005, most likely A' if ry<2005 else 'from 2005, most likely B'); note='fallback'
    elif dwm(era) is not None: tl='A' if dwm(era)<350 else 'B'; rule='guide rule 4: publication date fallback (DWM issue %s, 2005 starts about issue 350)'%dwm(era); note='fallback'
    else: tl,rule,note='B','no clue (no companion, no release year found): kept on the trunk (Timeline B)','unclear: needs review'
    rows.append([i,b['title'],era,media,b['_eo'][0],tl,rule,note])
# eyespider guidance (build guide 7.52: eyespider's own sequence is the master order): an unclear beat takes the timeline of its eyespider neighbours
idx=[i for i,r in enumerate(rows) if 'unclear' not in r[7] or 'Death Comes' in r[1]]
for i,r in enumerate(rows):
    if 'unclear: needs review' in r[7]:
        p=next((rows[j] for j in range(i-1,-1,-1) if j in set(idx) and rows[j][5]!='shared'),None); n=next((rows[j] for j in range(i+1,len(rows)) if j in set(idx) and rows[j][5]!='shared'),None)
        if p and n and p[5]==n[5]: r[5]=p[5]; r[6]='eyespider order: both neighbours in the master order are Timeline %s (%s; %s)'%(p[5],p[1][:25],n[1][:25]); r[7]='placed from eyespider neighbours'
        elif p and n: r[5]=p[5]; r[6]='eyespider order: neighbours differ (before: %s %s; after: %s %s); takes the one before'%(p[5],p[1][:25],n[5],n[1][:25]); r[7]='unclear: neighbours differ, check'
        elif p or n: q=p or n; r[5]=q[5]; r[6]='eyespider order: only one classified neighbour (Timeline %s)'%q[5]; r[7]='placed from one eyespider neighbour'
c=collections.Counter(r[5] for r in rows); print(c, 'unclear:',sum(1 for r in rows if 'unclear' in r[7] or 'check' in r[7]))
if '--write' in sys.argv:
    with open(D+'eighth_timeline_v1.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\r\n'); w.writerow(['beat id','title','era','media','old master order','timeline','rule','note']); w.writerows(rows)
    print('wrote',len(rows))
else:
    for r in rows:
        if 'unclear' in r[7] or 'check' in r[7] or 'fallback' in r[7]: print(r[5],r[0][:14],r[1][:38],'|',r[2][:30],'|',r[6][:50])
