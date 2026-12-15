import csv,json,glob,re,pickle,collections,os
R='/home/claude/ch_wt/'; D=R+'docs/eyespider_combined_list/'
def n(t):
    t=(t or "").lower().replace("&","and").replace("’","'").replace("'","")
    t=re.sub(r"^(the|a|an) ","",t); return re.sub(r"\s+"," ",re.sub(r"[^a-z0-9 ]"," ",t)).strip()
wpages=pickle.load(open('/tmp/wk/pages.pkl','rb'))
textout={tuple(r['beat ids'] for _ in [0]):r for r in pickle.load(open('/tmp/cx/out.pkl','rb'))}
tx={r['beat ids']:r for r in pickle.load(open('/tmp/cx/out.pkl','rb'))}
beats={}
for f in glob.glob(R+'data/*.json'):
    for b in json.load(open(f)).get('beats',[]): beats[b['id']]=b
applied={r['beat id'] for r in csv.DictReader(open(D+'ahistory_dates_applied_v1.csv',encoding='utf-8-sig'))}
widx=collections.defaultdict(list)
for t in wpages:
    m=re.match(r'^(.*?)\s*\((.*?)\)$',t); base,suf=(m.group(1),m.group(2)) if m else (t,'')
    widx[n(base)].append((t,suf))
SUF={'TV':('TV story',),'Novel':('novel',),'Audio':('audio story',),'Comic':('comic story',),'Prose':('short story','novel','novella'),'Short story':('short story',),'Video':('webcast','TV story'),'Interactive':('video game','interactive story')}
def clean(x): return re.sub(r'&lt;ref.*?&lt;/ref&gt;|&lt;.*?&gt;|\{\{.*?\}\}','',x,flags=re.S)
def wiki(title,med):
    c=[t for t,s in widx.get(n(title),[]) if s in SUF.get(med,())]
    if not c: return None
    t=wpages[c[0]]
    m=re.search(r'\|\s*setting\s*=(.*?)(?=\n\s*\|)',t,re.S); st=m.group(1) if m else ''
    full=st; refs=' '.join(re.findall(r'&lt;ref.*?&lt;/ref&gt;',st,re.S))
    st2=clean(st)
    yrs={int(y.replace(',','')) for y in re.findall(r'(?<![\d,])(\d{1,3},\d{3}|\d{3,4})(?![\d,])',st2) if 1<=int(y.replace(',',''))<=999999}
    dec={int(x) for x in re.findall(r'\b(\d{3}0)s\b',st2)}
    cen={int(x) for x in re.findall(r'(\d+)(?:st|nd|rd|th) century',st2)}
    cats=[int(x) for x in re.findall(r'\[\[Category:Stories set in (\d{3,4})\]\]',t)]
    body=t[t.find("'''"):] if "'''" in t else t
    body=re.sub(r'\[\[Category:[^\]]*\]\]','',body); body=re.sub(r'(?i)release date[^\n]*','',body)
    bc=collections.Counter(int(y) for y in re.findall(r'(?<![\d,])(1[0-9]{3}|2[0-9]{3}|[3-9][0-9]{3})(?![\d,])',clean(body)))
    return dict(body=bc,page=c[0],yrs=yrs,dec=dec,cen=cen,cats=cats,ref=bool(refs.strip()),raw=re.sub(r'\s+',' ',st2)[:100])
def covers(w,y):
    if not w: return False
    if y>0:
        if int(y) in w['yrs'] or int(y) in w['cats']: return True
        if (int(y)//10*10) in w['dec']: return True
        if not w['yrs'] and (int(y)-1)//100+1 in w['cen']: return True
    else:
        return int(y) in w['yrs']
    return False
def weak(b,rel):
    y=b.get('year')
    if not isinstance(y,(int,float)): return None
    if abs(y/50-round(y/50))<0.0005 and abs(y)>=100: return 'multiple of 50'
    if any(abs(y-r)<=1.01 for r in rel): return 'near release year'
    return None
rel=collections.defaultdict(set)
for r in csv.DictReader(open(D+'doctor_appearances_all_v4.csv',encoding='utf-8-sig')):
    m=re.search(r"\b(19\d\d|20\d\d)\b",r['Release date'] or '')
    if m: rel[n(re.sub(r"\s*\(.*?\)$","",r['Title']))].add(int(m.group(1)))
SEP={'THE CHASE!','THE STAR BEAST','THE POWER OF THE DALEKS','DOMINION','EMPIRE OF DEATH','THE PARTING OF THE WAYS','THE EIGHT DOCTORS','THE FIVE DOCTORS','THE DYING DAYS','COMBAT ROCK'}
unres=[]
__file__='/home/claude/eyespider_scripts/ahistory_apply.py'
exec(open('/home/claude/eyespider_scripts/ahistory_apply.py').read().split('applied = []; conflicts = []')[0].replace('prop = list(csv.DictReader(open(D + "ahistory_vs_beats_v1.csv", encoding="utf-8")))','prop=[]'))
res=[]
for r in csv.DictReader(open(D+'ahistory_conflicts_v1.csv',encoding='utf-8-sig')):
    ids=[i for i in r['beat ids'].split(';') if i in beats]
    if all(i in applied for i in ids) or r['ahistory_title'] in SEP: continue
    A=sorted({int(x) for x in re.findall(r'-?\d+',r['ahistory_years'])})
    pg,ft=foot(r['ahistory_title']); mo=media_of(ft) if ft else None
    bm={beats[i]['v2'].get('media') for i in ids if beats[i]['v2'].get('media') and not str(beats[i]['v2']['media']).startswith('footnote')}
    med=sorted(bm)[0] if bm else None
    row=dict(r); row['verdict']='';row['why']='';row['apply']=''
    if mo is not None and bm and not (mo & bm):
        row['verdict']='different story sharing the title'; row['why']="AHistory's entry is %s; this beat is %s"%('/'.join(sorted(mo)),'/'.join(sorted(map(str,bm)))); res.append(row); continue
    title=re.sub(r'\s*\(.*?\)$','',beats[ids[0]]['title'])
    pm=None
    if mo:
        for k_ in ('TV','Novel','Audio','Comic','Short story'):
            if k_ in mo or (k_=='Novel' and 'Prose' in mo): pm=k_; break
    w=wiki(title,pm or med or 'TV')
    t=tx.get(r['beat ids'],{})
    ahT={}; ourT={}
    for tok in (t.get('ah_in_text') or '').split(';'):
        if tok: y,c=tok.split(':'); a,d=c.split('/'); ahT[int(y)]=(int(a),int(d))
    for tok in (t.get('our_in_text') or '').split(';'):
        if tok: y,c=tok.split(':'); a,d=c.split('/'); ourT[int(y)]=(int(a),int(d))
    ours=sorted({b['year'] for i in ids for b in [beats[i]] if isinstance(b.get('year'),(int,float))})
    ev=[]
    if w and w.get('body'):
        ev.append('wiki body: AH %s, ours %s'%({a:w['body'].get(a,0) for a in A if a>0},{int(o):w['body'].get(int(o),0) for o in ours}))
    if w: ev.append('wiki setting: years %s decades %s centuries %s (%s)'%(sorted(w['yrs'])[:5],sorted(w['dec']),sorted(w['cen']),w['page']))
    if t.get('text_files'): ev.append('text: AH %s; ours %s'%(t.get('ah_in_text'),t.get('our_in_text')))
    row['evidence']=' | '.join(ev)
    wc_ah=[a for a in A if covers(w,a)]; wc_our=[o for o in ours if covers(w,o)]
    tx_ah=[a for a,(x,y) in ahT.items() if x>=2 or y>=1]; tx_our=[o for o,(x,y) in ourT.items() if x>=2 or y>=1]
    relset=rel.get(n(title),set())
    wk=all(weak(beats[i],relset) for i in ids)
    one=len(A)==1
    if wc_our and (wc_ah or tx_ah):
        row['verdict']='ours is one era of the story (wiki/text cover ours too); AHistory date is another era: possible missing beat'; row['why']='wiki covers both'
    elif wc_our or tx_our:
        row['verdict']='keep ours: wiki/text support our date'
    elif one and (wc_ah or tx_ah) and not (wc_our or tx_our):
        row['verdict']='apply AHistory: %s corroborates'%('wiki' if wc_ah else 'text'); row['apply']='1'
    elif one and w and w['body'].get(A[0],0)>=1 and not any(w['body'].get(int(o),0) for o in ours):
        row['verdict']='proposed (not applied): the wiki page text mentions AHistory\'s year %d (%d times) and not ours'%(A[0],w['body'][A[0]])
    elif one and wk and (not ft or mo is None or True):
        row['verdict']='apply AHistory: our date looks inferred'; row['apply']='1' if ft else ''
        if not ft: row['verdict']='our date looks inferred but no footnote found to confirm the story'
    elif len(A)>1:
        row['verdict']='AHistory lists several dates: possible missing beats; none matches ours'
    else:
        row['verdict']='unresolved'
        # cause
        row['why']='wiki gives no usable year' if not w or not (w['yrs'] or w['dec'] or w['cen']) else 'wiki setting covers neither'
    res.append(row)

bytitle=collections.defaultdict(list)
for r in res: bytitle[r['ahistory_title']].append(r)
for t,rs in bytitle.items():
    if any(r['verdict'].startswith(('keep ours','ours is one era')) for r in rs):
        for r in rs:
            if r['apply']=='1': r['apply']='';r['verdict']='kept: another beat of this story is supported by the wiki or book'
    # an apply row is dropped if the group has a media-mismatch sibling with the same Doctor? keep simple
for r in res:
    if r['apply']=='1':
        A=[int(x) for x in re.findall(r'-?\d+',r['ahistory_years'])]
        ids=[i for i in r['beat ids'].split(';') if i in beats]
        pg_,ft_=foot(r['ahistory_title']); mo_=media_of(ft_) if ft_ else None
        okids=[i for i in ids if beats[i]['v2'].get('media') in (mo_ or {beats[i]['v2'].get('media')})]
        r['apply_ids']=';'.join(okids)
        ys={round(beats[i]['year']) for i in okids}
        weakall=all(weak(beats[i],rel.get(n(re.sub(r"\s*\(.*?\)$","",beats[i]['title'])),set())) for i in okids)
        if abs(A[0])>20000 or any(abs(beats[i]['year'])>20000 for i in okids): r['apply']='';r['verdict']='large year: for The Dude (AHistory %d, ours %s)'%(A[0],r['our_years'])
        elif not okids: r['apply']='';r['verdict']='no beat of the right medium'
        elif len(ys)>1 and not weakall and 'corroborates' not in r['verdict']: r['apply']='';r['verdict']='several beats at different years: for The Dude'
        elif len(ys)>1 and 'corroborates' in r['verdict'] and not weakall: r['apply']='';r['verdict']='several beats at different years: for The Dude'
pickle.dump(res,open('/tmp/rv/res.pkl','wb'))
print(len(res),collections.Counter(r['verdict'].split(':')[0] for r in res))
for r in res:
    if r['apply']=='1': print('APPLY',r.get('apply_ids'),'|',r['ahistory_title'],r['doctor'][:6],r['our_years'][:20],'->',r['ahistory_years'],'|',r['verdict'])
