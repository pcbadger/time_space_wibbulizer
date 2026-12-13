import csv,re,collections,unicodedata
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t).strip(); t=re.sub(r'^(the|a|an) ','',t); return t.replace(' ','')
L=list(csv.DictReader(open('/home/claude/af_wt/input_data/csv/List of multi-Doctor stories.csv',encoding='utf-8-sig')))
PM={'COMIC':{'Comic'},'AUDIO':{'Audio'},'PROSE':{'Novel','Short story','Prose'},'TV':{'TV','Video'},'GAME':{'Interactive','Video game','Game','Video Game'},'WC':{'Video','Webcast'},'HOMEVID':{'Video','Home video'}}
CANON={'Video game':'Interactive','Game':'Interactive','Video Game':'Interactive','Webcast':'Video','Home video':'Video','Minisode':'Video','Prose':'Prose'}
idx=collections.defaultdict(list)
for r in L:
    m=re.match(r'(COMIC|AUDIO|PROSE|TV|GAME|WC|HOMEVID): (.*)$',r['Story'])
    pre,t=(m.group(1),m.group(2)) if m else (None,r['Story'])
    idx[nk(t)].append((PM.get(pre,set()),r['section'],t))
R=list(csv.DictReader(open('/home/claude/eyespider_work/eyespider_mismatches.csv',encoding='utf-8')))
n=0; dist=collections.Counter()
for r in R:
    keys={nk(r['Story title'])}|{nk(p) for p in r['Story title'].split(' / ')}
    media=set()
    for c in ('your media','eyespider media'):
        for x in r[c].split('; '): media|={x,CANON.get(x,x)}
    hits=[h for k in keys for h in idx.get(k,[])]
    pref=[h for h in hits if h[0]&media]
    use=pref or hits
    sec=list(dict.fromkeys(h[1] for h in use))
    r['type of multi doctor story']='; '.join(sec)
    if sec: n+=1; dist[r['type of multi doctor story']]+=1
print(n,'of',len(R),'rows are on the multi-Doctor list'); print(dist.most_common())
cols=['Story title','mismatch type','your doctor','eyespider doctor','your media','eyespider media','type of multi doctor story']
out='/home/claude/eyespider_work/eyespider_mismatches_with_multi_doctor_type.csv'
with open(out,'w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(R)
