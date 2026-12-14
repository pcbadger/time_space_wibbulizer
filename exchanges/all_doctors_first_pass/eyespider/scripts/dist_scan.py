# Side quest (The Dude, 14 Dec 2026): find references to distance or travel time from Earth, the solar system or known astronomical points.
# Output holds facts only (number, unit, anchor, story title, source kind); no quoted text from private sources.
import re,os,glob,json,csv,pickle,sys,collections
P='/home/claude/private_text_sources/'
NUMW='one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|hundred|thousand|million|billion|trillion|half|several|few'
NUM=r'(?:\d[\d,\.]*|(?:%s)(?:[- ](?:%s))*)'%(NUMW,NUMW)
MULT=r'(?:\s*(?:million|billion|trillion|thousand|hundred))?'
DIST=re.compile(r'\b(%s%s)[- ](light[- ]?years?|parsecs?|astronomical units?|AU|miles|kilometres|kilometers|km)\b'%(NUM,MULT),re.I)
TIME=re.compile(r"\b(%s)[- ](seconds?|minutes?|hours?|days?|weeks?|months?|years?)['’]?[- ]?(?:journey|travel|flight|trip|voyage|away|from|distant|out)\b"%NUM,re.I)
TIME2=re.compile(r"\b(?:journey|trip|flight|voyage|travel)\s+(?:of|time of|takes?|took)\s+(?:about |around |nearly )?(%s)\s+(seconds?|minutes?|hours?|days?|weeks?|months?|years?)\b"%NUM,re.I)
ANCH=[('Earth',r'\bEarth\b'),('Sun/Sol',r'\b(?:Sol|the Sun|solar system)\b'),('Moon',r'\bMoon\b|\bLuna\b'),('Mars',r'\bMars\b'),('Venus',r'\bVenus\b'),('Jupiter',r'\bJupiter\b'),('Saturn',r'\bSaturn\b'),('Neptune/Pluto',r'\bNeptune\b|\bPluto\b'),('Proxima/Alpha Centauri',r'\bProxima\b|\bAlpha Centauri\b'),('Sirius',r'\bSirius\b'),('Betelgeuse',r'\bBetelgeuse\b'),('Orion',r'\bOrion\b'),('Andromeda',r'\bAndromeda\b'),('Magellanic Clouds',r'\bMagellanic\b'),('Milky Way/galaxy',r'\bMilky Way\b|\bgalaxy\b|\bgalactic\b'),('Gallifrey/Kasterborous',r'\bGallifrey\b|\bKasterborous\b'),('Skaro',r'\bSkaro\b'),('Mondas',r'\bMondas\b'),('Trenzalore',r'\bTrenzalore\b'),('Black Hole/Event Horizon',r'\bblack hole\b|\bevent horizon\b'),('TARDIS',r'\bTARDIS\b')]
ANCH=[(n,re.compile(p,re.I if n in('Earth',) else 0)) for n,p in ANCH]
def anchors(t,i,j,w=160):
    s=t[max(0,i-w):j+w]; return [n for n,p in ANCH if p.search(s)]
def scan(text,story,kind,out):
    text=re.sub(r'\s+',' ',text)
    for m in DIST.finditer(text):
        num=m.group(1).strip(); unit=m.group(2).lower()
        a=anchors(text,m.start(),m.end())
        if not a: continue
        out.append((story,kind,'distance',num,unit,'; '.join(a)))
    for rx in (TIME,TIME2):
        for m in rx.finditer(text):
            a=anchors(text,m.start(),m.end(),120)
            if not a: continue
            out.append((story,kind,'travel time',m.group(1).strip(),m.group(2).lower(),'; '.join(a)))
out=[]
w=pickle.load(open('/tmp/p6_wiki.pkl','rb'))
for t,v in w.items():
    txt=' '.join(p[1] if isinstance(p,(tuple,list)) else str(p) for p in (v['paras'] if isinstance(v['paras'],list) else [v['paras']]))+' '+(v.get('blurb') or '')+' '+str(v.get('ib',''))
    scan(txt,t,'wiki plot/infobox',out)
for d,kind in (('nov','novel'),('target','Target novelisation'),('ss','short story'),('annual','annual')):
    for f in sorted(glob.glob(P+d+'/*.txt')):
        scan(open(f,encoding='utf-8',errors='ignore').read(),os.path.basename(f)[:-4],kind,out)
rows=sorted(set(out))
print(len(rows)); print(collections.Counter(r[1] for r in rows)); print(collections.Counter(r[2] for r in rows))
csv.writer(open('/tmp/dist/raw.csv','w',encoding='utf-8',newline='')).writerows([('story','source','kind','number','unit','anchors')]+rows)
