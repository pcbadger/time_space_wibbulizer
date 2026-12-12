"""v4: apply DiscContinuity Guide (disccon.zip, supplied by The Dude 12 Dec 07:19 as 'pretty reliable') "Location:" lines to v3 rows.
Run from repo root. Title match within the Doctor's folder (4-8), medium audio, disposition new_candidate. Text kept verbatim in disccon_location_text.
Location = text head (cut at Links:/Q.v/Untelevised/'['); y = keyword lead on that text else unchanged; year only when the head holds ONE plain 4-digit year with no c./?/or/range (else year_approx); confidence not raised beyond low-medium; participation not touched."""
import csv,re,glob,sys
sys.argv=['x']; exec(open('exchanges/all_doctors_first_pass/build_first_pass_v1.py').read().split("def load_existing")[0])
O='exchanges/all_doctors_first_pass/'
D=list(csv.DictReader(open(O+'sources/disccon_extract_v1.csv')))
idx={}
for d in D:
    t=d['title']
    if not t or not d['location']: continue
    for k in {norm(t),norm(t.split(':')[-1]),norm(t.split(':')[0])}:
        if len(k)>=5: idx.setdefault((d['folder'],k),d)
def head(s):
    s=re.split(r'\s(Links:|Q\.v|Untelevised)',s)[0]; return s.strip()
log=[]; tot=0
for f in sorted(glob.glob(O+'doctor_*_first_pass_v3.csv')):
    rows=list(csv.DictReader(open(f))); fn=list(rows[0].keys())+['disccon_location_text','disccon_file']
    for r in rows:
        r['disccon_location_text']='';r['disccon_file']=''
        if r['medium']!='audio' or r['disposition']!='new_candidate': continue
        d=idx.get((r['doctor'].lstrip('0'),norm(r['title'])))
        if not d: continue
        h=head(d['location']); core=re.sub(r'\[.*?\]','',h).strip()
        r['disccon_location_text']=d['location'][:400]; r['disccon_file']='disccon/'+d['file']
        r['location']=core[:140]+' (DiscCon)'
        k=kw(core)
        if k: r['y']=k[1]
        fl=[x for x in r['flags'].split(';') if x not in('placeholder-location','keyword-lead','location-unknown')]+['disccon-location']
        r['location_basis']='DiscContinuity Guide "Location:" line (supplied by The Dude as reliable); y by keyword lead on that text'
        yrs=set(re.findall(r'\b(1[0-9]{3}|2[0-9]{3})\b',core))
        plain=len(yrs)==1 and not re.search(r'\b(c\.?|circa|or|around|early|late|mid|between)\b|\?|-|–|\bBC\b|\bBCE\b',core,re.I)
        if len(yrs)==1:
            y=float(next(iter(yrs)))
            if plain: r['year']=y; r['yearLabel']='%d (DiscCon location line)'%int(y); r['date_basis']='DiscCon location line gives a single year; not checked against the story'; fl=[x for x in fl if x not in('year-placeholder','timeline-date','timeline-date-approx')]+['disccon-date']
            else: r['year_approx']=y; r['date_basis']='DiscCon location line gives an approximate or qualified year ("%s")'%core[:80]; fl.append('disccon-date-approx')
        r['flags']=';'.join(dict.fromkeys(fl)); log.append((r['doctor'],r['source_id'],r['title'],core[:100],r['year'] if 'disccon-date' in fl else ''))
    with open(f.replace('_v3','_v4'),'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=fn);w.writeheader();w.writerows(rows)
w=csv.writer(open(O+'disccon_applied_v4.csv','w',newline=''));w.writerow(['doctor','source_id','title','location','year_if_set']);w.writerows(log)
print(len(log),sum(1 for l in log if l[4]!=''))
