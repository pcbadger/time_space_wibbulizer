"""Builds docs/research/none_sweep_batch10_evidence_v1.csv: one row per story and source, short setting facts only (page title, setting text, years, places). Inputs are private/outside this repo: the Tardis Wiki dump index (/tmp/p6_wiki.pkl) and the TARDIS.wiki infobox settings read through its MediaWiki API on 23 Dec 2026 (tw_settings.tsv). Reference only: the repo test reads the CSV."""
import json,pickle,re,csv,collections as C,sys
ROOT="/home/claude/ns10_wt"
d=pickle.load(open("/tmp/p6_wiki.pkl","rb"))
def norm(s): return re.sub(r'\s+',' ',(s or '').lower().replace('’',"'").replace('&','and')).strip()
idx=C.defaultdict(list)
for t,v in d.items(): idx[norm(re.sub(r"\s*\([^)]*\)\s*$","",t))].append(t)
MEDMAP={'Comic':['Comic'],'Audio':['Audio'],'Short story':['Short story','Prose'],'Prose':['Prose','Short story','Novel'],'Novel':['Novel','Prose'],'TV':['TV']}
SUF={'Comic':['comic story'],'Audio':['audio story'],'Short story':['short story'],'Prose':['short story','novel'],'Novel':['novel'],'TV':['TV story'],'Interactive':['video game','interactive story'],'Video':['home video','webcast'],'Other':['TV story','comic story'],'Live':['stage play'],'':['TV story']}
def clean(s):
    s=re.sub(r"\{\{il\|(.*?)\}\}",lambda m:"; ".join(m.group(1).split("|")),s)
    s=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r"\1",s)
    s=re.sub(r"<ref.*?(</ref>|/>)|<!--.*?-->|<br\s*/?>|\{\{[^}]*\}\}|'''?","",s,flags=re.S)
    return re.sub(r"\s+"," ",s).strip(" ;,")
def parse(raw):
    s=clean(raw or "")
    if s.startswith("|") or re.match(r"^\w+\s*=",s): return "",[],[],[],"",""
    bce=bool(re.search(r"\bB\.?C\.?E?\b",s))
    yrs=set();rngs=[];cent=[]
    for a,b in re.findall(r"(?<!\d)(\d{3,4})\s*(?:-|–|—|to)\s*(\d{3,4})(?!\d)",s): rngs.append((int(a),int(b)))
    for n in re.findall(r"(\d+)(?:st|nd|rd|th)\s+century",s,re.I): n=int(n); cent.append(((n-1)*100+1,n*100))
    for dc in re.findall(r"(?<!\d)(\d{3})0s",s): rngs.append((int(dc)*10,int(dc)*10+9))
    rest=re.sub(r"(?<!\d)\d{3,4}\s*(?:-|–|—|to)\s*\d{3,4}(?!\d)","",s)
    for y in re.findall(r"(?<![\d,.])(\d{3,4})(?![\d,]|s\b)",rest):
        y=int(y)
        if 100<=y<=9999: yrs.add(-y if bce else y)
    ap='1' if re.search(r"\bc\.|circa|around|about",s,re.I) else ''
    pl=re.sub(r"\b\d{1,2}(?:st|nd|rd|th)\s+century\b|(?<!\d)\d{3,4}0?s?(?!\d)|\bB\.?C\.?E?\b|\bc\.","",s)
    pl="; ".join(p.strip(" ,.;") for p in re.split(r"[;,]|\band\b|—|\(|\)",pl) if len(p.strip(" ,.;"))>2)
    return s,sorted(yrs),rngs,cent,ap,pl
TW={}
for ln in open("tw_settings.tsv",encoding="utf-8"):
    t,s=ln.rstrip("\n").split("\t",1); TW[t]=s
bs=json.load(open(ROOT+"/data/doctor_11.json"))["beats"]
n=[b for b in bs if (b["v2"].get("dateRating")=="none" and not b["v2"].get("dateRatingReview")) or (b["v2"].get("placeRating")=="none" and not b["v2"].get("placeRatingReview"))]
rows=[];seen=set();stats=C.Counter()
for b in n:
    base=re.sub(r'\s*\[.*','',b["title"]); med=b["v2"].get("media") or ""
    key=(norm(base),med)
    if key in seen: continue
    seen.add(key)
    parts=[base]+(base.split(" / ") if " / " in base else [])
    got=False
    # dump
    cs=idx.get(norm(base),[])
    for p in parts[1:]: cs=cs+idx.get(norm(p),[])
    pref=MEDMAP.get(med,[])
    if len(cs)>1:
        pm=[t for t in cs if d[t]['medium'] in pref]; cs=pm or cs
    for t in cs[:len(parts)]:
        st=d[t]['ib'].get('setting','')
        if not st:
            stats['dump page, no setting']+=1; rows.append([base,med,'Tardis Wiki (local dump)',t,'','','','','','']); continue
        s,ys,rg,ce,ap,pl=parse(st); 
        if not s: continue
        rows.append([base,med,'Tardis Wiki (local dump)',t,s[:300],';'.join(map(str,ys)),';'.join(f"{a}-{c}" for a,c in rg),';'.join(f"{a}-{c}" for a,c in ce),pl,ap]); got=True; stats['dump setting']+=1
    for p in parts:
        for sf in SUF.get(med,[]):
            t=f"{p} ({sf})"
            if t in TW:
                s,ys,rg,ce,ap,pl=parse(TW[t])
                if not s: continue
                rows.append([base,med,'TARDIS.wiki (infobox setting read 23 Dec 2026 via its MediaWiki API)',t,s[:300],';'.join(map(str,ys)),';'.join(f"{a}-{c}" for a,c in rg),';'.join(f"{a}-{c}" for a,c in ce),pl,ap]); got=True; stats['tw setting']+=1
    if not got: stats['no setting anywhere']+=1
print(stats,len(rows))
w=csv.writer(open("/home/claude/ns10_wt/docs/research/none_sweep_batch10_evidence_v1.csv","w",newline="",encoding="utf-8"),lineterminator="\n")
w.writerow(['story','medium','source','page','setting note','years stated','year ranges stated','century ranges stated','places stated','years approximate']); w.writerows(rows)
