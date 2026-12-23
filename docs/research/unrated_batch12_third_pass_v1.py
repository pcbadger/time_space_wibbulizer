"""Sonic Sweep batch 12, third pass (The Dude, 23 Dec 2026: "do additional research on the batches"). Applies the HAND3 readings in unrated_batch12_eleventh_v1.py to the fields still unknown, then merges the rated rows into the decisions CSV (replacing the skipped row of the same beat and field, so one row per field) and appends the correction and ledger rows. Run once from a clean worktree after the build: python3 -I docs/research/unrated_batch12_third_pass_v1.py"""
import csv, importlib.util, os, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
spec = importlib.util.spec_from_file_location('b12', os.path.join(ROOT, 'docs', 'research', 'unrated_batch12_eleventh_v1.py')); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
out = M.run()
new = [r for r in out if r[5]]   # rated now; run() only looks at fields still unknown, so these are exactly the new ones
corr, led = M.apply(new)
path = M.R + 'unrated_batch12_eleventh_decisions_v1.csv'
rows = list(csv.reader(open(path, encoding='utf-8'))); head, body = rows[0], rows[1:]
key = {(r[0], r[3]): [x for x in r] + [M.step_of(r[5], r[6], r[8])] for r in new}
n = 0
for i, r in enumerate(body):
    k = (r[0], r[3])
    if k in key and not r[5]: body[i] = key[k]; n += 1
assert n == len(new), (n, len(new))
with open(path, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows([head] + body)
with open(M.D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
with open(M.R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
print(len(new), 'newly rated;', len(corr), 'correction rows;', sum(1 for r in new if r[9]), 'flagged')
