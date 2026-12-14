# Gazetteer for pass 2 location placement (build guide 3.2 / 3.2.1). Real places get band + fraction by rule; fictional planets come from the planets list.
import math,re,csv,hashlib,os
LON=(51.526,-0.078)   # Shoreditch
CAIRO=(30.04,31.24)
def km(a,b):
    la1,lo1,la2,lo2=map(math.radians,(a[0],a[1],b[0],b[1]))
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 12742*math.asin(math.sqrt(h))
# name: (lat, lon, region)  region: london | home | england | uk | europe | world
E_=[
('Chiswick',51.49,-0.26,'london'),('Wimbledon',51.42,-0.21,'london'),('Westminster',51.50,-0.13,'london'),('Ealing',51.51,-0.30,'london'),('Greenwich',51.48,0.0,'london'),('Hampstead',51.56,-0.18,'london'),('Croydon',51.37,-0.10,'london'),('Erith',51.48,0.18,'london'),('Southwark',51.50,-0.09,'london'),('Camden',51.54,-0.14,'london'),('Islington',51.54,-0.10,'london'),('Hackney',51.55,-0.06,'london'),('Brixton',51.46,-0.11,'london'),('Heathrow',51.47,-0.45,'london'),('Baker Street',51.52,-0.16,'london'),('107 Baker Street',51.52,-0.16,'london'),('Coal Hill School',51.526,-0.078,'london'),
('High Wycombe',51.63,-0.75,'home'),('Slough',51.51,-0.59,'home'),('Dover',51.13,1.31,'home'),('Hastings',50.86,0.57,'home'),('Worthing',50.81,-0.37,'home'),('Brighton',50.83,-0.14,'home'),('Pease Pottage',51.0,-0.22,'home'),('Colchester',51.89,0.90,'home'),('Canterbury',51.28,1.08,'home'),('Kent',51.2,0.7,'home'),('Surrey',51.25,-0.4,'home'),('Sussex',50.95,-0.2,'home'),('Essex',51.77,0.5,'home'),('Hertfordshire',51.8,-0.2,'home'),('Berkshire',51.45,-1.0,'home'),('Buckinghamshire',51.8,-0.8,'home'),('Bedfordshire',52.05,-0.45,'home'),('Reading',51.45,-0.97,'home'),('Oxford',51.75,-1.26,'home'),('Guildford',51.24,-0.57,'home'),('Maidstone',51.27,0.52,'home'),('Southend',51.54,0.71,'home'),
('Manchester',53.48,-2.24,'england'),('York',53.96,-1.08,'england'),('Burnley',53.79,-2.24,'england'),('Halifax',53.72,-1.86,'england'),('Merseyside',53.4,-2.99,'england'),('Hoxteth',53.39,-2.96,'england'),('Cambridge',52.2,0.12,'england'),('Bristol',51.45,-2.59,'england'),('Bath',51.38,-2.36,'england'),('Cornwall',50.3,-4.9,'england'),('Devon',50.7,-3.8,'england'),('Norfolk',52.7,1.0,'england'),('Stockbridge',51.11,-1.49,'england'),('Imber',51.2,-2.0,'england'),('Truro',50.26,-5.05,'england'),('Sheffield',53.38,-1.47,'england'),('Leeds',53.8,-1.55,'england'),('Birmingham',52.48,-1.9,'england'),('Newcastle',54.98,-1.61,'england'),('Nottingham',52.95,-1.15,'england'),('Dorset',50.75,-2.35,'england'),('Yorkshire',53.95,-1.3,'england'),('Lancashire',53.8,-2.6,'england'),('Cumbria',54.6,-3.0,'england'),
('Scotland',56.8,-4.2,'uk'),('Edinburgh',55.95,-3.19,'uk'),('Glasgow',55.86,-4.25,'uk'),('Aberdeen',57.15,-2.09,'uk'),('Cardiff',51.48,-3.18,'uk'),('Wales',52.3,-3.7,'uk'),('Abertysswg',51.74,-3.26,'uk'),('Dublin',53.35,-6.26,'uk'),('Ireland',53.4,-8.0,'uk'),('Belfast',54.6,-5.93,'uk'),('Isle of Man',54.23,-4.55,'uk'),
('Paris',48.86,2.35,'europe'),('Rome',41.9,12.5,'europe'),('Berlin',52.52,13.4,'europe'),('East Berlin',52.52,13.45,'europe'),('Copenhagen',55.68,12.57,'europe'),('Jersey',49.19,-2.1,'europe'),('Guernsey',49.45,-2.58,'europe'),('Ypres',50.85,2.88,'europe'),('Teutoburg Forest',52.4,8.5,'europe'),('Bad Homburg Spa',50.23,8.62,'europe'),('Vichy France',46.1,3.4,'europe'),('The South of Vichy France',44.0,3.0,'europe'),('Guyenne',44.5,0.5,'europe'),('Madrid',40.42,-3.7,'europe'),('Vienna',48.2,16.37,'europe'),('Venice',45.44,12.33,'europe'),('Athens',37.98,23.73,'europe'),('Moscow',55.75,37.6,'europe'),('Amsterdam',52.37,4.9,'europe'),('Prague',50.08,14.43,'europe'),('Lisbon',38.72,-9.14,'europe'),('Istanbul',41.0,28.98,'europe'),('Smyrna',38.42,27.14,'world'),
('New York City',40.71,-74.0,'world'),('Chicago',41.88,-87.63,'world'),('Alaska',64.2,-149.5,'world'),('Belize',17.2,-88.5,'world'),('San Juan',18.47,-66.1,'world'),('Seychelles',-4.68,55.5,'world'),('African rainforest',0.0,22.0,'world'),('Krakatoa',-6.1,105.42,'world'),('Alcatraz',37.83,-122.42,'world'),('Los Angeles',34.05,-118.24,'world'),('Cairo',30.04,31.24,'world'),('Tokyo',35.68,139.7,'world'),('Japan',36.2,138.25,'world'),('Sydney',-33.87,151.2,'world'),('Mumbai',19.07,72.88,'world'),('India',20.6,78.96,'world'),('China',35.0,103.0,'world'),('Egypt',26.8,30.8,'world'),('Antarctica',-82.0,0.0,'world'),
]
FRAC={'london':(1.05,1.8,25),'home':(2.05,2.9,130),'england':(3.1,3.9,None),'uk':(4.3,4.8,None)}
def place_earth(name,lat,lon,reg):
    if reg=='london': lo,hi,sc=FRAC['london']; return 1,round(lo+min(km(LON,(lat,lon))/sc,1)*(hi-lo),2),'Greater London: distance from Shoreditch'
    if reg=='home': lo,hi,sc=FRAC['home']; return 2,round(lo+min(km(LON,(lat,lon))/sc,1)*(hi-lo),2),'Home Counties: distance from London'
    if reg=='england': return 3,round(3.1+max(0,min((lat-50.0)/(55.2-50.0),1))*0.8,2),'England: south low, north high (by latitude)'
    if reg=='uk':
        if lat>=55: return 4,round(4.55+min((lat-55)/3,1)*0.25,2),'UK/Ireland: Scotland, far north highest'
        return 4,round(4.3+min(km(LON,(lat,lon))/500,1)*0.35,2),'UK/Ireland: nearest to England lowest'
    if reg=='europe': return 5,round(5.1+min(km(LON,(lat,lon))/3000,1)*0.8,2),'Europe: distance from the UK'
    if reg=='world':
        if lat<-70: return 6,6.9,'Earth global: Antarctica'
        return 6,round(6.1+min(km(CAIRO,(lat,lon))/17000,1)*0.7,2),'Earth global: distance from the Near East'
SPACE={'moon':(8,8.5),'mars':(9,9.4),'venus':(9,9.2),'mercury':(9,9.1),'jupiter':(10,10.1),'saturn':(10,10.3),'titan':(10,10.65),'neptune':(10,10.8),'pluto':(10,10.9)}
def load_planets(path):
    t={}
    for r in csv.DictReader(open(path,encoding='utf-8-sig')):
        n=r['Planet'].strip(); 
        if n: t.setdefault(n.lower(),set()).add(r['Type'].strip().lower())
    return t
def frac_hash(name,lo=0.1,hi=0.84):
    h=int(hashlib.sha1(name.lower().encode()).hexdigest()[:6],16)/0xFFFFFF
    return round(lo+h*(hi-lo),2)
def build(planets_path):
    G={}
    for n,la,lo,reg in E_:
        b,y,basis=place_earth(n,la,lo,reg); G[n.lower()]=(b,y,basis)
    G['london']=(1,1.4,'Greater London: central London is about 1.4 (build guide 3.2.1)')
    G['england']=(3,3.5,'England: region middle (vague)'); G['northern england']=(3,3.8,'England: north is high')
    for k,(b,y) in SPACE.items(): G[k]=(b,y,'Solar system body (build guide 3.2.1)')
    pl=load_planets(planets_path)
    for n,types in pl.items():
        if n in G: continue
        if len(types)!=1: continue
        ty=next(iter(types))
        if ty=='human': G[n]=(11,round(11+frac_hash(n),2),'planets list: type human, band 11, name-hash fraction below 0.85')
        elif ty=='pocket universe': G[n]=(-2,round(-2-frac_hash(n),2),'planets list: type pocket universe (E-Space), band -02, name-hash fraction')
        elif ty=='alien': G[n]=(12,round(12+frac_hash(n),2),'planets list: type alien, band 12, name-hash fraction below 0.85')
    # wiki planet pages (planet_clues_v1.csv): only where the planets list has no single human/alien type
    import os
    cp=os.path.join(os.path.dirname(os.path.abspath(planets_path)),'..','..','docs','eyespider_combined_list','planet_clues_v1.csv') if False else 'docs/eyespider_combined_list/planet_clues_v1.csv'
    if os.path.exists(cp):
        for r in csv.DictReader(open(cp,encoding='utf-8')):
            n=r['planet'].lower()
            if n.startswith('gallifrey'): continue
            if r.get('pocket universe')=='E-Space':
                G[n]=(-2,round(-2-frac_hash(n),2),'E-Space (pocket universe): band -02 (build guide 3.2); wiki planet page category E-Space planets'); continue
            if n in G or re.search(r'\(.*(?:TV|audio|comic|novel|short)',n): continue
            lt=r['planets list type']
            if lt in('human','alien'): continue
            wc=r['wiki clue']
            if wc=='human': G[n]=(11,round(11+frac_hash(n),2),'wiki planet page: human clue (%s), band 11, name-hash fraction below 0.85'%r['wiki clue basis'][:30])
            elif wc=='alien (text only)': G[n]=(12,round(12+frac_hash(n),2),'wiki planet page: alien clue (text), band 12, name-hash fraction below 0.85')
    G['gallifrey']=(13,13.18,'Gallifrey: band 13 (build guide 3.2); median of the existing Gallifrey beats')
    G['e-space']=(-2,-2.5,'E-Space (pocket universe): band -02 (build guide 3.2); generic E-Space, middle of the band')
    return G
if __name__=='__main__':
    import sys
    G=build(sys.argv[1]); print(len(G))
    w=csv.writer(open(sys.argv[2],'w',newline='',encoding='utf-8')); w.writerow(['place','band','y','basis'])
    for k,(b,y,basis) in sorted(G.items()): w.writerow([k,b,y,basis])
