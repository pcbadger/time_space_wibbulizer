import json,re,sys,collections,csv
sys.path.insert(0,'/home/claude/eyespider_scripts')
P='/home/claude/private_text_sources/'
pl=set()
for r in csv.DictReader(open('/home/claude/af_wt/exchanges/all_doctors_first_pass/planets_visited_high_confidence_v5.csv',encoding='utf-8-sig')):
    pl.add(r['Planet'])
def probe(bid):
    ex=json.load(open('/tmp/p2_exact.json'))
    for b,tf in ex:
        if b['id']!=bid: continue
        t=open(tf[1],encoding='utf-8',errors='ignore').read()
        print('=====',bid,b['title'],'|',b['doctor'],'|',b['media'],'| current:',b['loc'][:60],'|',b['yl'][:50])
        # start of story
        i=max(t.find('Prologue'),t.find('Chapter One'),t.find('PROLOGUE'),t.find('ONE'),0)
        m=re.search(r'(Prologue|PROLOGUE|Chapter One|CHAPTER ONE|\bOne\b)',t[2000:])
        s=2000+m.start() if m else 3000
        print('OPEN:',' '.join(t[s:s+700].split()))
        names=collections.Counter()
        for p in pl:
            if len(p)>3:
                c=len(re.findall(r'\b'+re.escape(p)+r'\b',t))
                if c: names[p]=c
        print('planets:',names.most_common(5))
        yrs=collections.Counter(int(x) for x in re.findall(r'(?<![\d,.£$])((?:1[0-9]|2[0-9]|3[0-9]|4[0-9])\d\d)(?![\d,])',t) if 1100<=int(x)<=5000)
        print('years:',yrs.most_common(6))
        for m in list(re.finditer(r'(\b[Tt]he year\b|\bcentury\b|\bAD\b|\bA\.D\.|\bBC\b|\b[Ee]arth date\b)',t))[:6]:
            print('  ~',' '.join(t[max(0,m.start()-90):m.start()+110].split()))
for a in sys.argv[1:]: probe(a)
