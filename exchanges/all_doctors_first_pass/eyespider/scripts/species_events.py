# Dated events from the wiki species pages (Dalek, Cyberman, Sontaran, Judoon, Silurian, ...): sentences that name a year and cite a story.
# Facts only (species, year, story, medium of the reference), no wiki text. Output docs/eyespider_combined_list/species_events_v1.csv. Run from the repo root with python3 -I.
import sys,os,glob,re,csv,json,collections,statistics
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiki_parse,p2_pool
from p2_pool import nk,stat,POOL_DATE
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
SPECIES=['Dalek','Cyberman','Sontaran','Judoon','Silurian','Human','Earth','Cyberman (audio series)','Dalek Empire (audio series)']
P={}
for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')):
    for t,ns,tx in wiki_parse.pages(f): P[t]=(tx,wiki_parse.LAST_REV.get(t,'?'))
beats=collections.defaultdict(list)
for f in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for x in json.load(open(f,encoding='utf-8'))['beats']:
        v=x['v2'];yl=(x.get('yearLabel') or '').lower()
        pool=stat(v.get('dateStatus')) in POOL_DATE or 'proxy' in yl or 'placeholder' in yl or 'inferred' in yl
        beats[nk(re.sub(r'\s*\(.*$','',x['title']))].append((x['id'],x.get('year'),pool))
REF=re.compile(r"\(\s*\[*(TV|AUDIO|COMIC|NOVEL|GAME|SHORT STORY|PROSE|WEBCAST|HOMEVID|AUDIOBOOK|MINI|DWM|VIDEO|CGI)\s*:\s*''([^']+?)''")
YR=re.compile(r'(?<![\d,.])(\d{3,4})(?:\s*(AD|CE|BC|BCE))?(?![\d,])')
rows=[];seen=set()
for sp in SPECIES:
    if sp not in P: continue
    tx,rev=P[sp]; clean=wiki_parse.clean(tx)
    sents=re.split(r'(?<=[.!?])\s+|\n+',clean)
    for k,s in enumerate(sents):
        refs=REF.findall(s)
        if not refs: continue
        yrs=[int(m.group(1)) for m in YR.finditer(REF.sub('',s)) if 1000<=int(m.group(1))<=9999 and not m.group(2) in('BC','BCE')]
        ctx=yrs
        if not ctx: continue
        for med,title in refs:
            key=(sp,title,tuple(ctx))
            if key in seen: continue
            seen.add(key)
            bs=beats.get(nk(title),[])
            real=[b[1] for b in bs if not b[2] and b[1] is not None]
            pooln=sum(1 for b in bs if b[2])
            rows.append([sp,title,med,';'.join(map(str,sorted(set(ctx)))),len(bs),pooln,round(statistics.median(real),1) if real else '',rev])
with open(D+'species_events_v1.csv','w',newline='',encoding='utf-8') as o:
    w=csv.writer(o,lineterminator='\r\n');w.writerow(['species page','story cited','reference medium','years named in the sentence','beats with that title','of which pool beats','real beat date (median)','page revision']);w.writerows(rows)
print(len(rows),'cited stories with a year;',sum(1 for r in rows if r[4]),'match a beat;',sum(1 for r in rows if r[5]),'name a pool beat')
