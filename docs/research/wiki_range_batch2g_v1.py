"""Research batch 2g (21 Dec 2026): Android Invasion (circa 1980), Dream Devils (early 1920s, entered as 1920 to 1924) and There's Something About Mary (1997-2007, two beats). Doctor and medium checked first: the wiki page's Doctor includes the beat's Doctor and the medium matches.
Both wikis checked (Tardis Wiki dump, TARDIS.wiki fetched 21 Dec 2026); same setting on both, one source family, so status is "researched: one wiki page" (medium). Range convention: "early 1920s" = 1920 to 1924 (the mirror of "late 1970s" = 1975 to 1979).
Held, a decision for The Dude: about 25 Third Doctor beats whose wiki setting is the generic "1970s". Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
R = {  # id: (from, to, wiki setting)
 'V2-THIRDD-0362': (1920, 1924, 'Lancashire, early 1920s'),
 'P31-1080': (1997, 2007, '1997-2007'),
 'P31-1080/r327Fift': (1997, 2007, '1997-2007'),
}
beats = {}
for f in glob.glob('data/doctor_*.json'): 
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, (lo, hi, st) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = 'Research batch 2g (The Dude, 21 Dec 2026: ranges from a valid source raise confidence): Tardis Wiki and TARDIS.wiki give the same setting "%s"; entered as the range %d to %d, plotted at the midpoint' % (st, lo, hi)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', '%d to %d (midpoint)' % (lo, hi)), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: one wiki page'),
            ('v2.dateSource', 'Tardis Wiki setting "%s" (TARDIS.wiki agrees; one source family); entered as a range' % st), ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    fl = b.get('flags') or []
    if WEAK & set(fl): vals.append(('flags', [x for x in fl if x not in WEAK]))
    for f, val in vals: rows.append([bid, f, json.dumps(val), why])
    led.append([b['title'], bid, 'date', before, '%s (range %d to %d)' % (st, lo, hi), 'Tardis Wiki + TARDIS.wiki (both checked)', 'applied in research batch 2g'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
