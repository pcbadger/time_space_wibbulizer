# Planet clues from the wiki planet-page dumps: human/alien, visiting Doctors, era mentions. Output docs/eyespider_combined_list/planet_clues_v1.csv
import sys,re,csv,glob,collections,os
sys.path.insert(0,'/home/claude/eyespider_scripts')
import wiki_parse as w
D=os.environ.get('GL_DUMPS','/home/claude/private_text_sources/wiki_dumps/')
LIST='exchanges/all_doctors_first_pass/planets_visited_high_confidence_v5.csv'
OUT='docs/eyespider_combined_list/planet_clues_v1.csv'
lst=collections.defaultdict(set)
for r in csv.DictReader(open(LIST,encoding='utf-8-sig')):
    if r['Planet'].strip(): lst[r['Planet'].strip().lower()].add(r['Type'].strip().lower())
PLANETCATS=('Planets',)
RULED={'Metebelis III':'ruled by The Dude 14 Dec 2026: stays alien','Alfava Metraxis':'ruled by The Dude 14 Dec 2026: unchanged (alien)','Olleril':'ruled by The Dude 14 Dec 2026: unchanged'}
rows={}
for f in sorted(glob.glob(D+'*.xml')):
    for t,ns,tx in w.pages(f):
        cats=w.cats(tx) if hasattr(w,'cats') else re.findall(r'\[\[Category:([^\]|]+)',tx)
        cats=[c.strip() for c in cats]
        if 'Planets' not in cats and not any(c.startswith('Planets visited by') for c in cats) and 'Human colonies' not in cats: continue
        if '(' in t and re.search(r'\((TV|audio|comic|novel|short|video|game)',t): continue
        ib=w.infobox(tx) if tx.lstrip().startswith('{{Infobox') or '{{Infobox' in tx[:40] else {}
        body=re.sub(r'\{\{Infobox.*?\n\}\}','',tx,count=1,flags=re.S)
        intro=w.clean(re.split(r'\n==',body)[0])[:1500]
        nat=w.clean(ib.get('natives','')) if ib else ''
        hum_cat=any(c in('Human colonies',) for c in cats)
        hum_txt=bool(re.search(r'colonised by (?:the )?humans|human (?:colony|colonies|settlement|world|planet|homeworld)|colony of (?:the )?humans|settled by humans|colonised planet|human-colonised',intro,re.I))
        hum_nat=bool(re.search(r'\bhumans?\b',nat,re.I))
        alien_nat=bool(nat) and not hum_nat
        docs=sorted({re.sub(r'Planets visited by (the )?','',c) for c in cats if re.match(r'Planets visited by (the )?\w+ Doctor$',c)})
        yrs=re.findall(r'\[\[(\d{3,4})s?\]\]|\[\[(\d{1,2}(?:st|nd|rd|th) century)\]\]',tx[:3000])
        era=[a or b for a,b in yrs][:3]
        stories=w.clean(' '.join(ib.get(k,'') for k in('first','only','appearances'))) if ib else ''
        stories=re.sub(r'\s+',' ',stories)[:160]
        alien_txt=bool(re.search(r"(?:home ?world|native planet|planet|world|home) (?:of|to) the (?!humans?\b)[A-Z]|inhabited by the (?!humans?\b)[A-Z]|native to",intro)) or 'Uninhabited planets' in cats
        wl='human' if (hum_cat or hum_nat) else ('human (text only)' if hum_txt else ('alien' if alien_nat else ('alien (text only)' if alien_txt and 'Uninhabited planets' not in cats else ('uninhabited' if alien_txt else ''))))
        if 'E-Space planets' in cats: wl='alien (pocket universe)'; hum_cat=hum_nat=False
        lt=lst.get(t.lower(),set())
        lts='/'.join(sorted(lt)) if lt else ''
        base=wl.split(' ')[0]
        if not lts: cmp_='not in planets list'
        elif lts=='unknown': cmp_='list unknown; wiki clue' if wl else 'list unknown; no wiki clue'
        elif not wl: cmp_='list has type; no wiki clue'
        elif lts==base: cmp_='agree'
        elif 'text' in wl or wl=='uninhabited': cmp_='weak wiki clue differs (list %s, wiki %s)'%(lts,wl)
        else: cmp_='CONFLICT (list %s, wiki %s)'%(lts,wl)
        if t in RULED and cmp_.startswith('CONFLICT ('): cmp_=cmp_.replace('CONFLICT','CONFLICT, '+RULED[t],1)
        pu='E-Space' if 'E-Space planets' in cats else ''
        rows[t]=[pu,t,lts,wl,'natives: '+nat[:60] if nat else ('category E-Space planets (pocket universe, build guide 3.2.2)' if wl=='alien (pocket universe)' else ('category' if hum_cat else ('text' if (hum_txt or alien_txt) else ''))),cmp_,'; '.join(docs),'; '.join(era),stories,os.path.basename(f)+' rev '+str(w.LAST_REV.get(t,'?'))]
w_=csv.writer(open(OUT,'w',newline='',encoding='utf-8'));w_.writerow(['pocket universe','planet','planets list type','wiki clue','wiki clue basis','comparison','Doctors who visited (wiki categories)','era mentioned on page (not necessarily the visit)','stories (infobox)','source'])
for t in sorted(rows): w_.writerow(rows[t])
c=collections.Counter(r[5].split(' (')[0] for r in rows.values());print(len(rows),c)
print(collections.Counter(r[3] for r in rows.values()))
for r in rows.values():
    if r[5].startswith('CONFLICT ('): print(r[1],r[5],r[4])
