"""21st-century wiki settings entered as ranges (The Dude, 22 Dec 2026 08:55: "21st century stories should be 2001 to 2026"). Nine single-setting beats whose Tardis Wiki infobox gives only the 21st century.
Plain, "c." and "early" 21st century (and seasons such as "late Autumn", which are not a part of the century) = 2001 to 2026, capped at the present so a present-day story is not plotted in the future; plotted at the midpoint, 2013.5.
"Late 21st century" (Salt of the Earth, The Romanov Project) means the late 21st century (The Dude, 22 Dec 2026 09:02: "Late 21st century means late 21st. Don't cap those"): by the earlier convention (late = second half) it is 2051 to 2100, midpoint 2075.5, not capped.
EXCLUDED by the owner (22 Dec 2026 09:02: "exclude mid 21st and near future stories"): any story whose wiki setting says mid 21st century or near future stays out of this batch (none of the nine below says either; checked against the infobox settings).
Medium and Doctor match the wiki page. Only the Tardis Wiki dump was checked (status "researched: one wiki page"). Not entered: The Deadstone Memorial's Fifth Doctor Prose beat (V2-FIFTHD-0031, already sourced to 2004; a different Doctor from the wiki page) and multi-setting pages.
Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
R = {  # id: (from, to, label, wiki setting)
 'row143': (2001, 2026, '2001 to 2026 (21st century, to the present; midpoint)', 'England, c. 21st century'),
 'CM02-0037': (2001, 2026, '2001 to 2026 (21st century, to the present; midpoint)', 'Garden centre, Christmas, 21st century'),
 'CM02-0023': (2001, 2026, '2001 to 2026 (early 21st century, to the present; midpoint)', 'Early 21st century, Earth'),
 'P31-0505': (2001, 2026, '2001 to 2026 (21st century, to the present; midpoint)', 'Farringham, late Autumn, 21st century'),
 'P31-0503': (2001, 2026, '2001 to 2026 (21st century, to the present; midpoint)', "''W. H. Allen'', late October, 21st century"),
 'P31-1093': (2001, 2026, '2001 to 2026 (early 21st century, to the present; midpoint)', 'England, early 21st century'),
 'P31-1506': (2001, 2026, '2001 to 2026 (21st century, to the present; midpoint)', 'Earth, 21st century'),
 'V2-THIRDD-0238': (2051, 2100, '2051 to 2100 (late 21st century; midpoint)', 'Australia, late 21st century'),
 'row1391': (2051, 2100, '2051 to 2100 (late 21st century; midpoint)', 'North Pole, late 21st century'),
}
def dsrc(st, lo, hi):
    """Source evidence and owner rule kept apart (reviewer, PR 135): the wiki says only the setting text; the range ends come from the owner's conventions."""
    if hi == 2026: return 'Source evidence: Tardis Wiki infobox setting "%s" (century only; one wiki checked). Owner rule, not source: 21st-century stories are entered as 2001 to 2026, ending at the present (The Dude, 22 Dec 2026)' % st
    return 'Source evidence: Tardis Wiki infobox setting "%s" (one wiki checked). Owner rule, not source: late 21st century is entered as the second half, 2051 to 2100, not capped at 2026 (The Dude, 22 Dec 2026)' % st
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, (lo, hi, label, st) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = '21st-century ranges (The Dude, 22 Dec 2026 08:55): Tardis Wiki infobox setting "%s"; entered as the range %d to %d, plotted at the midpoint; one wiki checked' % (st, lo, hi)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', label), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: one wiki page'),
            ('v2.dateSource', dsrc(st, lo, hi)), ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    fl = b.get('flags') or []
    if WEAK & set(fl): vals.append(('flags', [x for x in fl if x not in WEAK]))
    for f, val in vals: rows.append([bid, f, json.dumps(val) if isinstance(val, (str, list)) else val, why])
    led.append([b['title'], bid, 'date', before, '%s (range %d to %d)' % (st, lo, hi), 'Tardis Wiki (dump) only; TARDIS.wiki not checked', 'applied in 21st-century ranges batch'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
