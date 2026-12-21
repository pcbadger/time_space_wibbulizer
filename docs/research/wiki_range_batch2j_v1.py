"""Research batch 2j, Dr. Third (novel, Third Doctor; 21 Dec 2026): the wiki setting is "England, 1970s" on Tardis Wiki and TARDIS.wiki. Under The Dude's companion rule (21 Dec 14:00: strong for the Third Doctor and the 1970s, stronger with UNIT personnel) the cast list has Liz Shaw, Jo Grant and Mike Yates, so the bracket is Liz's start to Jo's end, 1970 to 1973. Inference; medium. Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
R = {  # id: (range, confidence, cast evidence)
 'V2-THIRDD-0158': ((1970, 1973), 'medium', 'Liz Shaw, Jo Grant and Mike Yates'),
}
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, ((lo, hi), conf, ev) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = 'Research batch 2j (The Dude, 21 Dec 2026 14:00: the companion is a strong indicator for the Third Doctor and the 1970s, stronger with other UNIT personnel): wiki setting 1970s, narrowed to %d to %d by the cast (%s); plotted at the midpoint' % (lo, hi, ev)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', '%d to %d (midpoint; inferred from the cast)' % (lo, hi)), ('dateConfidence', conf), ('v2.dateStatus', 'researched: wiki decade, narrowed by the cast (inferred)'),
            ('v2.dateSource', 'Wiki setting "1970s" (Tardis Wiki, TARDIS.wiki agrees) narrowed by the cast list: %s; an inference from the companion era, not a stated date' % ev),
            ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    for f, val in vals: rows.append([bid, f, json.dumps(val), why])
    led.append([b['title'], bid, 'date', before, 'wiki "1970s", cast: %s, range %d to %d (inferred)' % (ev, lo, hi), 'Tardis Wiki + TARDIS.wiki setting; companion/UNIT era (The Dude 21 Dec 14:00)', 'applied in research batch 2j'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
