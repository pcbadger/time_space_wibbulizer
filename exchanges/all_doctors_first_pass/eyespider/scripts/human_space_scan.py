# Scan the wiki dumps for polities (Human Empire, Earth Empire, Galactic Federation, Earth Alliance ...), wars and alien species, with each story's wiki date.
# Output (facts only, no wiki text): docs/eyespider_combined_list/human_space_evidence_v1.csv. Run from the repo root with python3 -I.
import sys,os,glob,re,csv,collections,statistics
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiki_parse,p2_wiki
from p2_wiki import clean,date_from,year_from_tags,period_from_setting,period_from_tags,tags_consistent
D=os.environ['GL_REPO']+'/docs/eyespider_combined_list/'
TERMS={'Human Empire':r'human empire','Earth Empire':r'earth empire','Terran Empire':r'terran empire','Galactic Federation':r'galactic federation','Earth Alliance':r'earth alliance','Earth Federation':r'earth federation|terran federation|human federation','Earth Republic':r'earth republic|terran republic','Galactic Empire':r'galactic empire',
'Dalek Empire':r'dalek empire','Cyber Wars':r'cyber ?wars?','Sontaran-Rutan War':r'sontaran.rutan war|rutan war','Galactic War':r'galactic war','Human colonies':r'human colon|earth colon|colony ship|colonists'}
SPEC={'Daleks':r'Dalek (audio|comic|TV|short|novel)','Cybermen':r'Cyberm[ae]n (audio|comic|TV|short|novel)','Sontarans':r'Sontaran (audio|comic|TV|short|novel)','Rutans':r'Rutan','Silurians':r'Silurian','Ice Warriors':r'Ice Warrior','Sea Devils':r'Sea Devil','Judoon':r'Judoon','Zygons':r'Zygon','Slitheen':r'Slitheen','Autons':r'Auton','Weeping Angels':r'Weeping Angel','Ood':r'\bOod\b','Draconians':r'Draconian','Sontar':r'xxxx'}
def sdate(ib,cs):
    st=clean(ib.get('setting','')); 
    if p2_wiki.BAD.search(st): st=''
    d=date_from(st) if st else None
    if d: return d[0],d[0],d[0],'infobox year'
    ty=year_from_tags(cs)
    if ty is not None: return ty+0.5,ty,ty+1,'year tag'
    sp=period_from_setting(st) if st else None
    if isinstance(sp,tuple): return sp[0],sp[1],sp[2],'setting period '+sp[3]
    tp=period_from_tags(cs)
    if tp and tags_consistent(cs,tp): return tp[0],tp[1],tp[2],'tag period '+tp[3]
    return None
rows=[];seen=set()
for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')):
    for t,ns,tx in wiki_parse.pages(f):
        if ns!='0' or t in seen: continue
        if '{{Infobox Story' not in tx and not p2_wiki.suffix_media(t): continue
        seen.add(t); ib=wiki_parse.infobox(tx); cs=wiki_parse.cats(tx); l=tx.lower()
        tc={k:len(re.findall(r,l)) for k,r in TERMS.items() if re.search(r,l)}
        sc=[k for k,r in SPEC.items() if r!='xxxx' and any(re.search(r,c) for c in cs)]
        if not tc and not sc: continue
        d=sdate(ib,cs)
        rows.append([t,p2_wiki.suffix_media(t) or '',ib.get('doctor','')[:40] if isinstance(ib.get('doctor',''),str) else '',round(d[0],2) if d else '',round(d[1],2) if d else '',round(d[2],2) if d else '',d[3] if d else '',';'.join('%s:%d'%(k,v) for k,v in sorted(tc.items())),';'.join(sc),wiki_parse.LAST_REV.get(t,'?')])
rows.sort(key=lambda r:(r[0]))
with open(D+'human_space_evidence_v1.csv','w',newline='',encoding='utf-8') as o:
    w=csv.writer(o,lineterminator='\r\n');w.writerow(['story page','medium','infobox doctor','wiki date mid','from','to','date basis','polity terms (mention counts)','species categories','revision']);w.writerows(rows)
print(len(rows),'stories with a polity term or species category;',sum(1 for r in rows if r[3]!=''),'with a wiki date')
