"""None sweep batch 2, follow-up (The Dude, 23 Dec 2026): "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests." (20:28) and "Also parallel universe is a valid band" (20:29).
Re-decides every held (looked or question) row of none_sweep_batch2_decisions_v1.csv with the updated rules of none_sweep_batch2_v1.py (a whole century is a range, 21st century 2001 to 2026; a named planet is placed by its class in the planets list, never defaulted to alien),
changes the rows that now resolve to overrides (rated low, old placeholder kept in the before-correction field) and appends their corrections. Rows that cannot be resolved stay as they were. No new source lookups: the evidence file is unchanged."""
import csv, json, os, sys, importlib.util
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); os.environ['GL_REPO'] = ROOT
sp = importlib.util.spec_from_file_location('ns', os.path.join(ROOT, 'docs', 'research', 'none_sweep_batch2_v1.py')); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
DEC = P.R + 'none_sweep_batch2_decisions_v1.csv'
rows = list(csv.reader(open(DEC, encoding='utf-8'))); head, body = rows[0], rows[1:]
beats = json.load(open(os.path.join(ROOT, 'data', P.FILE + '.json'), encoding='utf-8'))['beats']; B = {b['id']: b for b in beats}
held = {(r[0], r[3]) for r in body if r[9] in ('looked', 'question')}
cohort = []
for bid in sorted({k[0] for k in held}, key=lambda i: [b['id'] for b in beats].index(i)):
    cohort.append((B[bid], (bid, 'date') in held, (bid, 'place') in held))
new = P.decide(P.load_evidence(), beats, cohort)
newd = {(r[0], r[3]): r for r in new if (r[0], r[3]) in held}
changed = [r for k, r in newd.items() if r[9] == 'override']
for i, r in enumerate(body):
    k = (r[0], r[3])
    if k in newd and newd[k][9] == 'override': body[i] = newd[k]
corr, led = P.apply(changed, beats)
if '--write' in sys.argv:
    with open(DEC, 'w', newline='', encoding='utf-8') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(body)
    with open(P.D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(P.R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
for r in changed: print(r[1], '|', r[3], '|', r[8][:120])
print(len(changed), 'newly resolved of', len(held), 'held fields')
