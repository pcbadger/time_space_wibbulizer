import csv,json,glob,re,unicodedata
def nk(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('&','and')
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'[^a-z0-9]','',s)
    for p in ('the','an','a'):
        if s.startswith(p) and len(s)>len(p): s=s[len(p):];break
    return s
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth']
ord2doc={ORD[i]+' Doctor':str(i+1)+(['st','nd','rd']+['th']*12)[i]+' Doctor' for i in range(15)}
def jd(d): return ord2doc.get(d,d)
R=[x for x in csv.DictReader(open('/home/claude/eyespider_work/appearances_list_only_rows.csv',encoding='utf-8-sig')) if x['where the record lives']=='JSON']
B={}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: B.setdefault(f,[]).append(b)
def find(story,doc):
    out=[]
    for f,bs in B.items():
        for b in bs:
            if b['doctor']==jd(doc) and nk(re.sub(r'\s*\((?:\d+[a-z]?\.|Part |Episode |Ep\.? |Ep\d|E\d).*\)\s*$','',b['title']))==nk(story): out.append((f,b))
    return out
if __name__=='__main__':
    for x in R:
        m=find(x['story'],x['Doctor'])
        print(x['story'],'|',x['Doctor'],'|',x['change needed'][:30],'|',[(b['id'],b['title'][:40],b.get('category')) for f,b in m])
