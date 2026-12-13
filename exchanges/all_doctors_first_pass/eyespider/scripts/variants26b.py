import csv,re
exec(open('/home/claude/eyespider_scripts/variants26.py').read().split("R=[x for x in")[0])
R=[x for x in csv.DictReader(open(W+'appearances_list_only_rows.csv',encoding='utf-8-sig')) if x['where the record lives']=='not found in my lists']
E=list(csv.DictReader(open(W+'eyespider_complete_adventures_with_story_title_v3.csv',encoding='utf-8')))
byk=defaultdict(list)
for d,ts in mine.items():
    for t,o in ts.items(): byk[nk(t)].append((d,t,o))
es=defaultdict(list)
for x in E:
    t=x['story_title'] or x['title']
    for p in {t}|set(t.split(' / ')): es[nk(p)].append((x['doctor'],x['source'],x['Publication']))
rows=[]
for r in R:
    t=r['story'];d=r['Doctor']
    other=[(dd,tt,o) for dd,tt,o in byk.get(nk(t),[]) if dd!=d]
    eso=[e for e in es.get(nk(t),[]) if e[0]!=d]
    print(t,'|',d,'| mine, other Doctors:',[(a,c) for a,b,c in other],'| eyespider other:',[(a,b) for a,b,c in eso][:5])
    rows.append([t,d,'; '.join('%s (%s)'%(a,c) for a,b,c in other),'; '.join('%s (%s)'%(a,b) for a,b,c in eso)])
with open(W+'title_variants_26_other_doctors.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['eyespider_title','eyespider_doctor','same_title_in_my_data_for_other_doctors','same_title_in_eyespider_for_other_doctors']);w.writerows(rows)
print()
for k in ('companion','prologuetothecentenarian','prologuetheeighthdoctor','aprologue','fugitive','fugitives'):
    print(k,[ (d,t,o) for d,t,o in byk.get(k,[])],[e for e in es.get(k,[])][:5])
for d in ('Eighth Doctor','Seventh Doctor'):
    for t,o in mine[d].items():
        if 'rologue' in t or t.startswith('Companion'): print(d,t,o)
