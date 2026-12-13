import pickle,csv,collections,re
rows,out=pickle.load(open('/tmp/resolve_out.pkl','rb'))
W='/home/claude/eyespider_work'
EXCL={'Imposters','Manifestation','Retro-regeneration','Memory'}; SPL={'Separate narratives','Close proximity'}
def ds(s): return [x.strip() for x in s.split(';') if x.strip()]
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
def key(d):
    for i,o in enumerate(ORD):
        if d.startswith(o): return i
    return 99
CAN={'':'','tv':'TV','novel':'Novel','comic':'Comic','audio':'Audio','short story':'Short story','live':'Live','video':'Video','other':'Other','interactive':'Interactive','game':'Game','prose':'Prose','mini':'Video'}
def media(mine,es):
    a=[x.strip() for x in mine.split(';') if x.strip()]; b=es.strip()
    if not b or b.lower()=='other': return (mine or b),'confirmed' if a else 'confirmed'
    if not a: return b,'media change'
    if b in a: return b,'confirmed'
    if b=='TV' and 'Novel' in a: return 'TV','confirmed'
    if b=='Video' and any(x in ('TV','Video') for x in a): return b,'confirmed'
    A=a[0]
    if (A=='Audio' and b in ('Novel','Short story','Comic','TV')) or (A=='Short story' and b=='TV'): return b,'adaptation'
    return b,'media change'
res=[];still=[];stats=collections.Counter()
for o in out:
    m=o['m']; t=m['type of multi doctor story']; ps={p.strip() for p in t.split(';')} if t else set()
    o['t_note']=''
    known=ps<=(EXCL|SPL|{'Direct encounters','Regeneration'})
    if ps and known and (ps<=EXCL or (ps&SPL and ps<=(EXCL|SPL))) and (o['status']=='not in your file yet' or o['status'].startswith('open') or o['status'] in('confirmed','doctor change','media change','doctor and media change')):
        mine=ds(m['your doctor']); es=ds(m['eyespider doctor'])
        if ps<=EXCL:
            if len(mine)==1 and len(es)>1: fd=mine; dres='keep mine (eyespider lists several, but this is not multi-Doctor)'
            elif len(es)==1 and len(mine)>1: fd=es; dres='use eyespider (one Doctor)'
            elif len(es)==1 and len(mine)==1: fd=None; dres='both single and differ'
            else: fd=None; dres='both multi'
            o['rule']='not multi-Doctor (%s)'%t
        else:
            fd=sorted(set(mine)|set(es),key=key) if True else None
            fd=sorted(set(es),key=key)
            o['rule']='split into one beat per Doctor (%s)'%t
        if ps<=EXCL and fd is None:
            if dres=='both multi':
                o['status2']='open: not multi-Doctor, but both columns list several Doctors'; 
            else:
                o['status2']='open: not multi-Doctor; both columns name one Doctor but different ones'
            o['final2']=''; 
        else:
            o['final2']='; '.join(fd)
            if ps<=EXCL:
                o['status2']='confirmed' if set(fd)==set(mine) else 'doctor change'
            else:
                add=[d for d in fd if d not in mine]; rem=[d for d in mine if d not in fd]
                o['status2']='split'
                o['split_add']=add; o['split_rem']=rem
                if not add and not rem: o['status2']='confirmed'
        fm,mst=media(m['your media'],m['eyespider media']); o['final_m2']=fm
        o['mst']=mst
        o['applied']=True
    else: o['applied']=False
for o in out:
    if not o['applied']: continue
    m=o['m']; s2=o['status2']; mst=o['mst']
    if s2.startswith('open'): change='needs your ruling'; st=s2
    else:
        parts=[]
        if s2=='split':
            ds_=o['final2'].split('; ')
            parts.append('split into one beat per Doctor: '+', '.join(ds_)+('; add beat for '+', '.join(o['split_add']) if o['split_add'] else '')+('; check my beat for '+', '.join(o['split_rem'])+' (eyespider does not list)' if o['split_rem'] else ''))
        elif s2=='doctor change': parts.append('doctor: %s -> %s'%(m['your doctor'],o['final2']))
        if mst=='media change': parts.append('media: %s -> %s'%(m['your media'] or '(blank)',o['final_m2']))
        if mst=='adaptation': parts.append('keep as adaptation linked to the %s source of truth'%o['final_m2'])
        change='; '.join(parts) or 'none: my record stands'
        if s2=='split': st='split' if not mst=='media change' else 'split and media change'
        elif s2=='doctor change': st='doctor change' if mst!='media change' else 'doctor and media change'
        else: st='confirmed' if mst in('confirmed',) else mst
    o['final_st']=st;o['final_change']=change;stats[(o['rule'].split(' (')[0],st)]+=1
for k,v in sorted(stats.items()):print(k,v)
pickle.dump(out,open('/tmp/resolve_out2.pkl','wb'))
# write
hdr=['Story title','original mismatch type','your doctor','eyespider doctor','your media','eyespider media','type of multi doctor story','rule applied','outcome','final doctor(s)','final media','proposed change to my data']
n=0
with open(W+'/eyespider_multi_doctor_rulings_applied.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(hdr)
    for o in out:
        if not o['applied']: continue
        m=o['m'];w.writerow([m['Story title'],m['mismatch type'],m['your doctor'],m['eyespider doctor'],m['your media'],m['eyespider media'],m['type of multi doctor story'],o['rule'],o['final_st'],o['final2'],o['final_m2'],o['final_change']]);n+=1
print(n,'rows')
