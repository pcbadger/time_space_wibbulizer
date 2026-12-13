import sys,json,csv,re,heapq
sys.path.insert(0,'/tmp/claude-0/s/043799045171/scratchpad')
from bio1 import *
import bio1
def parse(f,start_marker):
    t=open(MD+f).read();i=t.find(start_marker);t=t[i:]
    out=[];sec='';pos=0
    for line in t.split('\n'):
        m=re.match(r'#{2,4} (.+)',line)
        if m:sec=m.group(1).strip();continue
        mm=re.search(r'\(\[([A-Z]+)\]\([^ )]*(?: "[^"]*")?\): ',line)
        if not mm:continue
        seg=line[mm.end():].split(' ^(')[0][:300]
        tt=re.findall(r'\[\*([^\]]+)\*\]',seg)
        if tt:out.append((sec,mm.group(1),tt[0].strip(),pos));pos+=1
    return out
N=len(B)
# blocks
head=[0]*N;h=0
matched_first=set()
srcs=[]  # (name, [first idx list in page order])
def seqof(items,secfilter=None,stop=None):
    seen=set();out=[]
    for sec,med,tt,pos in items:
        if stop and sec.startswith(stop):break
        if secfilter and not secfilter(sec):continue
        k=norm(tt)
        if k in seen:continue
        hh=idx.get(k)
        if not hh:continue
        seen.add(k);out.append(hh[0][0])
    return out
bioitems=parse("First Doctor Biography.md","## Life on Gallifrey")
pre_secs=['Life on','Leaving Gall','Wanderers','Continuing','Searching','Arriving','Settling','Relocating','Final months']
bio_pre=[i for i in seqof(bioitems,lambda s:any(s.startswith(k) for k in pre_secs)) if i<44]
bio_post=[i for i in seqof(bioitems,lambda s:not s.lower().startswith('undated') and not any(s.startswith(k) for k in pre_secs)) if i>=44]
bio=None
trav=lambda keys:(lambda s:any(s.startswith(k) for k in keys))
S=[('bio_pre',bio_pre),('bio_post',bio_post),
 ('susan',[i for i in seqof(parse("Susan Foreman.md","### Early life on Gallifrey"),trav(['Travels with','Settling'])) if i>=44]),
 ('ian',seqof(parse("Ian Chesterton.md","### Childhood"),trav(['Early adventures','After Susan','Later adventures']))),
 ('barbara',seqof(parse("Barbara Wright.md","### Early life"),trav(['Travels with']))),
 ('steven',seqof(parse("Steven Taylor.md","## Biography") if '## Biography' in open(MD+"Steven Taylor.md").read() else parse("Steven Taylor.md","## "))),
 ('dodo',seqof(parse("Dodo Chaplet.md","## Biography") if '## Biography' in open(MD+"Dodo Chaplet.md").read() else parse("Dodo Chaplet.md","## "))),
 ('katarina',seqof(parse("Katarina.md","## "))),
 ('sara',seqof(parse("Sara Kingdom.md","## ")))]
# drop mention items
EXTRA=('Twice Upon a Time','The Many Lives','Sonic Adventure','Prologue:','Doctors Assemble','Dr. Who and the Nerve')
DROP={B[i]['title'] for i in range(N) if B[i]['title'].startswith('The Day of the Doctor') or B[i]['title'].startswith('The Mother Road') or B[i]['title'].startswith(EXTRA) or B[i].get('mainlineOrder') is None}
nodes=set()
for _,s in S:nodes|=set(s)
nodes={i for i in nodes if B[i]['title'] not in DROP}
S=[(n,[i for i in q if i in nodes and (n!='ian' and n!='barbara' or i>=44)]) for n,q in S]
cur=None
blk=[None]*N
for i in range(N):
    if i in nodes or cur is None: cur=i
    blk[i]=cur
members={}
for i in range(N):members.setdefault(blk[i],[]).append(i)
succ={b:set() for b in members};pred={b:set() for b in members}
def reach(a,b):
    st=[a];seen={a}
    while st:
        x=st.pop()
        if x==b:return True
        for y in succ[x]:
            if y not in seen:seen.add(y);st.append(y)
    return False
log=[];added=0;skipped=0
for name,s in S:
    s=[i for i in s if i in nodes]
    for a,b in zip(s,s[1:]):
        if a==b:continue
        ba,bb=blk[a],blk[b]
        if ba==bb or bb in succ[ba]:continue
        if reach(bb,ba):skipped+=1;log.append((name,B[a]['title'],B[b]['title']));continue
        succ[ba].add(bb);pred[bb].add(ba);added+=1
# stability: also keep stored order between blocks unconstrained (Kahn with min stored index)
indeg={b:len(pred[b]) for b in members}
hp=[b for b in members if indeg[b]==0];heapq.heapify(hp)
order=[]
while hp:
    b=heapq.heappop(hp);order.append(b)
    for c in succ[b]:
        indeg[c]-=1
        if indeg[c]==0:heapq.heappush(hp,c)
assert len(order)==len(members)
new=[i for b in order for i in members[b]]
rows=[]
for n,i in enumerate(new):
    b=B[i];rows.append(dict(proposed_order=n,stored_index=i,delta=n-i,stored_id=b['id'],title=b['title'],stored_year=b['year'],plotScope=b.get('plotScope'),stored_mainlineOrder=b.get('mainlineOrder'),moved='yes' if n!=i else 'no',anchored_to_page_order='yes' if i in nodes else 'follows neighbour'))
w=csv.DictWriter(open('exchanges/all_doctors_first_pass/first_doctor_proposed_full_order_v1.csv','w',newline=''),list(rows[0]));w.writeheader();w.writerows(rows)
print('edges',added,'skipped(conflict)',skipped,'moved',sum(r['moved']=='yes' for r in rows),'of',N)
csv.writer(open('exchanges/all_doctors_first_pass/first_doctor_order_conflicts_v1.csv','w',newline='')).writerows([('source_page','earlier_title','later_title')]+log)
pos={i:n for n,i in enumerate(new)}
dioe=pos[112]
print('DIOE new pos',dioe,'Three Doctors new pos',pos[192])
print('multi-doctor (flag/MD-) after-DIOE check:')
for i,b in enumerate(B):
    f=b.get('flags') or []
    if ('multi-doctor' in f or b['id'].startswith('MD-')) and pos[i]<dioe:print(' before DIOE:',b['title'][:40],i,'->',pos[i])
for t in ['Return to Skaro','The Destination Wars','Great White Hurricane','Invention of Death','The Light at the End','The Revenants','The Forgotten','The Age of Endurance','The Massacre (Paris','Salvation']:
    for i,b in enumerate(B):
        if b['title'].startswith(t):print(t,i,'->',pos[i])
for l in log[:15]:print('conflict',l)
