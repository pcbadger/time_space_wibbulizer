"""Withdraw the three batch 2k dates (21 Dec 2026, Chas review of PR 125): row1224 Hive of Horror, row1226 The Demon of Paris and row1228 Starfall
look like duplicates of the owner-list rows OL-AG-HN5, OL-AG-DQ2 and OL-AG-DQ4 (same title, Doctor, medium and series part; same dates today).
Until the identity is settled the three beats are held: their correction rows are removed (so they go back to the interpolated date) and the ledger
rows become 'held'. Run from a repo worktree, then rebuild twice. Safe to re-run."""
import csv
IDS = {'row1224': 'OL-AG-HN5', 'row1226': 'OL-AG-DQ2', 'row1228': 'OL-AG-DQ4'}
p = 'docs/eyespider_combined_list/beat_corrections_v1.csv'
raw = open(p, newline='', encoding='utf-8').read()
lines = raw.splitlines(keepends=True)
keep = [l for l in lines if l.split(',', 1)[0] not in IDS]
open(p, 'w', newline='', encoding='utf-8').write(''.join(keep))
print(len(lines) - len(keep), 'correction lines removed')
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: rows = list(csv.reader(f))
n = 0
for r in rows:
    if len(r) > 6 and r[1] in IDS and r[2] == 'date' and r[6].startswith('applied in research batch 2k'):
        r[4] = r[4] + '; TARDIS.wiki exact date (Chas: a Penguin page confirms only the decade/place)'
        r[6] = ('held: possible alias of owner-list row %s (same title, Doctor, medium, series part); identity to be settled, '
                'scene not analysed, so no date change' % IDS[r[1]])
        n += 1
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(rows)
print(n, 'ledger rows held')
