# runs the pass 2 wiki-dump step end to end (dates, locations, manifest); cast is run by p2_wiki_cast.py --write afterwards. Run from the repo root with python3 -I.
import sys,os,glob,csv,hashlib,collections
os.environ.setdefault('GL_REPO',os.getcwd())
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_wiki
from p2_wiki import *
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
PRIV=os.environ.get('GL_PRIVATE_TEXT','/home/claude/private_text_sources/')+'wiki_dumps/'
fs=sorted(glob.glob(PRIV+'*.xml'))
p2_wiki.GZ={r['place']:(int(r['band']),float(r['y']),r['basis']) for r in csv.DictReader(open(D+'gazetteer_v1.csv'))}
A=list(csv.DictReader(open(D+'pass2_assignments_v1.csv')))
allr={(r['beat id'],r['field']) for r in A}; chas={(r['beat id'],r['field']) for r in A if r['owner']=='Chas'}
tok=known_places(glob.glob(R+'data/doctor_*.json')+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json'])
W=load(fs);P=pool();M=match(W,P)
cols=['beat id','field','location','y','year','yearLabel','source','listing','level','locator','fuzzy','band basis','note']
rows=list(csv.DictReader(open(D+'pass2_fills_v1.csv',encoding='utf-8')))
have={(r['beat id'],r['field']) for r in rows}
print('files',len(fs),'story pages',len(W))
for label,own in (('Clive',allr-chas),('Chas',chas)):
    for kind,fn in (('same work',lambda M,o:same_work_fills(M,o,R)),('date',date_fills),('location',lambda M,o:location_fills(M,o,tok))):
        F,skip=fn(M,own);F=best(F) if kind!='same work' else list({(r['beat id'],r['field']):r for r in F}.values())
        new=[r for r in F if (r['beat id'],r['field']) not in have]
        if label=='Chas':
            for r in new: r['note']+='; Chas row, filled by Clive from the wiki dump at The Dude\'s request (14 Dec 2026); Chas to double-check'
        for r in new: have.add((r['beat id'],r['field']))
        rows+=new; print(label,kind,len(new))
print('ambiguous (held, same tier different values):',sorted(set(p2_wiki.AMBIG)))
w=csv.DictWriter(open(D+'pass2_fills_v1.csv','w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(rows)
m=csv.writer(open(D+'wiki_dumps_v1.csv','w',newline='',encoding='utf-8'));m.writerow(['file','sha256','story pages','category pages','note'])
for f in fs:
    h=hashlib.sha256(open(f,'rb').read()).hexdigest(); c=[0,0]
    for t,ns,tx in pages(f): c[0 if ns=='0' else 1]+=1
    m.writerow([os.path.basename(f),h,c[0],c[1],'Special:Export from tardis.fandom.com, current revision, supplied by The Dude 14 Dec 2026; not in git (kept in private_text_sources/wiki_dumps)'])
