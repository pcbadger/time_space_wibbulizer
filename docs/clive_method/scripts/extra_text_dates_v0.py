"""Scan new text zips (Doctor Who Magazine, comics, audio; private, not committed) for 'set in YEAR' statements near a TV story title.
Output facts only: story, year, number of files, file names."""
import csv,glob,re,collections,os
T={r['story_id']:r['title'] for r in csv.DictReader(open('story_tiers_v2.csv',encoding='utf-8')) if r['media']=='TV'}
def nk(s): return re.sub(r'[^a-z0-9]','',s.lower())
GENERIC={'doctor who','the daleks','radio times','the invasion','season 17','prologue','untitled'}
titles={sid:t for sid,t in T.items() if len(nk(t))>=9 and '/' not in t and t.lower() not in GENERIC}
D='/home/claude/private_text_sources/text_out_2/text_out/text/'
phr=re.compile(r"(?:set|takes? place|taking place|occurs?|unfolds?|dated|placed)\s+(?:in|around|about|circa|c\.?|during|at)\s+(?:the year\s+)?(?:c\.?\s*|around\s+|about\s+)?(\d{3,4})\b",re.I)
found=collections.defaultdict(lambda: collections.defaultdict(set))
files=glob.glob(D+'*')+glob.glob('/home/claude/private_text_sources/audio_sample/*.txt')
for f in files:
    nm=os.path.basename(f)[:40]; t=re.sub(r'\s+',' ',open(f,errors='replace').read()); low=t.lower()
    sents=re.split(r'(?<=[.!?])\s+',t)
    for sent in sents:
        m=phr.search(sent)
        if not m: continue
        y=int(m.group(1)); sl=sent.lower()
        if not 100<=y<=9999: continue
        for sid,title in titles.items():
            if title.lower() in sl and sl.find(title.lower())<m.start()+60: found[sid][y].add(nm)
rows=[]
for sid,d in found.items():
    for y,fs in sorted(d.items()): rows.append([sid,T[sid],y,len(fs),';'.join(sorted(fs)[:4])])
csv.writer(open('extra_text_set_in_years_v0.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows([['story_id','title','year stated','files','file names']]+rows)
print(len(rows),'statements across',len(found),'stories')
