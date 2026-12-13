import sys, glob, re
from bs4 import BeautifulSoup
for f in sorted(glob.glob('/mnt/user-data/uploads/*Complete_Adventures*.html')):
    raw=open(f,'rb').read()
    try: t=raw.decode('utf-8')
    except: t=raw.decode('cp1252')
    s=BeautifulSoup(t,'lxml')
    name=re.sub(r'.*Adventures_-_|\.html','',f)
    print('=====',name)
    for tb in s.find_all('table'):
        cls=tb.get('class')
        if not cls or cls[0] not in ('tv','au','nv','cm','ss','vd','lv','od','ft','in'): continue
        if tb.find('table'): continue
        hdr=[th.get_text(' ',strip=True) for th in tb.find_all('th')]
        rows=tb.find_all('tr')
        # preceding text
        prev=tb.find_previous(['b','h1'])
        print(' table',cls,'rows',len(rows),'hdr',hdr,'| prev b:',prev.get_text(' ',strip=True)[:70] if prev else None)
