"""Scan new text zips (magazine, comics, audio) (private) for 'Title ... set in YEAR' statements. Output facts only: story, year, issue count."""
import csv,glob,re,collections,os
T={r['story_id']:r['title'] for r in csv.DictReader(open('story_tiers_v2.csv',encoding='utf-8')) if r['media']=='TV'}
def nk(s): return re.sub(r'[^a-z0-9]','',s.lower())
titles={sid:t for sid,t in T.items() if len(nk(t))>=9 and '/' not in t}
D='/home/claude/private_text_sources/text_out_2/text_out/text/'
pat=r"(?:is |was |were )?(?:set|takes place|taking place|occurs|dated|unfolds)\s+(?:in|around|about|circa|c\.?)\s+(?:the year\s+)?(?:c\.?\s*)?(\d{3,4})\b"
found=collections.defaultdict(lambda: collections.defaultdict(set))
for f in glob.glob(D+'*')+glob.glob('/home/claude/private_text_sources/audio_sample/*.txt'):
    iss=os.path.basename(f)[:40]; t=re.sub(r'\s+',' ',open(f,errors='replace').read())
    for sid,title in titles.items():
        for m in re.finditer(re.escape(title)+r"[^.]{0,90}?"+pat,t,re.I):
            y=int(m.group(1))
            if 100<=y<=9999 and not (1963<=y<=2026 and False): found[sid][y].add(iss)
rows=[]
for sid,d in found.items():
    for y,isss in sorted(d.items()): rows.append([sid,T[sid],y,len(isss),';'.join(sorted(isss)[:4])])
csv.writer(open('extra_text_set_in_years_v0.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows([['story_id','title','year stated','files','file names']]+rows)
print(len(rows),'statements across',len(found),'stories')
