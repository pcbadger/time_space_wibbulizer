"""Research batch 2b (21 Dec 2026): the 20 beats whose Tardis Wiki infobox gives a single clear year but whose date was interpolated by The Dude's 16 Dec rulings
(present-day interpolation, spin-off bearings). The Dude, 21 Dec 2026 07:55: "our interpolated values are lower credibility than the story text, wikis or ahistory, or big finish pages".
So the wiki year replaces the interpolated value. When our year already falls inside the wiki year the fractional position is kept (it orders beats inside a year); otherwise the wiki year is used.
Later correction rows override earlier ones for the same beat and field. Run from a repo worktree."""
import csv, json, glob, math
D = 'docs/eyespider_combined_list/'
B = {  # id: (wiki year, year label, precision, wiki setting, extra: exact year to use or None)
 'V2-THIRDD-0311': (1972, 'July 1972 CE', 'month', 'Haylock-on-Sea, England, July 1972', 1972.54),
 'V2-FOURTH-0152': (1976, '1976 CE', 'year', 'London, 1976', None),
 'row1710': (1982, '1982 CE', 'year', 'London, "1982"', None),
 'row917': (1984, '1984 CE', 'year', 'Earth, 1984', None),
 'row1718': (1941, '1941 CE', 'year', 'London, 1941', None),
 'CM07-0005': (2006, '2006 CE', 'year', 'London, 2006', None),
 'CM15-0004': (2008, '2008 CE', 'year', 'London, 2008', None),
 'row1027': (2011, '2011 CE', 'year', 'London, 2011', None),
 'CM15-0006': (2008, '2008 CE', 'year', 'Scunthorpe, England, 2008', None),
 'row1677': (2009, '2009 CE', 'year', 'London, 2009', None),
 'P31-0719': (2009, '2009 CE', 'year', 'London, 2009', None),
 'V2-TENTHD-0446': (2010, '2010 CE', 'year', 'England, 2010', None),
 'CM07-0044': (2010, '2010 CE', 'year', 'Earth 2010', None),
 'CM07-0068': (2011, '2011 CE', 'year', 'London, 2011', None),
 'CM07-0074': (2011, '2011 CE', 'year', 'Earth 2011', None),
 'CM07-0180': (2013, '2013 CE', 'year', 'London, 2013', None),
}
def main():
    beats = {}
    for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
        for b in json.load(open(f))['beats']: beats[b['id']] = b
    rows, led = [], []
    for bid, (wy, label, prec, setting, exact) in B.items():
        b = beats[bid]; v = b['v2']
        assert v.get('dateStatus') == 'interpolated', bid
        why = 'Research batch 2b (The Dude, 21 Dec 2026: our interpolated values are lower credibility than the story text, wikis, AHistory or Big Finish pages): Tardis Wiki infobox setting "%s", story-level, single setting; replaces the interpolated date set by the 16 Dec rulings' % setting
        before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
        keep = math.floor(float(b['year'])) == wy
        vals = []
        if exact is not None: vals.append(('year', exact))
        elif not keep: vals.append(('year', wy))
        vals += [('yearLabel', '%s (Tardis Wiki infobox setting: %s; story-level)' % (label, setting)), ('dateConfidence', 'medium'), ('v2.dateStatus', 'researched: one wiki page'),
                 ('v2.dateSource', 'Tardis Wiki infobox setting "%s" (single setting, one explicit year); replaces an interpolated date (The Dude 21 Dec 2026)' % setting), ('v2.datePrecision', prec), ('v2.dateBeforeCorrection', before)]
        for fld, val in vals: rows.append([bid, fld, json.dumps(val) if isinstance(val, str) else val, why])
        led.append([b['title'], bid, 'date', before, 'Tardis Wiki infobox setting: %s' % setting, 'Tardis Wiki infobox; one source, interpolated date overridden (The Dude 21 Dec 2026)', 'applied in research batch 2b (PR 118)'])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    # the ledger rows for these beats said "held: date set by an owner ruling"; replace them
    p = 'docs/research/story_evidence_ledger_v1.csv'
    with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
    ids = set(B)
    old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[6].startswith('held: date set by an owner ruling'))]
    with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
    print(len(B), 'beats,', len(rows), 'correction rows')
if __name__ == '__main__': main()
