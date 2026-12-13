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
STD=set(['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth'])
def std(d): return d.split()[0] in STD and d.endswith('Doctor') or d in('War Doctor','Fugitive Doctor')
rows=list(csv.DictReader(open(W+'combined_list_v4.csv',encoding='utf-8-sig')))
FOOT=defaultdict(dict)
for e in csv.DictReader(open(W+'eyespider_complete_adventures_with_story_title_v3.csv',encoding='utf-8')):
    if e['source']=='Unseen adventures and other footnotes' and e['title']:
        kind='appearance' if re.match(r'(Appearances?|Cameos?)\b',e['notes'],re.I) else 'flashback' if re.match(r'(Flashbacks?|Interludes?)\b',e['notes'],re.I) else 'scene'
        FOOT[nk(e['title'])].setdefault(e['doctor'],set()).add(kind)
APP={}
for a in csv.DictReader(open(W+'doctor_appearances_all_v2.csv',encoding='utf-8-sig')): APP.setdefault((nk(a['Title']),a['Doctor']),[]).append(a)
def keyparts(x): return [nk(p) for p in [x['title']]+x['title'].split(' / ')]
G=defaultdict(list)
for x in rows:
    if x['media'].startswith('footnote'): continue
    G[(nk(x['title'].split(' / ')[0]) if x['status']!='mine only' else nk(x['title']),x['media'])].append(x)
out=[]
# ---------- A: doctor conflicts
seen=set()
for x in rows:
    if 'DOCTOR CONFLICT' not in x['conflicts'] or x['ruling_on_file']: continue
    k=(nk(x['title'].split(' / ')[0]),x['media'])
    # use all key parts for grouping
    gk=(frozenset(keyparts(x)),)
    members=[y for y in rows if not y['media'].startswith('footnote') and cls(y['media'])==cls(x['media']) and set(keyparts(y))&set(keyparts(x))]
    sig=(frozenset(nk(y['title']) for y in members),cls(x['media']))
    if sig in seen: continue
    seen.add(sig)
    Dm={y['doctor'] for y in members if y['status']=='mine only' or y['in_appearances_list'] or y['in_json'] or y['in_first_pass']}
    De={y['doctor'] for y in members if y['eyespider_source'] and y['status']!='mine only'}
    fk=set()
    for y in members: fk|=set(keyparts(y))
    fd={}
    for kk in fk:
        for d,ks in FOOT.get(kk,{}).items(): fd.setdefault(d,set()).update(ks)
    Dfa={d for d,ks in fd.items() if ks&{'appearance','scene'}}
    Dff={d for d,ks in fd.items() if ks=={'flashback'}}
    flash_remove=(Dm&Dff)-De-Dfa
    De=De|Dfa
    Dm_only=Dm-De; De_only=De-Dm
    title=x['title']
    if not(Dm_only or De_only or flash_remove): continue
    if flash_remove and not (Dm_only-flash_remove) and not De_only:
        out.append(dict(kind='doctor',title=title,media=x['media'],mine=sorted(Dm),es=sorted(De),rule='eyespider lists this Doctor only as a flashback: not an appearance (your 14:44 Earthshock rule)',final=sorted(Dm-flash_remove),change='; '.join('remove '+d for d in sorted(flash_remove)),conf='medium',note='check regeneration/flashback'));continue
    if any(not std(d) for d in Dm|De):
        out.append(dict(kind='doctor',title=title,media=x['media'],mine=sorted(Dm),es=sorted(De),rule='variant or non-standard label involved',final='',change='',conf='open',note='parked: variant labels to be ruled later'));continue
    # rule 1 blank
    if not Dm or not De: continue
    P={d:bool(APP.get((nk(t),d))) for d in Dm|De for t in [title]}
    if len(De)<len(Dm): final=De; rule='fewest Doctors (eyespider set is smaller)'; conf='high'
    elif len(Dm)<len(De): final=Dm; rule='fewest Doctors (my set is smaller)'; conf='high'
    else:
        pm={d for d in Dm if P[d]}; pe={d for d in De if P[d]}
        if Dm_only and De_only and all(P[d] for d in Dm|De): final=Dm|De; rule='duplicate title: both Doctors have it in the appearances list, keep both'; conf='medium'
        elif pm and not pe: final=Dm; rule='title+media found in appearances list for my Doctor only'; conf='medium'
        elif pe and not pm: final=De; rule='title+media found in appearances list for eyespider Doctor only'; conf='medium'
        else: final=De; rule='no appearances-list match for my Doctor: go with eyespider'; conf='low'
    rem=sorted(Dm-final); add=sorted(final-Dm)
    ch='; '.join(['remove '+d for d in rem]+['add '+d+' (new beat)' for d in add])
    origins=sorted({o for y in members if y['status']=='mine only' for o in ([ 'appearances list' ] if y['in_appearances_list'] else [])+(['JSON'] if y['in_json'] else [])+(['first-pass'] if y['in_first_pass'] else [])})
    out.append(dict(kind='doctor',title=title,media=x['media'],mine=sorted(Dm),es=sorted(De),rule=rule,final=sorted(final),change=ch,conf=conf,note='my records in: '+', '.join(origins)))
# ---------- B: extra media versions
for x in rows:
    if 'EXTRA MEDIA VERSION' not in x['conflicts'] or x['ruling_on_file']: continue
    m=re.search(r'has this title for (.*?) as (.*?), mine also has it as (\w+)',x['conflicts']); es,mi=m.group(2),m.group(3)
    recs=APP.get((nk(x['title']),x['doctor']),[])
    series=' '.join(a['Series'] for a in recs if a['Medium'] in('Novel','Prose','Short story','Audio','Comic'))
    if es=='tv' and mi=='prose' and re.search(r'novelisation',series,re.I): rule,ch,conf='adaptation: Target/BBC novelisation of the TV story','mark as adaptation, link to the TV story','high'
    elif es=='tv' and mi=='prose': rule,ch,conf='Novel vs TV: TV is correct (your 11:29 rule), check for a duplicate of the existing TV beat','media change to TV (or remove if duplicate)','medium'
    elif es in('game','audio','comic') and mi=='prose' or es=='prose' and mi=='comic' or es=='audio' and mi=='tv': rule,ch,conf='media conflict: go with eyespider (your 13:10 rule), as in %d earlier rulings'%{'game':18,'audio':6,'comic':2,'prose':1}.get(es,1),'media change to '+es,'medium'
    elif es=='tv' and mi in('audio','comic'): rule,ch,conf='adaptation of a TV story (pattern from tv/audio rulings)','mark as adaptation, link to the TV story','medium'
    else: rule,ch,conf='no earlier pattern','','open'
    out.append(dict(kind='extra media',title=x['title'],media='eyespider %s / mine %s'%(es,mi),mine=[x['doctor']],es=[x['doctor']],rule=rule,final='',change=ch,conf=conf,note='series: '+series[:60]))
# ---------- C: media conflicts
for x in rows:
    if 'MEDIA CONFLICT' not in x['conflicts'] or x['ruling_on_file']: continue
    m=re.search(r'eyespider (.*?), mine (.*)',x['conflicts'].split(';')[0])
    out.append(dict(kind='media',title=x['title'],media=x['conflicts'].split(';')[0][16:],mine=[x['doctor']],es=[x['doctor']],rule="go with eyespider unless it says 'other' (your 13:10 rule)",final='',change='media change to '+x['media'],conf='high',note=''))
for o in out:
    if False:
        o['conf']='open'; o['note']='regeneration scene: the new Doctor appears at the end (cf. The Doctor Falls ruling); check before removing. '+o['note']
RP={nk(r['story']):r for r in csv.DictReader(open(W+'reprint_single_doctor_v2.csv',encoding='utf-8-sig'))}
for o in out:
    if o['kind']=='doctor' and nk(o['title']) in RP and o['media'] in('Comic',):
        r=RP[nk(o['title'])]; mine=set(o['mine'].split('; ')) if isinstance(o['mine'],str) else set(o['mine'])
        o['final']=r['keep']; o['rule']='TV Comic / TV Action reprint: single Doctor, keep the earliest (The Dude 18:21)'
        o['change']='; '.join(['remove '+d for d in sorted(mine-{r['keep']})]); o['conf']='high'
    if o['title']=='A Good Man Goes to War': o['rule']='keep: all nine beats valid (The Dude 18:17)'; o['change']='none'; o['conf']='resolved'
    if o['kind']=='doctor' and re.search(r'regenerat|episode \d|part \d',o['title'],re.I) and o['change'] and o['conf']!='resolved':
        o['conf']='open'; o['note']='regeneration scene: both Doctors valid, separate beats (The Dude 18:24). '+o['note']
cols=['kind','title','media','mine','es','rule','final','change','conf','note']
for o in out:
    for k in ('mine','es','final'):
        if isinstance(o[k],(list,set)): o[k]='; '.join(o[k])
with open(W+'open_conflicts_proposed_v5.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(out)
print(len(out),Counter(o['kind'] for o in out));print(Counter((o['kind'],o['conf']) for o in out))
print(Counter(o['rule'][:50] for o in out if o['kind']=='doctor').most_common(8))
