"""Full inventory of every inventory-directory file modified after its creation commit, with commit hashes, subjects and a classification (Chas 7640690047). Read-only audit; research only."""
import subprocess, csv, collections, re
def git(*a): return subprocess.run(['git', *a], capture_output=True, text=True).stdout
names = [l for l in git('log', '--relative', '--diff-filter=A', '--name-only', '--format=', '--', '.').split('\n') if l.strip()]
rows = []
for f in sorted(set(names)):
    log = git('log', '--follow', '--format=%h|%s', '--', f).strip().split('\n')
    log = [l for l in log if l]
    if len(log) < 2 or f.endswith('README.md'): continue
    created = log[-1]; mods = log[:-1]
    chain = re.search(r'location_class_v(\d+)\.csv$', f)
    for m in mods:
        h, subj = m.split('|', 1)
        if chain and 4 <= int(chain.group(1)) <= 11 and re.search('regenerat', subj, re.I): cls = 'authorised: documented builder rerun (location chain regenerated)'
        elif re.search('regenerat|rerun', subj, re.I): cls = 'authorised: documented regeneration'
        elif re.search('batch|evidence|round|research|listing|decision|record|fix|correct|refetch|apply|recover|disregard|explicit|snapshot|ledger|proxy|addenda', subj, re.I): cls = 'documented in commit message: incremental revision of a working file'
        else: cls = 'unexplained'
        rows.append(dict(file=f, created_commit=created.split('|')[0], created_subject=created.split('|', 1)[1][:90], modifying_commit=h, modifying_subject=subj[:140], classification=cls))
with open('modification_inventory_v1.csv', 'w', encoding='utf-8', newline='') as o:
    w = csv.DictWriter(o, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
c = collections.Counter(r['classification'] for r in rows); print(len(rows), 'modifications across', len({r['file'] for r in rows}), 'files', dict(c))
