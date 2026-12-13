import csv,re,glob,unicodedata,collections
W='/home/claude/eyespider_work/'; D='/home/claude/af_wt/exchanges/all_doctors_first_pass/'
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t); t=re.sub(r'^(the|a|an) ','',t.strip()); return t.replace(' ','')
CODE={'Fourth':'04','Fifth':'05','Sixth':'06','Seventh':'07','Eighth':'08','Ninth':'09','Tenth':'10','Eleventh':'11','Twelfth':'12','Thirteenth':'13','Fourteenth':'14','Fifteenth':'15','War':'WD'}
def code(d):
    for k,v in CODE.items():
        if d.startswith(k): return v
REM={ # title -> (reason)
 'Castrovalva':'post-regeneration story; the Fourth Doctor does not appear, even in the pre-credits scene some sources include (The Dude 14:47)',
 'Earthshock':'the Fourth Doctor appears only as a flashback to Revenge of the Cybermen (The Dude 14:47)',
 'The Power of the Daleks':'the novelisation opens with a re-enactment of the First Doctor\'s final moments (flashback/regeneration lead-in); the story is the Second Doctor\'s (tardis.wiki; Doctor Who Ratings Guide)',
 'Rose':'the Target novelisation only shows other Doctors in a photo/vision and flashes back to The End of Time; the Doctor is the Ninth (tardis.wiki Rose novelisation page; Gizmodo/Radio Times)',
 'The Ancestor Cell':'the Third Doctor is only a ghost-like manifestation (tardis.wiki; Wikipedia); manifestations do not count (The Dude 13:26)',
 'Goth Opera':'no Fourth Doctor appearance found; the story was first planned as a Fourth Doctor comic and rewritten for the Fifth (Wikipedia, TV Tropes)',
 'Whispers of Terror':'tardis.wiki lists only the Sixth Doctor and Peri; no Fifth Doctor appearance found',
}
DUP={'Empire of Death','Shark Bait','The Traitor','Pyramids of Mars','Untitled','Wish You Were Here','Christmas Special','Ghosts'}
still=list(csv.DictReader(open(W+'eyespider_still_open.csv'))); res=list(csv.DictReader(open(W+'eyespider_resolutions.csv')))
hdr=list(res[0].keys()); new=[]; keep=[]; rem_jobs=[]
for r in still:
    t=r['Story title']; base=[t,r['mismatch type'],r['your doctor'],r['eyespider doctor'],r['your media'],r['eyespider media']]
    mine=[x.strip() for x in r['your doctor'].split(';')]; es=[x.strip() for x in r['eyespider doctor'].split(';')]
    if t in REM and set(es)<set(mine) and not r['type of multi doctor story'].strip():
        ex=[d for d in mine if d not in es]
        new.append(dict(zip(hdr,base+['doctor change',r['eyespider doctor'],r['eyespider media'],'doctor: %s -> %s (remove %s)'%(r['your doctor'],r['eyespider doctor'],'; '.join(ex)),'The Dude 14:44 regeneration/flashback check: '+REM[t],'']))); rem_jobs.append((t,ex))
    elif t in DUP and set(es)<set(mine) and not r['type of multi doctor story'].strip():
        new.append(dict(zip(hdr,base+['confirmed',r['your doctor'],r['your media'],'none: duplicate title, both entries stand','The Dude 14:44 duplicate-title rule: the extra Doctor\'s record is a different publication (author/year differ) in my appearances list','']))); 
    else: keep.append(r)
names={n['Story title'] for n in new}
res=[x for x in res if x['Story title'] not in names]+new
with open(W+'eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=hdr);w.writeheader();w.writerows(res)
with open(W+'eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(still[0].keys()));w.writeheader();w.writerows(keep)
print(len(new),'settled;',len(keep),'still open')
# first-pass removals
files={}
for f in glob.glob(D+'doctor_*_first_pass_v*.csv'):
    m=re.search(r'doctor_(\w+)_first_pass_v(\d+)\.csv',f); c,v=m.group(1),int(m.group(2))
    if c not in files or v>files[c][0]: files[c]=(v,f)
chg=collections.defaultdict(list); removed=[]
rows={c:list(csv.DictReader(open(f,encoding='utf-8'))) for c,(v,f) in files.items() if c!='FD'}
fields={c:list(csv.DictReader(open(f,encoding='utf-8')).fieldnames) for c,(v,f) in files.items() if c!='FD'}
for t,ex in rem_jobs:
    for d in ex:
        c=code(d)
        if c not in rows: print('no file for',t,d); continue
        h=[x for x in rows[c] if nk(x['title'])==nk(t)]
        for x in h:
            rows[c].remove(x); z=dict(x); z['was_doctor']=d; z['eyespider_change']='removed 13 Dec 14:47: '+REM[t]; removed.append(z); chg[c].append(t)
print({c:len(v) for c,v in chg.items()},len(removed))
for c in chg:
    v,f=files[c]; fl=fields[c]+(['eyespider_change'] if 'eyespider_change' not in fields[c] else [])
    with open(D+'doctor_%s_first_pass_v%d.csv'%(c,v+1),'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore');w.writeheader();w.writerows(rows[c])
if removed:
    p=D+'eyespider_removed_rows_v1.csv'; ex=list(csv.DictReader(open(p,encoding='utf-8'))); f2=list(ex[0].keys())
    for z in removed: ex.append(z)
    with open(p,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=f2,extrasaction='ignore');w.writeheader();w.writerows(ex)
