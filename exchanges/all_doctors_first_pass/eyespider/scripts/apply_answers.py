import csv,re,unicodedata
from collections import Counter
W='/home/claude/eyespider_work/'
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
R=list(csv.DictReader(open(W+'combined_list_v6.csv',encoding='utf-8-sig')));keys=list(R[0].keys())
A=list(csv.DictReader(open(W+'doctor_appearances_all_v3.csv',encoding='utf-8-sig')));akeys=list(A[0].keys())
removed=[];alog=[];log=Counter()
def clear(x,rule):
    x['conflicts']=re.sub(r'(DOCTOR CONFLICT|NONSTANDARD DOCTOR LABEL|NOT A STANDARD DOCTOR SECTION)[^;]*;? ?','',x['conflicts']).strip('; ')
    x['applied_ruling']=rule
def find(doc,title,media=None):
    out=[x for x in R if x['doctor']==doc and nk(x['title'])==nk(title) and (media is None or x['media']==media)]
    assert len(out)>=1,(doc,title); return out
def drop(doc,title,why,media=None):
    for x in find(doc,title,media): R.remove(x); removed.append((x,why)); log['rows removed']+=1
    for a in list(A):
        if a['Doctor']==doc and nk(a['Title'])==nk(title):
            A.remove(a); alog.append(('removed',a['Title'],doc,a['Medium'],why)); log['appearances rows removed']+=1
def keep(doc,title,rule,media=None):
    for x in find(doc,title,media): clear(x,rule); log['rows kept']+=1
D='The Dude 19:05'
# 1 A Boy's Tale -> Adric
drop('Eighth Doctor',"A Boy's Tale (Short Trips: Companions)","A Boy's Tale is an Adric story (%s)"%D)
x=find('Fourth Doctor',"A Boy's Tale")[0]; x['doctor']='Adric'; clear(x,"A Boy's Tale belongs to Adric (%s)"%D)
# 2 Alien Bodies
drop('Third Doctor','Alien Bodies','Alien Bodies is Eighth Doctor only (%s)'%D)
# 3 Unearthly Child
keep('First Doctor','An Unearthly Child','First Doctor (%s)'%D)
keep('Soul','An Unearthly Child (pilot episode, Soul variant)','pilot episode keeps Soul variant label (%s)'%D)
# 4 war doctor
keep('War Doctor','Casualties of War (Pretty Lies / The Lady of Obsidian / The Enigma Dimension)','War Doctor (%s)'%D)
for t in ('Fast Asleep','Physician, Heal Thyself'): keep('War Doctor',t,'Eleventh and War Doctors both valid, separate beats (%s)'%D)
drop('Fourth Doctor','Ghost Devices (Telos Novella #3)','Ghost Devices is a Bernice Summerfield novel, no Fourth Doctor (%s)'%D)
keep('Bernice Summerfield','Ghost Devices','Bernice Summerfield (%s)'%D)
drop('Second Doctor','Good Companions (Decalog 4)','Good Companions is Future Merlin Doctor (%s)'%D)
keep('Future Merlin Doctor','Good Companions','Future Merlin Doctor (%s)'%D)
keep('Third Doctor','Interference - Book One','Third and Eighth Doctors both valid, separate beats (%s)'%D)
keep('Torchwood','Kaleidoscope','Torchwood (%s)'%D)
keep('Alt-4th Doctor','Seven Keys to Doomsday (Divergent Alt-4th Doctor — Trevor Martin)','regeneration story: Third and Alt-4th Doctors both valid, separate beats (%s)'%D)
keep('Third Doctor','Seven Keys to Doomsday','regeneration story: Third and Alt-4th Doctors both valid, separate beats; new beat needed (%s)'%D)
# Cabinet of Light: eyespider row is the Fourth Doctor story
e=find('Dr Smith (alternative timeline)','The Cabinet of Light')[0]; m=find('Fourth Doctor','The Cabinet of Light (Telos Novella #11 — Unbound / Alt)')[0]
for k in ('eyespider_source','eyespider_publication','eyespider_seq'): m[k]=e[k]
m['status']='both'; clear(m,'Fourth Doctor (%s)'%D); R.remove(e); removed.append((e,'merged into the Fourth Doctor row (%s)'%D)); log['rows merged']+=1
drop('Eighth Doctor','The Dalek Factor (Telos Novella #15)','The Dalek Factor is War Doctor (%s)'%D)
keep('War Doctor','The Dalek Factor','War Doctor (%s)'%D)
keep('Eleventh Doctor','The End of Time (TARDIS in Earth Orbit)','Tenth and Eleventh Doctors both valid, separate beats (%s)'%D)
keep('Torchwood','The House That Jack Built','Torchwood novel; the Third Doctor short story is a separate story (%s)'%D)
drop('Eighth Doctor','The Infinity Doctors (EDA / Unbound Crossover)','The Infinity Doctors is Future Variant (%s)'%D)
x=find('Other alternative realities and divergent timelines','The Infinity Doctors')[0]; x['doctor']='Future Variant'; clear(x,'Future Variant label (%s)'%D)
R.sort(key=lambda x:(x['doctor'],x['title'].lower()))
for n,rows,ks in (('combined_list_v7.csv',R,keys),):
    with open(W+n,'w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=ks);w.writeheader();w.writerows(rows)
with open(W+'combined_removed_v2.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['reason']+keys)
    for x,r in removed: w.writerow([r]+[x.get(k,'') for k in keys])
with open(W+'doctor_appearances_all_v4.csv','w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=akeys);w.writeheader();w.writerows(A)
with open(W+'doctor_appearances_all_v4_changes.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['action','title','doctor','medium','reason']);w.writerows(alog)
left=[x for x in R if any(t in x['conflicts'] for t in ('DOCTOR CONFLICT','EXTRA MEDIA','MEDIA CONFLICT')) and not x['ruling_on_file'] and not x['applied_ruling']]
with open(W+'combined_conflicts_left_v7.csv','w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(left)
print(len(R),len(A),len(left),log)
for x in left[:10]: print(x['doctor'],x['title'],x['conflicts'][:100])
