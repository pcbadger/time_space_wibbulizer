import sys,csv,json,glob,re,collections
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from p2_pool import textfiles,nk,REPO
R=REPO
cast=[r for r in csv.DictReader(open(R+'docs/cast_list.csv',encoding='utf-8-sig')) if not r['role_or_group'].startswith('Doctor') and r['role_or_group'] not in('Recurring Time Lord',)]
FOES={'Recurring Adversary'}
EXTRA={'Brigadier Lethbridge-Stewart':['Brigadier','Lethbridge-Stewart'],'Sergeant Benton':['Benton'],'Captain Mike Yates':['Yates'],'Dr. Liz Shaw':['Liz Shaw','Liz'],'Jo Grant (Jones)':['Jo Grant','Jo'],
 'K9 Mark I':['K9','K-9'],'K9 Mark II':[],'K9 Mark III':[],'K9 Mark IV':[],'K9 Mark V':[],'Sarah Jane Smith':['Sarah Jane','Sarah'],'Romana I':['Romana'],'Romana II':[],'The Master / Missy':['Master','Missy'],
 'The Rani':['Rani'],'The Valeyard':['Valeyard'],'Davros':['Davros'],'Sil':['Sil'],'The Dalek Emperor':['Emperor Dalek','Dalek Emperor'],'The Great Intelligence':['Great Intelligence'],'The Kandyman':['Kandyman'],'The Monk':['Monk'],
 'Captain Jack Harkness':['Jack Harkness','Captain Jack'],'Kate Stewart':['Kate Stewart'],'Petronella Osgood':['Osgood'],'Madame Vastra':['Vastra'],'Strax':['Strax'],'Jenny Flint':['Jenny Flint'],'Bessie':['Bessie'],'Ashildr / Me':['Ashildr'],
 'Susan Foreman':['Susan'],'Barbara Wright':['Barbara'],'Ian Chesterton':['Ian'],'Vicki Pallister':['Vicki'],'Steven Taylor':['Steven'],'Katarina':['Katarina'],'Dodo Chaplet':['Dodo'],'Polly Wright':['Polly'],'Ben Jackson':['Ben'],
 'Jamie McCrimmon':['Jamie'],'Victoria Waterfield':['Victoria'],'Zoe Heriot':['Zoe'],'Harry Sullivan':['Harry'],'Leela':['Leela'],'Adric':['Adric'],'Nyssa':['Nyssa'],'Tegan Jovanka':['Tegan'],'Vislor Turlough':['Turlough'],'Peri Brown':['Peri'],
 'Melanie Bush':['Mel'],'Ace':['Ace'],'Grace Holloway':['Grace'],'Charley Pollard':['Charley'],'Fitz Kreiner':['Fitz'],'Anji Kapoor':['Anji'],'Rose Tyler':['Rose'],'Martha Jones':['Martha'],'Donna Noble':['Donna'],'Amy Pond':['Amy'],'Rory Williams':['Rory'],
 'Clara Oswald':['Clara'],'Bill Potts':['Bill'],'Nardole':['Nardole'],'Yasmin Khan':['Yaz','Yasmin'],'Ryan Sinclair':['Ryan'],'Graham O\'Brien':['Graham'],'Dan Lewis':['Dan'],'Ruby Sunday':['Ruby'],'Mickey Smith':['Mickey'],'Bernice Summerfield':['Bernice','Benny'],
 'Evelyn Smythe':['Evelyn'],'Lucie Miller':['Lucie'],'Izzy Sinclair':['Izzy'],'Sam Jones':['Sam'],'Kamelion':['Kamelion'],'Frobisher':['Frobisher'],'Hex':['Hex'],'Trix MacMillan':['Trix'],'Mary Shelley':['Mary'],'Thomas Brewster':['Brewster'],
 'Liv Chenka':['Liv'],'Helen Sinclair':['Helen'],'Flip Jackson':['Flip'],'Erimem':['Erimem'],'Chris Cwej':['Chris'],'Roz Forrester':['Roz'],'Bret Vyon':['Vyon'],'Sara Kingdom':['Sara'],'River Song':['River'],'Wilfred Mott':['Wilf','Wilfred'],'Harriet Jones':['Harriet Jones'],'Jackie Tyler':['Jackie'],
 'Iris Wildthyme':['Iris'],'Astrid Peth':['Astrid'],'Maria Jackson':['Maria'],'Clyde Langer':['Clyde'],'Rani Chandra':[],'Luke Smith':['Luke'],'Sky Smith':[],'Gwen Cooper':['Gwen'],'Ianto Jones':['Ianto'],'Adam Mitchell':['Adam'],'Chang Lee':['Chang Lee'],
 'Danny Pink':['Danny'],'Karvanista':['Karvanista'],'Belinda Chandra':['Belinda'],'Jess Collins':[]}
def pats(r):
    n=r['name']; ex=EXTRA.get(n)
    P=[n]+(ex if ex is not None else [])
    return list(dict.fromkeys(p for p in P if p))
CP={r['name']:pats(r) for r in cast}
side={r['name']:('foes' if r['role_or_group'] in FOES else 'friends') for r in cast}
def counts(t):
    out={}
    for n,ps in CP.items():
        c=0
        for p in ps:
            c+=len(re.findall(r'(?<![\w\'’-])'+re.escape(p)+r'(?![\w-])',t))
        if c>=8: out[n]=c
    return out
if __name__=='__main__':
    POOLSET={r['beat id'] for r in csv.DictReader(open(R+'docs/eyespider_combined_list/pass2_assignments_v1.csv'))}
    T={nk(n):(n,f) for n,f in textfiles()}
    beats=[]
    for p in sorted(glob.glob(R+'data/doctor_*.json'))+[R+'data/spinoffs.json',R+'data/variants_apocrypha.json']:
        for x in json.load(open(p,encoding='utf-8'))['beats']:
            beats.append(x)
    # prior: a character is plausible for a Doctor group only if existing beats of that group already list them (companions or friends)
    prior=collections.Counter()
    for x in beats:
        s_=' ; '.join(filter(None,[x.get('companions') or '',x.get('friends') or '']))
        if not s_: continue
        g=x.get('doctor') or x.get('series') or ''
        for n,ps in CP.items():
            if any(re.search(r'(?<![\w])'+re.escape(q)+r'(?![\w])',s_) for q in ps): prior[(g,n)]+=1
    rows=[];n=0
    cache={}
    for x in beats:
        if x.get('friends') or x.get('foes') or x['v2'].get('multiDoctorStory'): continue
        if x['id'] not in POOLSET: continue   # The Dude 09:56: only beats in the pass 2 pool, not every blank-cast beat
        med=x['v2'].get('media','')
        if med not in('Novel','Prose','Short story','Audio','Comic'): continue
        k=nk(re.sub(r'\s*\(.*$','',x['title']))
        if k not in T: continue
        f=T[k][1]
        if f not in cache: cache[f]=counts(open(f,encoding='utf-8',errors='ignore').read())
        c=cache[f]
        # the Doctor of the row is never listed; the Doctor group of the row decides nothing else
        g=x.get('doctor') or x.get('series') or ''
        fr=[n for n in c if side[n]=='friends' and prior[(g,n)]>=2]; fo=[n for n in c if side[n]=='foes']
        if not fr and not fo: continue
        fr.sort(key=lambda n:-c[n]); fo.sort(key=lambda n:-c[n])
        rows.append({'beat id':x['id'],'friends':'; '.join(fr),'foes':'; '.join(fo),'source':'story text','listing':T[k][0]+(' (medium differs: '+med+')' if med in('Audio','Comic') else ''),'level':'3','locator':'name counts (>=8): '+', '.join('%s %d'%(n,c[n]) for n in fr+fo),'note':'story-level lead from name matches in the text, not scene-checked'})
    if '--write' in sys.argv:
        w=csv.DictWriter(open(R+'docs/eyespider_combined_list/pass2_cast_v1.csv','w',encoding='utf-8',newline=''),list(rows[0]));w.writeheader();w.writerows(rows)
    print(len(rows))
    for r in rows[:25]: print(r['beat id'],'|',r['listing'][:28],'|',r['friends'][:60],'|',r['foes'])
