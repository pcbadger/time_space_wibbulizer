import pickle,csv,collections,re,sys
sys.path.insert(0,'/home/claude/eyespider_scripts')
rows,out=pickle.load(open('/tmp/resolve_out.pkl','rb'))
out2=pickle.load(open('/tmp/resolve_out2.pkl','rb'))
for a,b in zip(out,out2):
    a['applied']=b['applied']
    if b['applied']: a.update({k:b[k] for k in ('final_st','final2','final_m2','final_change','rule')})
W='/home/claude/eyespider_work'
LAB={'tv':'TV','mini':'Mini-episode / video','game':'Game / interactive','audio':'Audio','comic':'Comic','novel':'Novel','short story':'Short story','live':'Live','other':'Other','prose':'Prose','':''}
def fd(r): return '; '.join(sorted(r['final_d'])) if r else ''
res=[]; still=[]
import re as _re
def _nk(t): return _re.sub(r'[^a-z0-9]','',t.lower())
ADAPT=0
for o in out:
    m=o['m']; r=o['row']; k=_nk(m['Story title']); mt=m['mismatch type']
    o['note']=''
    if o['applied'] and k not in ('screamoftheshalka','thefeastofthestone','theultimateadventure','shada'):
        o['status']=o['final_st']; o['note']='The Dude 13:26 multi-Doctor ruling: '+o['rule']; continue
    if k in ('screamoftheshalka','thefeastofthestone') and r:      # The Dude 13:18: Shalka Doctor stories
        o['status']='doctor change'; r=dict(r); r['final_d']=frozenset(['Shalka Doctor']); o['row']=r
        o['note']='Shalka Doctor variant (guide 5.2.2); The Dude 13:18'
    elif k=='theultimateadventure':                                  # The Dude 13:18: divergent timeline for the Third Doctor
        if 'Third' in m['your doctor'] and ';' not in m['your doctor']:
            o['status']='confirmed'; o['note']='Third Doctor version is a divergent-timeline branch (branch id, guide section 6); Sixth Doctor version is the main one; The Dude 13:18'
        else:
            o['status']='adaptation'; o['note']='Stage play is the source of truth; Audio is its adaptation; the Video game entry is unexplained; Third Doctor version is the divergent branch; The Dude 13:18'
    elif k=='shada' and o['status']!='confirmed':
        o['status']='confirmed'; o['note']='Same adventure twice for different Doctors (your note); both versions kept'
    elif o['status']=='media change':                                # the 46 adaptation-style swaps
        a=m['your media'].split(';')[0].strip(); b=LAB[r['final_m']]
        if (a=='Audio' and b in ('Novel','Short story','Comic','TV')) or (a=='Short story' and b=='TV'):
            o['status']='adaptation'; ADAPT+=1
            o['note']='Adaptation, not a duplicate: source of truth is the %s; my %s record is the adaptation and should link to it (guide: cross-media duplicates link to one retained story); The Dude 13:18'%(b,a)
print('adaptation rows from media changes',ADAPT)
for o in out:
    if o['row'] and 'Uncertain' in o['row']['final_d'] and o['status'] in ('doctor change','doctor and media change'): o['status']='open: you marked the Doctor as uncertain'
    m=o['m']; r=o['row']; st=o['status']
    if o['applied'] and o['note'].startswith('The Dude 13:26'):
        if st.startswith('open'): still.append((m,st))
        res.append([m['Story title'],m['mismatch type'],m['your doctor'],m['eyespider doctor'],m['your media'],m['eyespider media'],st,o['final2'],o['final_m2'],o['final_change'],m['type of multi doctor story']+'; '+o['note'],''])
        continue
    if st=='not in your file yet' or st.startswith('open'):
        still.append((m,st)); 
        if st=='not in your file yet': continue
    if st=='adaptation': change='keep, linked to the original: source of truth = %s; mine (%s) is the adaptation'%(LAB.get(r['final_m'],r['final_m']) if m['Story title'].lower()!='the ultimate adventure' else 'Live (stage play)',m['your media'])
    elif st=='confirmed': change='none: my record stands (eyespider row is a different story or agrees)'
    elif st=='media change': change='media: %s -> %s'%(m['your media'],LAB[r['final_m']])
    elif st=='doctor change': change='doctor: %s -> %s'%(m['your doctor'],fd(r))
    elif st=='doctor and media change': change='doctor and media: %s / %s -> %s / %s'%(m['your doctor'],m['your media'],fd(r),LAB[r['final_m']])
    else: change='needs your ruling'
    notes=[x for x in (r['multi'] if r else '',o.get('note','')) if x]
    extra=r['extra'] if r and r['extra'] not in ('wiki list','owner ruling 11 Dec','audit finding, not a ruling') else ''
    res.append([m['Story title'],m['mismatch type'],m['your doctor'],m['eyespider doctor'],m['your media'],m['eyespider media'],st,fd(r),LAB[r['final_m']] if r else '',change,'; '.join(notes),extra])
hdr=['Story title','original mismatch type','your doctor','eyespider doctor','your media','eyespider media','outcome','final doctor(s)','final media','proposed change to my data','your multi-doctor type / notes','your note or link']
with open(W+'/eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(hdr); w.writerows(res)
# rows you added or split (not matched to a row of mine)
added=[r for r in rows if not r['m']]
with open(W+'/eyespider_rows_you_added.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['Story title','doctor(s) you entered','media you entered','multi-doctor type or note','link'])
    for r in added: w.writerow([r['title'],fd(r),LAB.get(r['final_m'],r['final_m']),r['multi'],r['extra']])
# still open, in the original six-column format
M2={}
with open(W+'/eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow(['Story title','mismatch type','your doctor','eyespider doctor','your media','eyespider media','type of multi doctor story','type source','why still open'])
    for m,st in still: w.writerow([m['Story title'],m['mismatch type'],m['your doctor'],m['eyespider doctor'],m['your media'],m['eyespider media'],m['type of multi doctor story'],m['type source'],st])
c=collections.Counter(o['status'] for o in out); print(c); print(len(res),'resolution rows',len(added),'added',len(still),'still open/not yet')
# detail on media changes
mc=[o for o in out if o['status']=='media change']
print(collections.Counter((o['m']['your media'].split(';')[0],LAB[o['row']['final_m']]) for o in mc).most_common(12))
print('eyespider Other kept mine:',sum(1 for o in out if o['status']=='confirmed' and 'other' in (o['m']['eyespider media'].lower())))
tn=collections.Counter(o['m']['mismatch type'] for o in out if o['status']=='not in your file yet'); print('not in your file yet by type',tn)
