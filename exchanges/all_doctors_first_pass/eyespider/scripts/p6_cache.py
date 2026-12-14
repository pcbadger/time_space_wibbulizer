"""Pass 6 step 1: read the wiki dumps once and keep only story pages (title, infobox, Doctors, plot paragraphs) in a pickle outside git (/tmp/p6_wiki.pkl).
The pickle holds wiki prose, so it stays out of the repo; derived CSVs hold facts and counts only."""
import sys,glob,re,pickle,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wiki_parse
from wiki_parse import infobox,clean,pages
from p2_wiki import suffix_media,DOC
PLOT=re.compile(r'^(plot|synopsis|summary)$',re.I)
def plain(s):
    s=re.sub(r'\{\{[^{}]*\}\}','',s); s=re.sub(r'\{\{[^{}]*\}\}','',s)
    s=re.sub(r'<ref[^>]*?/>|<ref[^>]*?>.*?</ref>','',s,flags=re.S)
    s=re.sub(r'\[\[(?:File|Image|Category):[^\]]*\]\]','',s)
    s=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',s)
    s=re.sub(r"'''?",'',s); s=re.sub(r'<[^>]+>','',s)
    return s
def plot_paras(tx):
    out=[];cur=None;sub=''
    for line in tx.split('\n'):
        m=re.match(r'^(=+)\s*([^=]+?)\s*=+\s*$',line)
        if m:
            lvl=len(m.group(1))
            if lvl==2: cur=bool(PLOT.match(m.group(2))); sub=''
            elif cur: sub=m.group(2)
            continue
        if cur and line.strip() and not line.startswith(('{','|','*:','[[File')):
            p=plain(line).strip()
            if len(p)>40: out.append((sub,p))
    return out
if __name__=='__main__':
    files=sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/*.xml')); seen={}; kc=collections.Counter()
    for f in files:
        for t,ns,tx in pages(f):
            if ns!='0' or t in seen or '{{Infobox Story' not in tx: continue
            ib=infobox(tx); kc.update(ib.keys())
            def sect(names):
                out=[];cur=False
                for line in tx.split('\n'):
                    m=re.match(r'^(=+)\s*([^=]+?)\s*=+\s*$',line)
                    if m:
                        if len(m.group(1))==2: cur=m.group(2).strip().lower() in names
                        continue
                    if cur and line.strip(): out.append(plain(line).strip())
                return ' '.join(out)
            docs=set(DOC[x] for x in re.findall(r'(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth) doctor',clean(ib.get('doctor','')).lower()))
            seen[t]=dict(title=t,medium=suffix_media(t),doctors=docs,ib={k:clean(v) for k,v in ib.items() if k in('enemy','featuring','companions','characters','villains','species','setting','doctor','enemies','monsters','other','antagonists')},paras=plot_paras(tx),blurb=sect({"publisher's summary"}),chars=sect({'characters','cast'}))
    seen['Empire of Death (TV story)']=dict(title='Empire of Death (TV story)',medium='TV',doctors={15},ib={'enemy':'Sutekh','companions':'Ruby Sunday, Melanie Bush','doctor':'Fifteenth Doctor','featuring':'Sue, Kate, Ibrahim, Rose, Vlinx, Carla, Louise, Cherry, Flood'},paras=[],blurb='',chars='')   # from the uploaded wiki page (The Dude, 14 Dec 2026); infobox fields only
    pickle.dump(seen,open('/tmp/p6_wiki.pkl','wb'))
    print(len(seen),'story pages;',sum(1 for v in seen.values() if v['paras']),'with plot;',kc.most_common(25))
