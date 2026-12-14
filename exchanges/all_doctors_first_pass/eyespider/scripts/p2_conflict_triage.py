# Triage of existing-date conflicts with the wiki (docs/eyespider_combined_list/wiki_date_conflicts_v1.csv, from p2_wiki_conflicts.py).
# Decision tree in docs/wiki_conflict_guide.md. Usage (repo root): python3 -I p2_conflict_triage.py [--apply]
# Writes wiki_conflict_triage_v1.csv (action and reason for every conflict); --apply appends the APPLY rows to beat_corrections_v1.csv.
import sys,os,csv,json,glob,re,collections
os.environ.setdefault('GL_REPO',os.getcwd()); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2_pool
from p2_pool import nk
R=os.environ['GL_REPO']+'/';D=R+'docs/eyespider_combined_list/'
C=list(csv.DictReader(open(D+'wiki_date_conflicts_v1.csv',encoding='utf-8')))
CHK={r['beat id']:r for r in csv.DictReader(open(D+'wiki_conflict_story_check_v1.csv',encoding='utf-8'))} if os.path.exists(D+'wiki_conflict_story_check_v1.csv') else {}
done={r['beat id'] for r in csv.DictReader(open(D+'beat_corrections_v1.csv',encoding='utf-8-sig')) if r['field']=='year'}
B={};F={}
for f in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
    for b in json.load(open(f,encoding='utf-8'))['beats']: B[b['id']]=b;F[b['id']]=f
cnt=collections.Counter((F[i],nk(b['title'])) for i,b in B.items())
TEXT={nk(n) for n,f in p2_pool.textfiles()}
KEEP_OK=('KEEP: scene beat','KEEP: compatible','KEEP: adaptation page','KEEP: different story','KEEP: ruled','HOLD: unsure same story','CHECK TEXT','APPLY','ALREADY')
DEC={r['beat id']:r for r in csv.DictReader(open(D+'wiki_conflict_decisions_v1.csv',encoding='utf-8'))} if os.path.exists(D+'wiki_conflict_decisions_v1.csv') else {}
RULED_KEEP_OLD={'316':'The Story & the Engine: wiki has only a year tag (2019) and no setting, the episode is set in Lagos 2025; held until the episode is checked','BF-MR050':'Zagreus is multi-Doctor (the wiki date is not one Doctor\'s part)','BF-OAF-WD':'Once and Future is multi-Doctor; the beat is the War Doctor part','row643':'The Dude 13:21: Fires of Vulcan stays 79 CE (Vesuvius; wiki setting has a 1980 frame)','row829':'wiki year tag 1987 agrees with the existing date; the 2020s tag conflicts','row754':'wiki also tags 500002 next to the 2008 setting'}
def decide(r):
    i=r['beat id'];b=B[i];ey=b['year'];kind=r['wiki gives'];lo,hi=float(r['wiki from']),float(r['wiki to']);lab=b['yearLabel']
    if i in done: return 'ALREADY','already corrected through beat_corrections_v1.csv'
    if i in DEC and DEC[i]['decision'] in('KEEP','HOLD'): return ('KEEP: ruled' if DEC[i]['decision']=='KEEP' else 'HOLD: unsure same story'),DEC[i]['reason']
    if i in DEC and DEC[i]['decision']=='APPLY': pass
    elif r['match tier']!='doctor+title+media':
        v=CHK.get(i)
        if not v:
            if cnt[(F[i],nk(b['title']))]>1 or re.search(r'\(\d\.\s',b['title']): return 'KEEP: scene beat','one scene of a multi-beat story: the wiki date is the story\'s'
            return 'HOLD: unsure same story','not story-checked yet (compare the wiki page\'s Doctor, medium, author and series with the beat)'
        s=v['same story?']
        if s=='SAME, adaptation': return 'KEEP: adaptation page','wiki page is the novelisation or adaptation; the original\'s own page governs'
        if s=='DIFFERENT': return 'KEEP: different story','different story with the same title: '+v['reason']
        if s=='UNSURE': return 'HOLD: unsure same story',v['reason']
        if s=='SAME, scene beat' or s=='SAME, footnote row': return 'KEEP: scene beat',v['reason']
    if i in DEC and DEC[i]['decision']=='APPLY': return 'APPLY',DEC[i]['reason']
    if cnt[(F[i],nk(b['title']))]>1 or re.search(r'\(\d\.\s',b['title']): return 'KEEP: scene beat','one scene of a multi-beat story: the wiki date is the story\'s'
    if kind.startswith('period'):
        if lo-0.5<=ey<=hi+0.5: return 'KEEP: compatible','existing date inside the wiki period'
    elif abs(ey-lo)<=3: return 'KEEP: compatible','existing date within 3 years of the wiki year'
    if nk(b['title']) in TEXT: return 'CHECK TEXT','story text is held: read it before replacing'
    return 'APPLY','wiki beats a non-text existing date (The Dude 12:31 / 13:21)'
out=[];rows=[];c=collections.Counter()
for r in C:
    a,why=decide(r);c[a]+=1;b=B[r['beat id']];out.append([r['beat id'],r['beat title'],b['year'],b['yearLabel'][:60],r['wiki page'],r['wiki gives'],r['wiki from'],r['wiki to'],r['match tier'],a,why])
    if a=='APPLY':
        lab=b['yearLabel'];kind=r['wiki gives'];lo,hi=float(r['wiki from']),float(r['wiki to'])
        if kind.startswith('period'): new=round((lo+hi)/2*2)/2; what=kind.replace('period ','')+' (midpoint %.1f, plotting proxy)'%new
        else: new=round(lo,2); what='%d CE (%s)'%(int(new),'Tardis Wiki category "Stories set in %d"'%int(new) if kind=='year tag' else 'Tardis Wiki infobox setting')
        newlab='%s; Tardis Wiki, story-level, scene not checked; replaces %s'%(what,lab[:60])
        reason="Wiki beats a non-text existing date (The Dude 14 Dec 2026, conflict triage). Old value year %s, label \"%s\"; wiki page \"%s\" (%s), match %s. Old value kept here for audit; Chas to double-check."%(b['year'],lab,r['wiki page'],r['dump and revision'],r['match tier'])
        rows+=[[r['beat id'],'year',json.dumps(new),reason],[r['beat id'],'yearLabel',json.dumps(newlab),reason]]
out.sort(key=lambda x:(x[9],x[0]))
with open(D+'wiki_conflict_triage_v1.csv','w',newline='',encoding='utf-8') as o:
    w=csv.writer(o,lineterminator='\r\n');w.writerow(['beat id','beat title','existing year','existing label','wiki page','wiki gives','wiki from','wiki to','match tier','action','reason']);w.writerows(out)
print(dict(c))
if '--apply' in sys.argv:
    with open(D+'beat_corrections_v1.csv','a',newline='',encoding='utf-8') as o: csv.writer(o,lineterminator='\r\n').writerows(rows)
    print('applied',len(rows)//2)
