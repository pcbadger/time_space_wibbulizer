import json,re,sys,collections
P='/home/claude/private_text_sources/'
def load(f):
    t=open(f,encoding='utf-8',errors='ignore').read()
    return t
def years(t):
    c=collections.Counter()
    first={}
    for m in re.finditer(r'(?<![\d,.£$])(1[0-9]{3}|2[0-9]{3})(?![\d,])',t):
        y=int(m.group(1))
        if y<1000 or y>5000: continue
        c[y]+=1; first.setdefault(y,m.start())
    return c,first
def ctx(t,i,w=110): return ' '.join(t[max(0,i-w):i+w].split())
if __name__=='__main__':
    ex=json.load(open('/tmp/p2_exact.json'))
    want=sys.argv[1:]
    for b,tf in ex:
        if b['id'] not in want: continue
        t=load(tf[1]); c,first=years(t)
        print('=====',b['id'],b['title'],'|',b['doctor'],'|',tf[1].split('/')[-1][:50],'| chars',len(t))
        print('current:',b['loc'],'|',b['yl'])
        top=[y for y,_ in c.most_common(6)]
        print('years:',[(y,c[y]) for y in top])
        for y in top[:3]: print('  ',y,':',ctx(t,first[y]))
