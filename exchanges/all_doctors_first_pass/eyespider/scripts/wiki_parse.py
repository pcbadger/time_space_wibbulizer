import sys,re,collections
import xml.etree.ElementTree as ET
LAST_REV={}
TRUNCATED={}
def pages(path):
    """yields (title, ns, text) for every complete page; a file cut off mid-page is read up to the last complete page and recorded in TRUNCATED"""
    ns='{http://www.mediawiki.org/xml/export-0.11/}'
    try:
        for ev,el in ET.iterparse(path):
            if el.tag==ns+'page':
                t=el.find(ns+'title').text; n=el.find(ns+'ns').text
                r=el.find(ns+'revision'); tx=r.find(ns+'text').text or ''
                rid=r.find(ns+'id'); LAST_REV[t]=rid.text if rid is not None else ''
                yield t,n,tx
                el.clear()
    except ET.ParseError as e:
        TRUNCATED[path]=str(e)
if __name__=='__main__':
    for f in sys.argv[1:]:
        c=collections.Counter(); T=[]
        for t,n,tx in pages(f):
            c[n]+=1; T.append(t)
        print(f,dict(c)); 
        suf=collections.Counter(re.findall(r'\(([^)]*)\)$',t)[0] if re.findall(r'\(([^)]*)\)$',t) else 'none' for t in T)
        print(suf.most_common(12)); print(T[:8])

def infobox(tx):
    m=re.search(r'\{\{Infobox Story[^\n]*\n(.*?)\n\}\}',tx,re.S)
    d={}
    if not m: return d
    for line in m.group(1).split('\n'):
        mm=re.match(r'\|\s*([^=|]+?)\s*=\s*(.*)$',line)
        if mm: d[mm.group(1).strip().lower()]=mm.group(2).strip()
    return d
def clean(s):
    s=re.sub(r'\{\{note\|.*?\}\}','',s or '')
    s=re.sub(r'\[\[([^\]|]*\|)?([^\]]*)\]\]',r'\2',s)
    s=re.sub(r'&lt;.*?&gt;|<.*?>','',s)
    return re.sub(r'\s+',' ',s).strip(' ,;')
def cats(tx): return re.findall(r'\[\[Category:([^\]|]+)',tx)
