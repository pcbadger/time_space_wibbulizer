"""Research batch 2e (21 Dec 2026): Doctor Who beats whose wiki setting is a decade, entered as date ranges (PR 120: plotted at the midpoint, span shown on selection).
Both wikis checked (Tardis Wiki dump infobox, TARDIS.wiki page fetched 21 Dec 2026) and agree. Range convention: "1970s" = 1970 to 1979; "late 1970s" = 1975 to 1979; "mid-2000s" = 2004 to 2006.
Not applied: Rivers of Light and Suspicious Minds (parked River Song beats, The Dude 16 Dec 20:46). Held: Ministry of Death and The Inhuman Empire (TARDIS.wiki gives a different setting), Chronomancer (a second setting in the 26th century). Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
R = {  # id: (from, to, wiki setting)
 'row147': (1975, 1979, 'Calcutta, late 1970s'),
 'row1374': (2010, 2019, 'Hexford, 2010s'),
 'P31-0568': (1985, 1989, 'Trentillys Castle, Wales, the late 1980s'),
 'P31-0670': (1980, 1989, 'London, 1980s'),
 'P31-0676': (1975, 1979, 'Earth, late 1970s'),
 'CM07-0228': (2010, 2019, 'Coal Hill School, 10 Downing Street, 2010s'),
 'V2-ELEVEN-0421': (1950, 1959, 'Watchcombe, September 1950s'),
}
beats = {}
for f in glob.glob('data/doctor_*.json'): 
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, (lo, hi, st) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = 'Research batch 2e (The Dude, 21 Dec 2026: ranges from a valid source raise confidence): Tardis Wiki and TARDIS.wiki both give the setting "%s"; entered as the range %d to %d, plotted at the midpoint' % (st, lo, hi)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', '%d to %d (midpoint)' % (lo, hi)), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: two wikis'),
            ('v2.dateSource', 'Tardis Wiki and TARDIS.wiki setting "%s"; a decade or part decade, entered as a range' % st), ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    fl = b.get('flags') or []
    if WEAK & set(fl): vals.append(('flags', [x for x in fl if x not in WEAK]))
    for f, val in vals: rows.append([bid, f, json.dumps(val), why])
    led.append([b['title'], bid, 'date', before, '%s (range %d to %d)' % (st, lo, hi), 'Tardis Wiki + TARDIS.wiki (both checked)', 'applied in research batch 2e (PR 120)'])
for bid, title, note in [('row162', 'The Ministry of Death', 'Tardis Wiki gives England, 1970s; TARDIS.wiki gives London, 20th century plus a 1973 worldbuilding date (not a stated setting)'),
                         ('row163', 'The Inhuman Empire', 'Tardis Wiki gives England, 1970s; TARDIS.wiki gives London, 20th century'),
                         ('row224', 'Chronomancer', 'Sheffield, 2000s on both wikis, but TARDIS.wiki also lists the 26th century (2569): a multi-setting story, candidate for a split')]:
    b = beats[bid]; led.append([title, bid, 'date', '%s %s (interpolated)' % (b['year'], b['yearLabel']), note, 'Tardis Wiki + TARDIS.wiki (both checked)', 'held: wikis differ or story has more than one setting'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R) | {'row162', 'row163', 'row224'}
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
