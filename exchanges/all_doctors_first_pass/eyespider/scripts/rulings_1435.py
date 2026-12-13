import csv,re,glob,copy,collections
W='/home/claude/eyespider_work/'; D='/home/claude/af_wt/exchanges/all_doctors_first_pass/'
NUM=re.compile(r'^(First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|War) Doctor$')
REAL=lambda d: bool(NUM.match(d)) or d in('Fugitive Doctor','The Valeyard','The Curator')
still=list(csv.DictReader(open(W+'eyespider_still_open.csv'))); res=list(csv.DictReader(open(W+'eyespider_resolutions.csv')))
hdr=list(res[0].keys()); new=[];keep=[]; DOW=[]
for r in still:
    es=[d.strip() for d in r['eyespider doctor'].split(';')]; mine=[d.strip() for d in r['your doctor'].split(';')]
    cats=[d for d in es if not REAL(d) and d!='Doctor of War']; real=[d for d in es if REAL(d)]
    t=r['Story title']; base=[t,r['mismatch type'],r['your doctor'],r['eyespider doctor'],r['your media'],r['eyespider media']]
    def add(st,fd,chg,note): new.append(dict(zip(hdr,base+[st,fd,r['your media'],chg,note,''])))
    if 'Doctor of War' in es:
        add('doctor change','Doctor of War','doctor: %s -> Doctor of War (variant Doctor, not the War Doctor)'%r['your doctor'],'The Dude 14:35: Doctor of War is a variant Doctor'); DOW.append(t)
    elif t=='The Doctor Falls':
        add('confirmed','Twelfth Doctor; First Doctor','none: Twelfth Doctor beat already in data/doctor_12.json; First Doctor cameo at the very end; Twelfth Doctor appearances list lacks it (input_data not edited)','The Dude 14:35: Twelfth Doctor story, First Doctor appears in a scene at the very end')
    elif 'Alternative third Doctor' in es:
        add('confirmed',r['your doctor'],'none: my record stands (flagged)','The Dude 14:35: use my listing for other Doctors; check whether Alternative third Doctor is a variant like Doctor of War')
    elif cats and not real:
        add('confirmed',r['your doctor'],'none: my listing stands','The Dude 14:35: eyespider lists it under %s, so use my listing'%'; '.join(cats))
    elif cats and real and set(real)<=set(mine):
        add('confirmed',r['your doctor'],'none: my listing stands','The Dude 14:35: eyespider adds %s (not a numbered Doctor); use my listing'%'; '.join(cats))
    else: keep.append(r)
res=[r for r in res if r['Story title'] not in {n['Story title'] for n in new}]+new
with open(W+'eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=hdr);w.writeheader();w.writerows(res)
with open(W+'eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(still[0].keys()));w.writeheader();w.writerows(keep)
print(len(new),collections.Counter(n['outcome'] for n in new),'resolutions',len(res),'still open',len(keep))
# apply Doctor of War to first-pass
def nk(t): return re.sub(r'[^a-z0-9]','',t.lower())
v=max(int(re.search(r'_v(\d+)',f).group(1)) for f in glob.glob(D+'doctor_WD_first_pass_v*.csv'))
rd=csv.DictReader(open(D+'doctor_WD_first_pass_v%d.csv'%v,encoding='utf-8')); fl=rd.fieldnames; rows=list(rd)
moved=[]
for r in rows[:]:
    if nk(r['title']) in {nk(t) for t in DOW} and r['medium']=='audio':
        rows.remove(r); y=dict(r); y['eyespider_change']=(r.get('eyespider_change','')+' | ' if r.get('eyespider_change') else '')+'moved to Doctor of War (variant Doctor, not the War Doctor); The Dude 14:35'; moved.append(y)
print('moved',[m['title'] for m in moved])
if moved:
    with open(D+'doctor_WD_first_pass_v%d.csv'%(v+1),'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore');w.writeheader();w.writerows(rows)
    p=D+'eyespider_new_rows_other_doctors_v1.csv'
    ex=list(csv.DictReader(open(p,encoding='utf-8'))); f2=list(ex[0].keys())
    for m in moved: m['target_doctor']='Doctor of War'; ex.append(m)
    with open(p,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=f2,extrasaction='ignore');w.writeheader();w.writerows(ex)
    print('WD v',v+1,len(rows))
