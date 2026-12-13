import csv,re,glob,copy,collections,unicodedata
W='/home/claude/eyespider_work/'; D='/home/claude/af_wt/exchanges/all_doctors_first_pass/'
def nk(t):
    t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower().replace('&','and')
    t=re.sub(r'[^a-z0-9 ]','',t); t=re.sub(r'^(the|a|an) ','',t.strip()); return t.replace(' ','')
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth','Sixteenth']
def parse(s):
    out=[]
    for t in re.split(r'[;,]',s):
        t=t.strip()
        if not t: continue
        if t.isdigit(): t=ORD[int(t)-1]+' Doctor'
        elif t.lower()=='fugitive': t='Fugitive Doctor'
        elif t.lower()=='brigadier': t='Brigadier (not a Doctor)'
        out.append(t)
    return out
KEY=lambda d: next((i for i,o in enumerate(ORD) if d.startswith(o)),50)
def srt(l): return sorted(set(l),key=lambda d:(KEY(d),d))
his=[r+['']*(9-len(r)) for r in csv.reader(open('/mnt/user-data/uploads/86a5a3a1-eyespider_still_open.csv',encoding='utf-8-sig')) if r and r[0] and r[0]!='Story title']
mine=list(csv.DictReader(open(W+'eyespider_still_open.csv')))
res=list(csv.DictReader(open(W+'eyespider_resolutions.csv'))); hdr=list(res[0].keys())
def G(s): return {x.strip().lower() for x in s.split(';') if x.strip()}
def media(a,b):
    A=[x.strip() for x in a.split(';') if x.strip()]; B=b.strip()
    if not A: return B or '', 'x'
    if not B or B.lower()=='other': return A[0],'x'
    if B in A or (B=='TV' and 'Novel' in A): return B,'x'
    return B,'media change'
decisions=[]; open_rows=[]; ff=[]
for r in his:
    t,typ,m,e,mm,em,mt,ms,why=r[:9]
    if t.startswith('Faithful Friends part'): ff.append(r); continue
    if t=='Untitled': open_rows.append((r,'Untitled: no ruling yet')); continue
    A=parse(m);B=parse(e)
    orig=[x for x in mine if x['Story title']==t]
    if t=='Time of the Daleks': orig=[x for x in orig]
    M=parse(orig[0]['your doctor']) if orig and t!='Time of the Daleks' else A
    if t=='Time of the Daleks':
        decisions.append(dict(t=t+(' (audio)' if 'Eighth' in e and ';' not in e else ' (video game)'),F=srt(B),M=srt(B),mt=mt,fm=em or 'Audio',st='confirmed',note='Two different stories sharing a title: the Eighth Doctor audio and the video game; both stand',orig=None,r=r)); continue
    if A and B and len(A)==len(B) and set(A)!=set(B): open_rows.append((r,'tie: both columns have %d Doctor(s) and differ, no rule applies'%len(A))); continue
    F=srt(A) if (A and (not B or len(A)<=len(B))) else srt(B)
    fm,ms2=media(mm,em)
    decisions.append(dict(t=t,F=F,M=srt(M),mt=mt,fm=fm,ms=ms2,orig=orig[0] if orig else None,r=r))
# status
for d in decisions:
    if 'st' in d: continue
    F,M=set(d['F']),set(d['M'])
    ds='confirmed' if F==M else 'split' if (F>M and re.search('Separate narratives|Close proximity',d['mt'])) else 'doctor change'
    d['st']=ds if d['ms']!='media change' else (ds+' and media change' if ds!='confirmed' else 'media change')
    d['note']=''
# summary
c=collections.Counter(d['st'] for d in decisions); print(c, 'open',len(open_rows),'ff',len(ff))
import pickle; pickle.dump((decisions,open_rows,ff),open('/tmp/d1541.pkl','wb'))
for r,why in open_rows: print('OPEN',r[0],'|',r[2][:40],'|',r[3][:40],'|',why)
