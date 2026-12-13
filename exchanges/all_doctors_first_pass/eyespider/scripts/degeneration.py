import csv,glob,re,copy,unicodedata
D='/home/claude/af_wt/exchanges/all_doctors_first_pass/'; W='/home/claude/eyespider_work/'
def nk(t):
    t=t.replace('–','-')
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t); t=re.sub(r'^(the|a|an) ','',t.strip()); return t.replace(' ','')
# title, medium, year, Doctors per the wiki multi-Doctor list (The Dude's table), group
S=[('Timeslip','Comic','1980','1, 2, 3, 4','listed by The Dude'),
('Funhouse','Comic','1985','1, 2, 3, 4, 5, 6','listed by The Dude'),
('Timewyrm: Genesys','Novel','1991','3, 7','listed by The Dude'),
('State of Change','Novel','1994','1, 2, 3, 4, 5, 6','listed by The Dude'),
('The Fountains of Forever','Comic','2015','9, 10','listed by The Dude'),
('The Then and the Now','Comic','2015','1, W, 11 (+ the Curator)','listed by The Dude'),
('Outrun','Comic','2015','W, 9, 10, 11','listed by The Dude'),
('Running to Stay Still','Comic','2016','2, 3, 5, 7, 8, 9, 10, 11, 12','listed by The Dude'),
('The Lost Magic','Audio','2017','1-8, W, 9-12','listed by The Dude'),
('Past Lives','Audio','2023','1-7','Once and Future 1'),
('The Artist at the End of Time','Audio','2023','1, 2, 3, 5, 6, 7','Once and Future 2'),
('A Genius for War','Audio','2023','1, 2, 3, 7','Once and Future 3'),
("Two's Company",'Audio','2023','3, 6','Once and Future 4'),
('The Martian Invasion of Planetoid 50','Audio','2023','1, 3, 10','Once and Future 5'),
('Time Lord Immemorial','Audio','Oct 2023','Ninth and Unbound (Big Finish, tardis.wiki)','Once and Future 6'),
('The Union','Audio','2023','1-8, W, 10, 11, 12','Once and Future 7'),
('Coda - The Final Act','Audio','22 Nov 2024','Fugitive, War (my data)','Once and Future 8')]
keys={nk(s[0]):s for s in S}
files={}
for f in glob.glob(D+'doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)\.csv',f); c,v=m.group(1),int(m.group(2))
    if c not in files or v>files[c][0]: files[c]=(v,f)
hits={s[0]:[] for s in S}; wrote=[]
for c,(v,f) in sorted(files.items()):
    if c=='FD': continue
    rd=csv.DictReader(open(f,encoding='utf-8')); fl=rd.fieldnames; rows=list(rd); n=0
    for r in rows:
        k=nk(r['title'])
        if k in keys:
            fls=[x for x in r.get('flags','').split(';') if x]
            if 'degeneration' not in fls: fls.append('degeneration')
            r['flags']=';'.join(fls); hits[keys[k][0]].append('%s %s'%(c,r['source_id'])); n+=1
            if k=='timelordimmemorial':
                r['eyespider_change']=(r.get('eyespider_change','')+' | ' if r.get('eyespider_change') else '')+'Once and Future 6 by Lisa McMullin, Oct 2023: Ninth Doctor and the Unbound Doctor (David Warner); degeneration label; placement to revisit (The Dude 17:01)'
                tmpl=dict(r)
    if n:
        if 'eyespider_change' not in fl: fl=fl+['eyespider_change']
        with open(D+'doctor_%s_first_pass_v%d.csv'%(c,v+1),'w',newline='',encoding='utf-8') as fh:
            w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore');w.writeheader();w.writerows(rows)
        wrote.append((c,v+1,n))
print(wrote)
# staged Unbound row
p=D+'eyespider_new_rows_other_doctors_v1.csv'; ex=list(csv.DictReader(open(p,encoding='utf-8'))); f2=list(ex[0].keys())
y=dict(tmpl); y['doctor']=''; y['source_id']=y['source_id']+'-ESUNB'; y['target_doctor']='Unbound Doctor'; y['eyespider_change']='Unbound Doctor (David Warner) in Time Lord Immemorial, Once and Future 6; degeneration label (The Dude 17:01)'
ex.append(y)
with open(p,'w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=f2,extrasaction='ignore');w.writeheader();w.writerows(ex)
# list file
with open(W+'degeneration_stories.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(['story','medium','year','Doctors (the wiki list as you pasted it, or my data where marked)','group','label','my first-pass rows labelled','note'])
    notes={'Timewyrm: Genesys':'my appearances list also has the Fourth Doctor','Funhouse':'my data has the Sixth Doctor only','State of Change':'my data has the Sixth Doctor only','The Fountains of Forever':'my data has the Ninth Doctor only','Running to Stay Still':'my appearances list lacks the Seventh Doctor','The Artist at the End of Time':'my appearances list also has the Curator','Time Lord Immemorial':'added: Ninth and Unbound Doctor; sixth of eight Once and Future stories (Lisa McMullin); eyespider had it under the War Doctor','Once and Future':'','Coda - The Final Act':'Once and Future 8'}
    for s in S:
        w.writerow([s[0],s[1],s[2],s[3],s[4],'degeneration','; '.join(hits[s[0]]) or 'none in first-pass (JSON or appearances list only)',notes.get(s[0],'')])
for t,v in hits.items(): print(t,v)
# resolutions
res=list(csv.DictReader(open(W+'eyespider_resolutions.csv'))); hdr=list(res[0].keys())
op=list(csv.DictReader(open(W+'eyespider_still_open.csv'))); oh=list(op[0].keys())
res.append(dict(zip(hdr,['Time Lord Immemorial','doctor','Ninth Doctor','War Doctor','Audio','Audio','confirmed','Ninth Doctor; Unbound Doctor','Audio','none: my listing stands; Unbound Doctor beat staged','The Dude 17:01: Once and Future stories are eventually all War Doctor stories, but for research we use the Doctors in my lists; labelled degeneration','https://tardis.fandom.com/wiki/Time_Lord_Immemorial_(audio_story)'])))
op=[r for r in op if r['Story title']!='Time Lord Immemorial']
with open(W+'eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=hdr);w.writeheader();w.writerows(res)
with open(W+'eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=oh);w.writeheader();w.writerows(op)
print(len(res),len(op))
