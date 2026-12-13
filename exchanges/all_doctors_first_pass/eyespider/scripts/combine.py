import csv,re,glob,json,unicodedata
from collections import defaultdict,Counter
W='/home/claude/eyespider_work/';AF='/home/claude/af_wt/';D=AF+'exchanges/all_doctors_first_pass/'
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
code2doc={'%02d'%(i+1):ORD[i]+' Doctor' for i in range(15)};code2doc.update({'WD':'War Doctor','FD':'Fugitive Doctor'})
ord2doc={str(i+1)+s:ORD[i]+' Doctor' for i,s in enumerate(['st','nd','rd']+['th']*12)}
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
def cls(m):
    m=(m or '').lower().replace('notvalid ','').strip()
    if m in('tv','minisode','feature','theatrical film','home video','webcast','video','mini-episode','tv episodes','additional video','untelevised'): return 'tv'
    if m in('novel','short story','prose','novels','short stories','short','novel; prose'): return 'prose'
    if m in('audio','audio adventures'): return 'audio'
    if m in('comic','comics','comic strips'): return 'comic'
    if m in('video game','game','games','interactive','interactive material'): return 'game'
    if m in('stage play','live','live performances'): return 'live'
    return 'other'
JCAT={'novel':'prose','short':'prose','tv':'tv','comic':'comic','audio':'audio','game':'game','stage':'live'}
def jdoc(s):
    m=re.match(r'(\d+(?:st|nd|rd|th)) Doctor$',s)
    if m: return ord2doc.get(m.group(1))
    return s
mine=defaultdict(lambda:{'titles':set(),'orig':set(),'ids':set(),'media':set()})
def addm(doc,title,c,orig,ident='',media=''):
    r=mine[(doc,nk(title),c)]; r['titles'].add(title); r['orig'].add(orig)
    if ident: r['ids'].add(ident)
    if media: r['media'].add(media)
for a in csv.DictReader(open(W+'doctor_appearances_all_v2.csv',encoding='utf-8-sig')):
    addm(a['Doctor'],a['Title'],cls(a['Medium']),'appearances list','',a['Medium'].replace('NOTVALID ',''))
for f in glob.glob(AF+'data/doctor_*.json'):
    for b in json.load(open(f))['beats']:
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',b['title']).strip()
        addm(jdoc(b['doctor']),t,JCAT.get(b.get('category'),'other'),'app JSON',b.get('id',''),b.get('category',''))
for code,d in code2doc.items():
    fs=glob.glob(D+'doctor_%s_first_pass_v*.csv'%code)
    if not fs: continue
    f=max(fs,key=lambda p:int(re.search(r'_v(\d+)',p).group(1)))
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        t=re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',r['title']).strip()
        addm(d,t,cls(r['medium']),'first-pass',r['source_id'],r['medium'])
st=list(csv.DictReader(open(D+'eyespider_new_rows_other_doctors_v1.csv',encoding='utf-8-sig')))
for r in st:
    d=r.get('target_doctor') or ''
    if d and r.get('title'): addm(d,r['title'],cls(r.get('medium','')),'staged (no first-pass file)',r.get('source_id',''),r.get('medium',''))
print('my records',len(mine),'staged',len(st))
# pending JSON edits
pend=set()
for x in csv.DictReader(open(W+'appearances_list_only_rows.csv',encoding='utf-8-sig')):
    if x['where the record lives']=='JSON': pend.add((nk(x['story']),x['Doctor'],x['change needed']))
# eyespider
FN='Unseen adventures and other footnotes'
E=list(csv.DictReader(open(W+'eyespider_complete_adventures_with_story_title_v3.csv',encoding='utf-8')))
STD=set(code2doc.values())|{'Fourteenth Doctor'}
mine_by_dn=defaultdict(list)
for (d,n,c) in mine: mine_by_dn[(d,n)].append(c)
used=set(); rows=[]
for e in E:
    t=e['story_title'] or e['title']
    if not t: rows.append(dict(e=e,t='',keys=[],status='no title')); continue
    parts=[t]+[p for p in t.split(' / ')] if ' / ' in t else [t]
    keys=list(dict.fromkeys(nk(p) for p in parts))
    rows.append(dict(e=e,t=t,keys=keys))
# eyespider story-level doctor sets by (nk,cls)
def ecls(e):
    return cls(e['source']) if e['source']!=FN else None
es_docs=defaultdict(set)
for r in rows:
    e=r['e']; c=ecls(e)
    if c is None: continue
    for k in r['keys']: es_docs[(k,c)].add(e['doctor'])
out=[]
for r in rows:
    e=r['e']; doc=e['doctor']; c=ecls(e); fl=[]; t=r['t']
    rec=dict(doctor=doc,title=t,media=e['source'] if c else 'footnote (scene in another story)',status='',eyespider_source=e['source'],eyespider_publication=e['Publication'],eyespider_seq=e['seq'],in_appearances_list='',in_json='',in_first_pass='',my_titles='',my_media='',first_pass_ids='',conflicts='',notes='')
    if 'status' in r: rec['status']='eyespider only';fl.append('NO TITLE');rec['conflicts']='; '.join(fl);out.append(rec);continue
    found=None;mc=None
    allf=[(doc,k,c) for k in r['keys'] if c and (doc,k,c) in mine]
    for ff in allf: used.add(ff)
    if allf: found=allf[0]
    if not found:
        for k in r['keys']:
            cl=mine_by_dn.get((doc,k),[])
            if cl:
                if c is None: found=(doc,k,cl[0]);break
                mc=(doc,k,cl)
    if found:
        m={'titles':set(),'orig':set(),'ids':set(),'media':set()}
        for ff in (allf or [found]):
            mm=mine[ff]
            for kk in m: m[kk]|=mm[kk]
        rec['status']='both'
    elif mc:
        rec['status']='both (media differs)'; fl.append('MEDIA CONFLICT: eyespider %s, mine %s'%(e['source'],', '.join(sorted(set(mc[2]))))); 
        for cc in mc[2]: used.add((mc[0],mc[1],cc))
        m={'titles':set(),'orig':set(),'ids':set(),'media':set()}
        for cc in mc[2]:
            mm=mine[(mc[0],mc[1],cc)]
            for kk in m: m[kk]|=mm[kk]
    else:
        m=None; rec['status']='eyespider only'
    if m:
        rec['in_appearances_list']='yes' if 'appearances list' in m['orig'] else ''
        rec['in_json']='yes' if 'app JSON' in m['orig'] else ''
        rec['in_first_pass']='yes' if ('first-pass' in m['orig'] or any(o.startswith('staged') for o in m['orig'])) else ''
        rec['my_titles']='; '.join(sorted(m['titles'])) if m['titles']!={t} else ''
        rec['my_media']='; '.join(sorted(m['media']));rec['first_pass_ids']='; '.join(sorted(m['ids']))
    if e['source']==FN: fl.append('FOOTNOTE ROW (scene inside another story, not a separate story)')
    if doc not in STD: fl.append('NOT A STANDARD DOCTOR SECTION (%s)'%doc)
    if e.get('footnote_flags') and 'REPEATED' in e['footnote_flags']: fl.append('REPEATED FOOTNOTE (same Doctor and story, different scene)')
    if e['source']==FN and 'SEVERAL' in (e.get('footnote_flags') or ''): fl.append('SEVERAL LINKED STORIES (title blank)')
    rec['conflicts']='; '.join(fl); out.append(rec)
# mine-only
for key,m in mine.items():
    if key in used: continue
    doc,k,c=key
    rec=dict(doctor=doc,title=sorted(m['titles'])[0],media=c,status='mine only',eyespider_source='',eyespider_publication='',eyespider_seq='',
      in_appearances_list='yes' if 'appearances list' in m['orig'] else '',in_json='yes' if 'app JSON' in m['orig'] else '',
      in_first_pass='yes' if any(o in('first-pass',) or o.startswith('staged') for o in m['orig']) else '',my_titles='; '.join(sorted(m['titles'])) if len(m['titles'])>1 else '',my_media='; '.join(sorted(m['media'])),first_pass_ids='; '.join(sorted(m['ids'])),conflicts='',notes='')
    fl=[]
    others=es_docs.get((k,c))
    if others and doc in others:
        pass
    elif others:
        fl.append('DOCTOR CONFLICT: eyespider lists this story (same media) for %s, not %s'%(', '.join(sorted(others)),doc))
    else:
        cs={cc for (kk,cc) in es_docs if kk==k}
        same=[cc for cc in cs if doc in es_docs[(k,cc)]]
        if same:
            fl.append('EXTRA MEDIA VERSION IN MY DATA: eyespider has this title for %s as %s, mine also has it as %s (adaptation or duplicate?)'%(doc,', '.join(sorted(same)),c))
        elif cs:
            rec['notes']='title also used by another story: eyespider has it as %s for %s'%(', '.join(sorted(cs)),', '.join(sorted({d for cc in cs for d in es_docs[(k,cc)]})))
    if doc not in STD: fl.append('NONSTANDARD DOCTOR LABEL IN MY DATA (%s)'%doc)
    if 'app JSON' in m['orig'] and any(p[0]==k and p[1]==doc for p in pend): fl.append('PENDING JSON EDIT (your ruling, JSON not yet changed)')
    rec['conflicts']='; '.join(fl); out.append(rec)
# eyespider doctors vs mine for matched stories: story has eyespider Doctor X but mine lacks Doctor X for that story
mine_docs=defaultdict(set)
for (d,n,c) in mine: mine_docs[(n,c)].add(d)
for rec in out:
    if rec['status']=='eyespider only' and rec['media'] not in('footnote (scene in another story)',) and rec['title']:
        c=cls(rec['eyespider_source']); k=[nk(rec['title'])]+[nk(p) for p in rec['title'].split(' / ')]
        od=set()
        for kk in k: od|=mine_docs.get((kk,c),set())
        if od: rec['conflicts']=(rec['conflicts']+'; ' if rec['conflicts'] else '')+'DOCTOR CONFLICT: my data lists this story (same media) for %s, not %s'%(', '.join(sorted(od)),rec['doctor'])
for rec in out:
    if rec['eyespider_source'] and rec['media'] in ESM if False else False: pass
ESM={'TV episodes':'TV','Novels':'Novel','Comic strips':'Comic','Short stories':'Short story','Audio adventures':'Audio','Interactive material':'Interactive','Live performances':'Live','Additional video':'Video','Oddities':'Other'}
for rec in out:
    if rec['eyespider_source'] in ESM: rec['media']=ESM[rec['eyespider_source']]
    elif rec['status']=='mine only': rec['media']={'tv':'TV','prose':'Prose','audio':'Audio','comic':'Comic','game':'Interactive','live':'Live','other':'Other'}.get(rec['media'],rec['media'])
# duplicate title+doctor
def mk(r): return (r['doctor'],nk(r['title']),r['media'])
cnt=Counter(mk(r) for r in out if r['title'] and not r['media'].startswith('footnote'))
for r in out:
    if r['title'] and not r['media'].startswith('footnote') and cnt[mk(r)]>1:
        r['conflicts']=(r['conflicts']+'; ' if r['conflicts'] else '')+'SAME DOCTOR, TITLE AND MEDIA ON %d ROWS (duplicate title or duplicate record)'%cnt[mk(r)]
cols=['doctor','title','media','status','conflicts','eyespider_source','eyespider_publication','eyespider_seq','in_appearances_list','in_json','in_first_pass','first_pass_ids','my_titles','my_media','notes']
out.sort(key=lambda r:(r['doctor'],r['title'].lower()))
with open(W+'combined_list_v1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(out)
cf=[r for r in out if r['conflicts']]
with open(W+'combined_conflicts_v1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(cf)
print('rows',len(out),Counter(r['status'] for r in out))
c=Counter()
for r in out:
    for x in r['conflicts'].split('; '):
        if x: c[re.split(r'[:(]',x)[0].strip()]+=1
print(c); print('rows with conflicts',len(cf),'rows without',len(out)-len(cf))
