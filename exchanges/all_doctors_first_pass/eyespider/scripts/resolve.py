import csv,re,unicodedata,collections
W='/home/claude/eyespider_work'
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t).strip(); t=re.sub(r'^(the|a|an) ','',t); return t.replace(' ','')
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def docs(s):
    out=[];unk=[]
    for t in re.split(r'[;,]',s or ''):
        t=t.strip()
        if not t: continue
        if t.isdigit() and 1<=int(t)<=15: out.append(ORD[int(t)-1]+' Doctor')
        elif t.lower() in('w','war'): out.append('War Doctor')
        elif t.isdigit(): unk.append(t)
        else: out.append(t)
    return frozenset(out),unk
def media(s):
    s=(s or '').strip().lower()
    return {'':'', 'game':'game','video game':'game','interactive':'game','mini':'mini','video':'mini','webcast':'mini','minisode':'mini','home video':'mini',
            'tv':'tv','audio':'audio','comic':'comic','novel':'novel','short story':'short story','prose':'prose','other':'other','live':'live','stage play':'live'}.get(s,s)
def mset(s):
    return {media(x) for x in (s or '').split(';') if x.strip()} or {''}
H=[r for r in csv.reader(open('/mnt/user-data/uploads/cd016250-eyespider_mismatches_with_multi_doctor_type.csv',encoding='utf-8-sig')) if r and r[0] and r[0]!='Story title']
M=list(csv.DictReader(open(W+'/eyespider_mismatches_with_multi_doctor_type.csv',encoding='utf-8')))
idx=collections.defaultdict(list)
for m in M: idx[nk(m['Story title'])].append(m)
used=set()
def find(h):
    c=[m for m in idx.get(nk(h[0]),[]) if id(m) not in used]
    if not c: return None
    def sc(m):
        s=0
        em=mset(m['eyespider media'])
        if media(h[5]) in em or (media(h[5])=='' ): s+=2
        if h[1] and h[1]==m['mismatch type']: s+=1
        if docs(h[3])[0]==docs(m['eyespider doctor'].replace('; ',','))[0]: s+=2
        if h[2] and h[2]==m['your doctor']: s+=2
        if h[4] and h[4].strip() and h[4]==m['your media']: s+=1
        return s
    c.sort(key=sc,reverse=True); return c[0]
rows=[]
for h in H:
    title,typ,yd,ed,ym,em,multi,extra=h
    m=find(h)
    if m: used.add(id(m))
    mine_d=docs(m['your doctor'].replace('; ',','))[0] if m else frozenset()
    mine_m=m['your media'] if m else ym
    es_d=docs(m['eyespider doctor'].replace('; ',','))[0] if m else frozenset()
    es_m=m['eyespider media'] if m else em
    # his resolved values
    hd,unk=docs(ed); 
    MARK={'','wiki list','owner ruling 11 Dec','audit finding, not a ruling'}
    reviewed = (not yd.strip()) or bool(re.search(r'\d',ed)) or (extra.strip() not in MARK) or not typ
    # doctor resolution
    if hd: final_d=hd
    else: final_d=mine_d
    # media resolution (his rules)
    fm_e=media(em) if em.strip() else media(es_m.split(';')[0] if es_m else '')
    ym_set=mset(mine_m) if mine_m.strip() else {''}
    if fm_e in ('',): fm=sorted(ym_set)[0]
    elif fm_e=='other': fm=sorted(ym_set)[0] if sorted(ym_set)[0] else 'other'
    else: fm=fm_e
    rows.append(dict(title=title,typ=typ,m=m,mine_d=mine_d,mine_m=mine_m,es_d=es_d,es_m=es_m,final_d=final_d,final_m=fm,
                     reviewed=reviewed,multi=multi,extra=extra,unk=unk,ym_set=ym_set,fm_e=fm_e,h=h))
print(len(rows),'his rows;',sum(1 for r in rows if r['m'])  ,'matched to my mismatch rows;',sum(1 for r in rows if not r['m']),'added by him')
import pickle; pickle.dump(rows,open('/tmp/resolve_rows.pkl','wb'))

# ---------- outcome per row of MY mismatch file, title-level (so two-story titles like Davros work)
byT=collections.defaultdict(list)
for r in rows: byT[nk(r['title'])].append(r)
def consistent(mine_set,fm):
    if fm=='' or fm in mine_set: return True
    if 'prose' in mine_set and fm in ('novel','short story'): return True
    return False
out=[]
for m in M:
    k=nk(m['Story title'])
    if k not in byT: out.append(dict(m=m,status='not in your file yet',row=None)); continue
    mine_d=docs(m['your doctor'].replace('; ',','))[0]; mine_ms=mset(m['your media']); es_ms=mset(m['eyespider media'])
    F=byT[k]; res=None
    for r in F:                                  # 1 a row of his equals my record
        if r['final_d']==mine_d and consistent(mine_ms,r['final_m']): res=('confirmed',r); break
    if not res:
        for r in F:                              # 2 same doctors, media differs from mine
            if r['final_d']==mine_d and r['final_m'] in es_ms|{'tv','mini','game','audio','comic','novel','short story','other'}:
                res=('media change',r); break
    if not res:
        for r in F:                              # 3 hand-edited row names other doctors
            if r['reviewed'] and (r['final_m'] in es_ms or consistent(mine_ms,r['final_m'])):
                res=('doctor change' if consistent(mine_ms,r['final_m']) else 'doctor and media change',r); break
    if not res: out.append(dict(m=m,status='open: doctors differ and the row is not reviewed',row=F[0])); continue
    out.append(dict(m=m,status=res[0],row=res[1]))
print(collections.Counter(o['status'] for o in out))
import pickle; pickle.dump((rows,out),open('/tmp/resolve_out.pkl','wb'))
for st in ('doctor change','doctor and media change','open: doctors differ and the row is not reviewed'):
    print('====',st)
    for o in [x for x in out if x['status']==st]:
        m=o['m']; r=o['row']; print(' ',m['Story title'][:34],'|',m['mismatch type'],'| mine:',m['your doctor'][:28],m['your media'],'| es:',m['eyespider doctor'][:28],m['eyespider media'],'-> final:',';'.join(sorted(r['final_d']))[:34],r['final_m'])
