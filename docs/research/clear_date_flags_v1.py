"""Removes the year-placeholder / year-interpolated flags from beats whose date was replaced by a sourced value (research batches 2 and 2b, 21 Dec 2026), so the confidence
report (confidence.py) no longer caps their date at low. Appends flags rows to beat_corrections_v1.csv. Usage: clear_date_flags_v1.py ID [ID ...] (run from a repo worktree after a build)."""
import csv, json, glob, sys
D = 'docs/eyespider_combined_list/'
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
beats = {}
for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows = []
for bid in sys.argv[1:]:
    fl = beats[bid].get('flags') or []
    if WEAK & set(fl):
        rows.append([bid, 'flags', json.dumps([x for x in fl if x not in WEAK]), 'Date replaced by a sourced value (research batch 2, The Dude 21 Dec 2026: interpolated values rank below the wiki, story text, AHistory and Big Finish pages); weak-date flag removed'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
print(len(rows), 'flag rows')
