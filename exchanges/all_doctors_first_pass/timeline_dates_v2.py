"""Apply dates from the Tardis Wiki 'Theory: Timeline - Doctor Who universe' page (community-compiled theory page; listing-derived, not verified)
to first-pass rows whose normalised title AND medium match a timeline entry. Only year/yearLabel/flags/date_basis change. Output *_v2.csv and refinements_v2.csv."""
import re,csv,glob,sys
TL=sys.argv[1]; MODE=sys.argv[2]  # MODE all | third
def n(s): return re.sub(r'[^a-z0-9]','',s.lower())
MED={'audio':'AUDIO','prose':'PROSE','comics':'COMIC','games':'GAME'}
lines=open(TL).read().split('\n'); ents={}
for i,l in enumerate(lines):
    m=re.match(r'^(.*?) - (TV|AUDIO|PROSE|COMIC|WC|HOMEVID|GAME)[A-Z]*: (.+?)(?: / .*)?$',l)
    if m:
        nxt=lines[i+1] if i+1<len(lines) else ''
        ents.setdefault((n(m.group(3)),m.group(2)),[]).append((m.group(1).strip(),nxt))
def parse(d):
    t=d.replace(',','')
    if re.search(r'Segment|End of the|Mid-XX|^XX',t): return None
    bc=' BC' in t
    t2=re.sub(r'^(c\.|Late|Mid|Early|Between|Before|After)\s*','',t.strip())
    m=re.search(r'(\d+)(X+)',t2)
    if m: y=int(m.group(1))*10**len(m.group(2))+5*10**(len(m.group(2))-1); appr=True
    else:
        m=re.search(r'\b(\d{1,10})\b(?!.*\b\d{3,}\b)',t2) or re.search(r'(\d+)',t2)
        nums=[int(x) for x in re.findall(r'\d+',t2) if not re.fullmatch(r'\d{1,2}',x)] or [int(x) for x in re.findall(r'\d+',t2)]
        if not nums: return None
        y=nums[-1] if re.search(r'^\d{1,2} \w+ \d',t2) else nums[0]; appr=False
    return (-y if bc else y),appr
def run(rows,cols_year='year'):
    out=[];log=[]
    for r in rows:
        key=(n(r['title']),MED.get(r['medium'],'?'))
        e=ents.get(key)
        if not e or len(n(r['title']))<6 or n(r['title']) in ('christmasspecial',): out.append(r);continue
        if len(e)>1: log.append((r['source_id'],r['title'],'multi-entry timeline; not applied','; '.join(x[0] for x in e)));out.append(r);continue
        d,nxt=e[0]
        if 'SOURCE?' in nxt: log.append((r['source_id'],r['title'],'timeline entry marked SOURCE?; not applied',d));out.append(r);continue
        p=parse(d)
        if not p: log.append((r['source_id'],r['title'],'date text not usable; not applied',d));out.append(r);continue
        y,appr=p; r=dict(r); old=r['year']
        r['year']=f'{y:.1f}'; r['yearLabel']=f'{d} (Tardis Wiki Theory timeline; community-compiled, listing-derived{"; approximate from wildcard" if appr else ""})'
        r['date_basis']='Theory: Timeline - Doctor Who universe page lists this title/medium at "'+d+'"; not checked against the story'
        fl=[f for f in r['flags'].split(';') if f and f not in('year-placeholder','unit-date')]
        fl.append('timeline-date'+('-approx' if appr else '')); r['flags']=';'.join(fl)
        if r.get('confidence')=='low': r['confidence']='low-medium'
        log.append((r['source_id'],r['title'],f'applied {old} -> {r["year"]}',d)); out.append(r)
    return out,log
if MODE=='all':
    alllog=[]
    for f in sorted(glob.glob('doctor_*_first_pass_v1.csv')):
        rows=list(csv.DictReader(open(f))); out,log=run(rows)
        with open(f.replace('_v1','_v2'),'w',newline='') as fh:
            w=csv.DictWriter(fh,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(out)
        alllog+= [(f[7:9],)+x for x in log]
    with open('refinements_v2.csv','w',newline='') as fh:
        w=csv.writer(fh);w.writerow(['doctor','source_id','title','action','timeline_date']);w.writerows(alllog)
    print(len(alllog),sum(1 for x in alllog if x[3].startswith('applied')),'applied')
