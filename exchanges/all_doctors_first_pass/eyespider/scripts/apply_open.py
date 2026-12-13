import csv,re,unicodedata
from collections import defaultdict,Counter
W='/home/claude/eyespider_work/'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
def cls(m):
    m=(m or '').lower().replace('notvalid ','').strip()
    if m in('tv','minisode','feature','theatrical film','home video','webcast','video','mini-episode','untelevised'): return 'tv'
    if m in('novel','short story','prose','short','novel; prose'): return 'prose'
    if m=='audio': return 'audio'
    if m in('comic','comics'): return 'comic'
    if m in('video game','game','games','interactive'): return 'game'
    if m in('stage play','live'): return 'live'
    return 'other'
CLS_MEDIA={'tv':'TV','prose':'Prose','audio':'Audio','comic':'Comic','game':'Video game','live':'Stage play','other':'Other'}
P=list(csv.DictReader(open(W+'open_conflicts_proposed_v5.csv',encoding='utf-8-sig')))
REGEN=re.compile(r'episode \d|part \d|regenerat',re.I)
rows=list(csv.DictReader(open(W+'combined_list_v4.csv',encoding='utf-8-sig')));keys=list(rows[0].keys())+['applied_ruling']
for x in rows: x['applied_ruling']=''
A=list(csv.DictReader(open(W+'doctor_appearances_all_v2.csv',encoding='utf-8-sig')));akeys=list(A[0].keys())
if 'eyespider_change' not in akeys: akeys.append('eyespider_change')
for a in A: a.setdefault('eyespider_change','')
def rkeys(x): return {nk(p) for p in [x['title']]+x['title'].split(' / ')+x['my_titles'].split('; ') if p}
removed=[];log=Counter();alog=[]
for p in P:
    conf=p['conf']
    tk={nk(t) for t in [p['title']]+p['title'].split(' / ')}
    if p['kind']=='doctor':
        regen=bool(REGEN.search(p['title'])) and conf=='open' and 'regeneration' in p['note']
        if regen:
            for x in rows:
                if cls(x['media'])==cls(p['media']) and rkeys(x)&tk and x['doctor'] in (p['mine'].split('; ')+p['es'].split('; ')):
                    x['applied_ruling']='regeneration story: both Doctors valid, separate beats (The Dude 18:24)'; x['conflicts']=re.sub(r'DOCTOR CONFLICT[^;]*;? ?','',x['conflicts']).strip('; ')
            log['regeneration stories']+=1; continue
        if conf not in('high','medium') or (not p['final'] and not p['change']): continue
        mine=set(p['mine'].split('; '))-{''}; final=set(p['final'].split('; '))-{''}
        for d in mine-final:
            for x in list(rows):
                if x['doctor']==d and cls(x['media'])==cls(p['media']) and rkeys(x)&tk:
                    rows.remove(x); removed.append((x,'Doctor removed: '+p['rule'])); log['combined rows removed (Doctor)']+=1
            for a in list(A):
                if a['Doctor']==d and nk(a['Title']) in tk and cls(a['Medium'])==cls(p['media']):
                    A.remove(a); alog.append(('removed',a['Title'],a['Doctor'],a['Medium'],p['rule'])); log['appearances rows removed']+=1
        for d in final-mine: log['new beats needed (add Doctor)']+=1
        for x in rows:
            if cls(x['media'])==cls(p['media']) and rkeys(x)&tk and x['doctor'] in final:
                x['applied_ruling']=p['rule']; x['conflicts']=re.sub(r'DOCTOR CONFLICT[^;]*;? ?','',x['conflicts']).strip('; ')
    elif p['kind']=='extra media':
        if conf not in('high','medium'): continue
        m=re.match(r'eyespider (\w+) / mine (\w+)',p['media']); es,mi=m.group(1),m.group(2); d=p['mine'].split('; ')[0]
        mine_rows=[x for x in rows if x['doctor']==d and x['status']=='mine only' and 'EXTRA MEDIA' in x['conflicts'] and rkeys(x)&tk]
        es_rows=[x for x in rows if x['doctor']==d and x['status']!='mine only' and x['eyespider_source'] and rkeys(x)&tk and cls(x['eyespider_source'])==es]
        if p['change'].startswith('mark as adaptation'):
            for x in mine_rows:
                x['applied_ruling']='adaptation of the %s story (link to source): %s'%(es.upper() if es=='tv' else es,p['rule']); x['conflicts']=re.sub(r'EXTRA MEDIA VERSION[^;]*;? ?','',x['conflicts']).strip('; '); log['adaptations marked (combined)']+=1
            for a in A:
                if a['Doctor']==d and nk(a['Title']) in tk and cls(a['Medium'])==mi:
                    a['eyespider_change']=(a['eyespider_change']+'; ' if a['eyespider_change'] else '')+'adaptation: link to the %s story (eyespider, 13 Dec)'%es; log['adaptations marked (appearances)']+=1
        elif p['change'].startswith('media change'):
            for x in mine_rows:
                for e in es_rows[:1]:
                    for k in ('in_appearances_list','in_json','in_first_pass'):
                        if x[k] and not e[k]: e[k]=x[k]
                    if x['first_pass_ids']: e['first_pass_ids']=(e['first_pass_ids']+'; ' if e['first_pass_ids'] else '')+x['first_pass_ids']
                    e['applied_ruling']='my %s record is this story (media change to %s)'%(mi,es)
                rows.remove(x); removed.append((x,'media change merged into the eyespider %s row'%es)); log['media changes merged (combined)']+=1
            for a in list(A):
                if a['Doctor']==d and nk(a['Title']) in tk and cls(a['Medium'])==mi:
                    tgt=[b for b in A if b is not a and b['Doctor']==d and nk(b['Title']) in tk and cls(b['Medium'])==es]
                    if tgt: A.remove(a); alog.append(('removed duplicate after media change',a['Title'],d,a['Medium'],''))
                    else:
                        a['eyespider_change']='media changed from %s to %s (eyespider, your 13:10 rule)'%(a['Medium'],CLS_MEDIA.get(es,es)); alog.append(('media changed',a['Title'],d,a['Medium'],CLS_MEDIA.get(es,es))); a['Medium']=CLS_MEDIA.get(es,es)
                    log['media changes (appearances)']+=1
    elif p['kind']=='media':
        d=p['mine'].split('; ')[0]
        for x in rows:
            if x['doctor']==d and x['status']=='both (media differs)' and rkeys(x)&tk:
                x['applied_ruling']='media: go with eyespider (%s)'%x['media']; x['conflicts']=re.sub(r'MEDIA CONFLICT[^;]*;? ?','',x['conflicts']).strip('; '); x['status']='both'; log['media conflicts settled']+=1
rows.sort(key=lambda x:(x['doctor'],x['title'].lower()))
with open(W+'combined_list_v5.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
with open(W+'combined_removed_v1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['reason']+keys)
    for x,r in removed: w.writerow([r]+[x.get(k,'') for k in keys])
with open(W+'doctor_appearances_all_v3.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=akeys);w.writeheader();w.writerows(A)
with open(W+'doctor_appearances_all_v3_changes.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['action','title','doctor','old_medium','new_medium_or_rule']);w.writerows(alog)
left=[x for x in rows if x['conflicts'] and re.sub(r'FOOTNOTE ROW[^;]*;? ?','',x['conflicts']).strip('; ')]
with open(W+'combined_conflicts_left_v5.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(left)
print(len(rows),len(removed),len(A),len(left));print(log)
c=Counter()
for x in rows:
    for fl in x['conflicts'].split('; '):
        if fl: c[re.split(r'[:(]',fl)[0].strip()]+=1
print(c)
