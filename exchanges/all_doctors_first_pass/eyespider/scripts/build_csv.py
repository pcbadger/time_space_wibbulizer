import re, glob, csv, sys, collections
from bs4 import BeautifulSoup, Tag, NavigableString

SRC = {'tv':'TV episodes','nv':'Novels','cm':'Comic strips','ss':'Short stories','au':'Audio adventures',
       'in':'Interactive material','lv':'Live performances','vd':'Additional video','od':'Oddities',
       'ft':'Unseen adventures and other footnotes'}
DOCS = ['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','War','Ninth','Tenth','Eleventh',
        'Twelfth','Thirteenth','Fourteenth','Fifteenth']
# section headings for the two multi-section pages, in table order (checked against the text before each table)
APOC = ['Apocryphal stories','Memory Tardis (Tales of the Tardis)','Fugitive Doctor','Cinematic Doctor (Peter Cushing)',
        'Alternative first Doctor','Alternative third Doctor','Doctor of War',
        'Other alternative realities and divergent timelines','Dr Smith (alternative timeline)','Alternative ninth Doctor',
        'Meta-Crisis Doctor','Future Merlin Doctor','Theatrical future Doctors','Pragmatic future Doctor',
        'Other potential future Doctors', None]   # last table is only a "Go to" link
ADD = ["Companions' adventures",'Gallifrey (Romana, Leela and K-9)','Gallifrey (Ace, Romana and Leela)','UNIT',
       'Sarah Jane Smith','Rose Tyler','Torchwood','Bernice Summerfield and the New Adventures']

def clean(s):
    return re.sub(r'\s+',' ',s.replace('\xa0',' ')).strip()

def cell_text(td):
    """text of a cell; <br> -> ' / ', except a line that starts with nbsp is a wrapped continuation of the previous line"""
    parts=['']
    for el in td.descendants:
        if isinstance(el,NavigableString):
            parts[-1]+=str(el)
        elif isinstance(el,Tag) and el.name=='br':
            parts.append('')
    out=''
    for i,p in enumerate(parts):
        wrapped = p.startswith('\xa0') or p.startswith('  ')
        t=clean(p)
        if not t: continue
        if not out: out=t
        elif wrapped and p.startswith('\xa0'): out+=' '+t
        else: out+=' / '+t
    return out

def links(td):
    res=[]
    for a in td.find_all('a'):
        h=a.get('href')
        if not h: continue
        res.append((clean(a.get_text(' ')), h))
    return res

def anchors(td):
    return [a['name'] for a in td.find_all('a') if a.get('name')]

def isdata(t):
    return t.get('class') and t['class'][0] in SRC and not t.find('table')

rows_out=[]; stats=collections.Counter(); anomalies=[]
def read(path):
    raw=open(path,'rb').read()
    try: return raw.decode('utf-8')
    except UnicodeDecodeError: return raw.decode('cp1252')

for f in sorted(glob.glob('/mnt/user-data/uploads/*Complete_Adventures*.html')):
    name=re.sub(r'.*Adventures_-_|\.html$','',f).replace('_',' ')
    soup=BeautifulSoup(read(f),'lxml')
    tables=[t for t in soup.find_all('table') if isdata(t)]
    for ti,tb in enumerate(tables):
        if name=='Apocrypha':
            label=APOC[ti]; 
            if label is None: continue
        elif name=='Addenda': label=ADD[ti]
        else: label=name if name=='War Doctor' else name
        seq=0
        carry={}   # col -> [remaining, td]
        tcls=tb['class'][0]
        for tr in tb.find_all('tr'):
            if tr.find('th'): continue
            tds=tr.find_all('td',recursive=False)
            cells=[]  # (col,colspan,td,carried)
            col=0
            def fill():
                global col
            # place carried cells and new cells left to right
            ci=0; col=0
            placed=[]
            new=list(tds)
            while new or any(c in carry and carry[c][0]>0 for c in range(col,col+1)):
                if col in carry and carry[col][0]>0:
                    carry[col][0]-=1
                    placed.append((col,1,carry[col][1],True)); col+=1; continue
                if not new: break
                td=new.pop(0)
                cs=int(td.get('colspan',1)); rs=int(td.get('rowspan',1))
                placed.append((col,cs,td,False))
                if rs>1:
                    for k in range(cs): carry[col+k]=[rs-1,td]
                col+=cs
            # also any trailing carried cells beyond the last new td
            while col in carry and carry[col][0]>0:
                carry[col][0]-=1; placed.append((col,1,carry[col][1],True)); col+=1
            # row source
            rc=tr.get('class')
            code=rc[0] if rc and rc[0] in SRC else None
            basis='row colour' if code else None
            if code is None:
                for (c,cs,td,car) in placed:
                    if not car and c==1 and td.get('class') and td['class'][0] in SRC:
                        code=td['class'][0]; basis='cell colour'; stats['td-level source class']+=1; break
            if code is None:
                code=tcls; basis='table default (row has no colour)'
                if tcls!='tv' and placed and placed[0][1]==2 and not placed[0][3]: stats['unclassed colspan2 title row in non-tv table']+=1; anomalies.append((name,cell_text(placed[0][2])[:50],'unclassed TV-like row'))
            title=loc=notes=''
            ttd=[]; allcells=[]
            for (c,cs,td,car) in placed:
                allcells.append(td)
                txt=cell_text(td)
                if cs>=3:
                    notes=txt; 
                elif c==0 and cs==2:
                    title=txt
                elif c==0:
                    title=txt
                elif c==1 and cs==2:
                    loc=txt  # location+notes merged
                    anomalies.append((name,txt[:60],'cell spans loc+notes'))
                elif c==1:
                    loc=txt
                elif c==2:
                    notes=txt
                else:
                    anomalies.append((name,txt[:60],'extra column %d'%c))
            if code=='ft' and not title and notes.startswith('Go to'): continue
            if not (title or loc or notes): continue
            seq+=1
            # links & anchors from distinct tds
            seen=set(); L=[]; FN=[]; AN=[]
            for td in allcells:
                if id(td) in seen: continue
                seen.add(id(td))
                for t,h in links(td):
                    (FN if 'notes.html' in h else L).append((t,h))
                AN+=anchors(td)
            def lk(items): 
                out=[]; 
                for t,h in items:
                    s=(t+' <'+h+'>') if t else '<'+h+'>'
                    if s not in out: out.append(s)
                return '; '.join(out)
            fn=[]; 
            for t,h in FN:
                if h not in fn: fn.append(h)
            rows_out.append({
                'doctor':label,'source':SRC[code],'title':title,'location':loc,'notes':notes,
                'page':name,'seq':seq,'source_code':code,'source_basis':basis,'title_parts':(title.count(' / ')+1) if title else 0,
                'anchor_id':' '.join(dict.fromkeys(AN)),'crossref_links':lk(L),'footnote_link':' '.join(fn)})
            stats[(label,SRC[code])]+=1

ORDER=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','War','Ninth','Tenth','Eleventh','Twelfth','Thirteenth','Fourteenth','Fifteenth','Apocrypha','Addenda']
def okey(r):
    pg=r['page'].replace(' Doctor','')
    return (ORDER.index(pg), r['seq'] if pg not in('Apocrypha','Addenda') else 0, 0)
import itertools
rows_out=[r for _,g in itertools.groupby(rows_out,key=lambda r:(r['page'],r['doctor'])) for r in g]  # keep sections together
rows_out.sort(key=lambda r:ORDER.index(r['page'].replace(' Doctor','')))   # stable sort keeps section + row order
cols=['doctor','source','title','location','notes','page','seq','source_code','source_basis','title_parts','anchor_id','crossref_links','footnote_link']
with open('/home/claude/eyespider_work/eyespider_complete_adventures.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=cols); w.writeheader(); w.writerows(rows_out)
print(len(rows_out),'rows')
per=collections.Counter(r['doctor'] for r in rows_out)
for k,v in per.items(): print(v,k)
print('anomalies',len(anomalies)); 
for a in anomalies[:20]: print(a)
print('td-level',stats['td-level source class'])
