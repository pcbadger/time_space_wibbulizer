import sys,json,re,glob,csv
exec(open('/home/claude/eyespider_scripts/json_dry.py').read().split("if __name__")[0])
APPLY = len(sys.argv)>1 and sys.argv[1]=='apply'
SKIP={'Scream of the Shalka'}   # no beat found / Shalka variant, needs own handling
targets=[]
for x in R:
    if x['change needed']!='remove this Doctor' or x['story'] in SKIP: continue
    for f,b in find(x['story'],x['Doctor']): targets.append((x,f,b))
ids={b['id'] for x,f,b in targets}
print('beats to remove',len(targets),'rows',len({(x['story'],x['Doctor']) for x,f,b in targets}))
# reference check: any other occurrence of the ids in data/, index.html, tools/
alltext={p:open(p,encoding='utf-8',errors='ignore').read() for p in glob.glob('data/*.json')+['index.html']+glob.glob('tools/*')}
for i in sorted(ids):
    n=sum(len(re.findall(r'"%s"'%re.escape(i),t)) for t in alltext.values())
    if n!=1: print('  id',i,'appears',n,'times')
if APPLY:
    byfile={}
    for x,f,b in targets: byfile.setdefault(f,set()).add(b['id'])
    for f,idset in byfile.items():
        s=open(f,encoding='utf-8').read(); nl=s.endswith('\n'); d=json.loads(s)
        before=len(d['beats']); d['beats']=[b for b in d['beats'] if b['id'] not in idset]
        out=json.dumps(d,indent=2,ensure_ascii=False)+('\n' if nl else '')
        open(f,'w',encoding='utf-8').write(out); print(f,before,'->',len(d['beats']))
