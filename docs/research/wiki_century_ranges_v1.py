"""Whole-century wiki settings entered as ranges (The Dude, 21 Dec 2026 20:38: "enter ranges"). 15 single-setting beats whose Tardis Wiki infobox gives only a century.
Convention: the Nth century = (N-1)*100+1 to N*100; "early" = first half, "late" = second half, "mid" = middle half (1926 to 1975 for the 20th); "1st century BC" = -100 to -1. Plotted at the midpoint.
Medium and Doctor match the wiki page. Only the Tardis Wiki dump was checked here (status "researched: one wiki page"; TARDIS.wiki not fetched for these).
HELD (not entered): The Caves of Androzani (V2-FIFTHD-0022: the wiki says 51st century but the story's beat 137 carries the AHistory date 2884; a conflict, not a gap), every 21st-century setting (a midpoint of 2050 would plot a present-day story in the future: Salt of the Earth, The Wizard of Time, The Glarn Strategy, Organism 96, The Deadstone Memorial,
The Continuity Cap, Blood Will Out, Frosty the Snowdemon, The Romanov Project) and multi-setting pages (The Time Snatch, Poison of the Daleks, Prelude The Dimension Riders, Last of the Cybermen, The Road To... x3, Body Snatched, The Quintessence).
Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
R = {  # id: (from, to, label, wiki setting)
 'V2-FIRSTD-0323': (1901, 2000, '1901 to 2000 (20th century; midpoint)', 'An unnamed nation, Earth, the 20th century'),
 'V2-THIRDD-0050': (1901, 2000, '1901 to 2000 (20th century; midpoint)', 'England, 20th century'),
 'V2-THIRDD-0157': (1901, 2000, '1901 to 2000 (20th century; midpoint)', 'Cambridge, summer, 20th century'),
 'V2-THIRDD-0351': (1901, 2000, '1901 to 2000 (20th century; midpoint)', 'London and the Moon, 20th century'),
 'CM03-0114': (1901, 2000, '1901 to 2000 (20th century; midpoint)', 'Bayscroft, 20th century England'),
 'P31-0602': (1901, 1950, '1901 to 1950 (early 20th century; midpoint)', 'Portugal, the early 20th century'),
 'CM10-0042': (1926, 1975, '1926 to 1975 (mid 20th century; midpoint)', 'Sweet Haven, mid 20th century'),
 'row385': (1801, 1900, '1801 to 1900 (19th century; midpoint)', 'Germany, 19th century'),
 'P31-1657': (1801, 1900, '1801 to 1900 (19th century; midpoint)', 'Wales, 19th century'),
 'row161': (-100, -1, '100 BC to 1 BC (1st century BC; midpoint)', 'Alexandria and Actium, 1st century BC'),
 'P31-0946': (2101, 2200, '2101 to 2200 (22nd century; midpoint)', 'Fraternity, 22nd century'),
 'V2-THIRDD-0290': (2301, 2400, '2301 to 2400 (24th century; midpoint)', 'Prague, 24th century'),
 'CM10-0047': (2801, 2900, '2801 to 2900 (29th century; midpoint)', 'Sanctum Shopping & Dining, Earth, 29th century'),
 'row942': (5801, 5900, '5801 to 5900 (59th century; midpoint)', 'Naxios, 59th century'),
}
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, (lo, hi, label, st) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = 'Century ranges (The Dude, 21 Dec 2026 20:38: "enter ranges"): Tardis Wiki infobox setting "%s"; entered as the range %d to %d, plotted at the midpoint; one wiki checked' % (st, lo, hi)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', label), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: one wiki page'),
            ('v2.dateSource', 'Tardis Wiki infobox setting "%s" (century only; one wiki checked); entered as a range (The Dude 21 Dec 2026)' % st), ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    fl = b.get('flags') or []
    if WEAK & set(fl): vals.append(('flags', [x for x in fl if x not in WEAK]))
    for f, val in vals: rows.append([bid, f, json.dumps(val) if isinstance(val, (str, list)) else val, why])
    led.append([b['title'], bid, 'date', before, '%s (range %d to %d)' % (st, lo, hi), 'Tardis Wiki (dump) only; TARDIS.wiki not checked', 'applied in century ranges batch'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
