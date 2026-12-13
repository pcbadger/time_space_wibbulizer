import csv,re,unicodedata
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t).strip(); t=re.sub(r'^(the|a|an) ','',t); return t.replace(' ','')
NOMEET='Multi-Doctor, the Doctors do not meet'
RUL={ # key -> (label, source, media_must_contain or None)
 'eightdoctors':('Allowed meeting exception: the Eighth Doctor meets the First','owner ruling 11 Dec',None),
 'echoesoffuturepast':('Allowed meeting exception: the First and Seventh Doctors meet','owner ruling 11 Dec',None),
 'allconsumingfire':('Framing device only: the First Doctor appears at the start and end and does not meet the Seventh','owner ruling 11 Dec',None),
 'thejurorsstory':(NOMEET+'; one beat per Doctor at the same place and time','owner ruling 11 Dec',None),
 'jurorsstory':(NOMEET+'; one beat per Doctor at the same place and time','owner ruling 11 Dec',None),
 'categoricalimperative':(NOMEET+'; one beat per Doctor','owner ruling 11 Dec',None),
 'seventoone':(NOMEET,'owner ruling 11 Dec',None),
 'thelightattheend':('Doctors meet; the First Doctor appears through the Gallifrey flashback','owner ruling 11 Dec',None),
 'lightattheend':('Doctors meet; the First Doctor appears through the Gallifrey flashback','owner ruling 11 Dec',None),
 'theglassprincess':('Multi-Doctor, the Doctors never meet; each visits Clio separately','owner ruling 11 Dec',None),
 'doctorsassemble':('Doctors never meet; the Fourth Doctor calls the others up, one beat each','owner ruling 11 Dec',None),
 'deathworld':('Shared UNIT-era encounter, dated 1973 (First, Second and Third Doctors)','owner ruling 11 Dec',None),
 'legacy':('Doctors meet in 2024; the First Doctor also goes to Snowcap Base','owner ruling 11 Dec',('game',)),
 'thegoldendoor':('Imposters only: shape-shifters pose as the First Doctor, so no First Doctor appearance','owner ruling 11 Dec',None),
 'fivecarddraw':('Doctors physically meet at one castle (12th century); one beat each','audit finding, not a ruling',None),
 'lifefromlifelessness':('First Doctor in the embedded tale; Fourth Doctor only in the frame story','audit finding, not a ruling',None),
}
RUL[nk('That Time I Nearly Destroyed the World Whilst Looking for a Dress')]=(NOMEET,'owner ruling 11 Dec',None)
RUL[nk("Where's the Doctor?")]=('Anthology of separate stories, one Doctor each; not multi-Doctor','audit finding, not a ruling',None)
R=list(csv.DictReader(open('/home/claude/eyespider_work/eyespider_mismatches_with_multi_doctor_type.csv',encoding='utf-8')))
n=0
for r in R:
    r['type source']='wiki list' if r['type of multi doctor story'] else ''
    hit=RUL.get(nk(r['Story title']))
    if hit:
        lab,src,need=hit
        if need and not any(x in (r['your media']+r['eyespider media']).lower() for x in need): continue
        r['type of multi doctor story']=lab; r['type source']=src; n+=1; print(r['Story title'],'->',lab[:60])
print(n,'rows relabelled')
cols=['Story title','mismatch type','your doctor','eyespider doctor','your media','eyespider media','type of multi doctor story','type source']
with open('/home/claude/eyespider_work/eyespider_mismatches_with_multi_doctor_type.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=cols); w.writeheader(); w.writerows(R)
