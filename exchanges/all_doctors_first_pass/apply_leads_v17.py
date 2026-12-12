"""Apply light-touch wiki leads (findings_v17.csv) to the latest first-pass CSV per Doctor.
Only placeholders are overwritten. Idempotent: rows already flagged lead-v17 are skipped."""
import csv,glob,re,sys
def latest(d):
    fs=glob.glob(f'doctor_{d}_first_pass_v*.csv');return max(fs,key=lambda f:int(re.search(r'_v(\d+)\.csv',f).group(1)))
F=list(csv.DictReader(open('findings_v17.csv')))
by={}
for f in F:by.setdefault(f['doctor'],[]).append(f)
log=[]
for d,fs in by.items():
    src=latest(d);v=int(re.search(r'_v(\d+)\.csv',src).group(1))
    R=list(csv.DictReader(open(src)));cols=list(R[0].keys())
    idx={r['source_id']:r for r in R}
    n=0
    for f in fs:
        r=idx.get(f['source_id'])
        if not r or 'lead-v17' in r['flags']:continue
        ch=[]
        if f['location'] and r['location'].startswith('Unnamed location'):
            r['location']=f['location'];r['location_basis']='Tardis wiki lead: '+f['note'];
            if f['y']:r['y']=f['y']
            ch.append('location')
        yph=('year-placeholder' in r['flags'] or 'placeholder' in r['yearLabel'].lower())
        if f['year'] and yph:
            r['year']=f['year'];r['yearLabel']=f['yearLabel'];r['year_approx']=f.get('approx','');r['date_basis']='Tardis wiki lead: '+f['note']
            r['flags']=';'.join(x for x in r['flags'].split(';') if x!='year-placeholder')
            ch.append('year')
        if ch:
            r['flags']=(r['flags']+';lead-v17').strip(';');n+=1
            log.append((d,f['source_id'],r['title'],'+'.join(ch),f['location'],f['year'],f['note']))
    if n:
        out=f'doctor_{d}_first_pass_v{v+1}.csv'
        w=csv.DictWriter(open(out,'w',newline=''),cols);w.writeheader();w.writerows(R);print(out,n)
if log:
    new=not glob.glob('leads_applied_v17.csv')
    w=csv.writer(open('leads_applied_v17.csv','a',newline=''))
    if new:w.writerow(['doctor','source_id','title','changed','location','year','note'])
    w.writerows(log)
