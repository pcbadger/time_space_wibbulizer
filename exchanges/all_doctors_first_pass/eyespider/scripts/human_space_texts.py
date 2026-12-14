# Counts of polity, war and species names in the story texts held privately (novels, short stories); joined to each story's dated beats.
# Output (counts only, no text): docs/eyespider_combined_list/human_space_text_counts_v1.csv. Run from the repo root with python3 -I.
import sys,os,glob,re,csv,json,collections,statistics
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_pool
from p2_pool import nk,stat,POOL_DATE
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
TERMS={'Human Empire':r'human empire','Earth Empire':r'earth empire','Terran Empire':r'terran empire','Galactic Federation':r'galactic federation','Earth Alliance':r'earth alliance','Federation':r'\bfederation\b','Earth Federation':r'earth federation|terran federation','Galactic Empire':r'galactic empire','Dalek Empire':r'dalek empire','Cyber Wars':r'cyber ?wars?','Sontaran-Rutan War':r'rutan war','Time War':r'time war','Daleks':r'\bdaleks?\b','Cybermen':r'\bcyber(men|man|leader|controller)\b','Sontarans':r'\bsontarans?\b','Rutans':r'\brutans?\b','Ice Warriors':r'ice warriors?','Silurians':r'silurians?','Judoon':r'\bjudoon\b','Draconians':r'\bdraconians?\b','Zygons':r'\bzygons?\b','Autons':r'\bautons?\b','Slitheen':r'slitheen','Ood':r'\bood\b','Time Lords':r'time lords?','Axons':r'\baxons?\b','Sea Devils':r'sea devils?'}
beats=collections.defaultdict(list)
for f in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(f,encoding='utf-8'))['beats']:
        v=x['v2'];yl=(x.get('yearLabel') or '').lower()
        pool=stat(v.get('dateStatus')) in POOL_DATE or 'proxy' in yl or 'placeholder' in yl or 'inferred' in yl
        beats[nk(re.sub(r'\s*\(.*$','',x['title']))].append((x['id'],x.get('year'),pool,v.get('media','')))
rows=[]
for name,f in sorted(p2_pool.textfiles()):
    tx=open(f,encoding='utf-8',errors='replace').read().lower()
    c={k:len(re.findall(r,tx)) for k,r in TERMS.items()}
    bs=beats.get(nk(name),[])
    real=[b[1] for b in bs if not b[2] and b[1] is not None]
    y=round(statistics.median(real),2) if real else ''
    rows.append([name,os.path.basename(os.path.dirname(f)),len(tx.split()),y,len(bs),';'.join(b[0] for b in bs[:4])]+[c[k] for k in TERMS])
with open(D+'human_space_text_counts_v1.csv','w',newline='',encoding='utf-8') as o:
    w=csv.writer(o,lineterminator='\r\n');w.writerow(['story','folder','words','story date (real beats, median)','beats','beat ids']+list(TERMS));w.writerows(rows)
print(len(rows),'texts;',sum(1 for r in rows if r[3]!=''),'with a real date')
