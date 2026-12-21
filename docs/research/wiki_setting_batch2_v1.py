"""Research batch 2 (21 Dec 2026): interpolated dates replaced by the Tardis Wiki infobox setting where the story has ONE setting with ONE explicit year.
Rule (The Dude, 20 Dec 2026 22:58): our date interpolated -> one good source overrides it. Candidates came from a scan of the private wiki dump (single page of the same Doctor and medium,
one beat for the story, no scene label, no run-together or alternate settings, one distinct year, BC aware); place names that look like years (Q987, EC-141, Graveworld 909, Bode 215,
107 Baker Street) and multi-setting stories were removed by hand and are listed as held in story_evidence_ledger_v1.csv. Appends to beat_corrections_v1.csv and the ledger.
Run from a repo worktree after reading the data."""
import csv, json, glob, re
D = 'docs/eyespider_combined_list/'
# id: (year or None to keep our fraction, year label, precision, setting text)
B = {
 'V2-SECOND-0138': (2102, 'c. 2102 CE', 'approximate', 'Space station, circa 2102'),
 'P31-0560': (2561, 'c. 2561 CE', 'approximate', 'Beta Osiris, c. 2561'),
 'row895': (4949, 'c. 4949 CE', 'approximate', 'Strellin, c. 4949'),
 'row861': (-421, '421 BCE', 'year', 'Athens, 421 BC'),
 'V2-SEVENT-0501': (-1240, '1240 BCE', 'year', "Katarina's home village, Greece, 1240 BC"),
 'P31-0987': (1987.98, '24 December 1987 CE', 'day', "Illinois, 24 December 1987"),
 'CM30-0002': (2005, '2005 CE', 'year', 'Terileptil ship, 2005'),
 'CM07-0037': (-905, '905 BCE', 'year', 'Babylon, 905 BC'),
 'CM07-0124': (-500, 'c. 500 BCE', 'approximate', 'Mediterranean island, circa 500 BC'),
 'P31-0526': (-500, '500 BCE', 'year', 'Crotone, 500 BC'),

}
HELD_BY_RULING = {   # same wiki setting found, but the date was set by an owner ruling (The Dude, 16 Dec 2026): present-day interpolation or spin-off bearings; left alone, question for The Dude
 'V2-THIRDD-0311': 1972.54, 'V2-FOURTH-0152': 1976, 'row1710': 1982, 'row917': 1984, 'row1683': 1893, 'row1684': 1893, 'row1749': 1890, 'row1750': 1889, 'row1718': 1941, 'CM07-0005': 2006,
 'CM15-0004': 2008, 'row1027': 2011, 'CM15-0006': 2008, 'row1677': 2009, 'P31-0719': 2009, 'V2-TENTHD-0446': 2010, 'CM07-0044': 2010, 'CM07-0068': 2011, 'CM07-0074': 2011, 'CM07-0180': 2013}
HELD_OTHER = {   # excluded by hand: the setting text holds a place name that looks like a year, or several settings
 'row844': 'Q987 is a place', 'row404': '107 Baker Street is an address', 'row360': 'EC-141 is a code', 'CM01-0359': 'Graveworld 909 is a place', 'CM07-0242': 'Bode 215 is a place',
 'V2-THIRDD-0410': 'two settings: 1970s and 9 February 1855', 'V2-THIRDD-0414': 'two settings: 1970s and 1950', 'row497': 'post-7382, not a year', 'P31-0693': '21st century and 1693',
 'CM28-0032': '21st century and 5 November 1605', 'row1014': 'settings 2036 and 2006', 'CM10-0040': 'Birmingham 2017 and Zarma (undated)', 'row1052': 'Keelan ship and Kembel, 4500: check before applying'}
def main():
    beats = {}
    for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
        for b in json.load(open(f))['beats']: beats[b['id']] = b
    have = {(r[0], r[1]) for r in csv.reader(open(D + 'beat_corrections_v1.csv', newline='', encoding='utf-8'))}
    rows = []; led = []
    for bid, (yr, label, prec, setting) in B.items():
        b = beats[bid]; v = b['v2']
        assert v.get('dateStatus') == 'interpolated', bid
        why = 'Research batch 2 (The Dude, 21 Dec 2026: an interpolated date is overridden by one good source): Tardis Wiki infobox setting "%s", story-level, single setting' % setting
        before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
        vals = []
        if yr is not None and abs(float(b['year']) - yr) >= 1: vals.append(('year', yr))
        elif yr is not None and prec in ('month', 'day'): vals.append(('year', yr))
        vals += [('yearLabel', '%s (Tardis Wiki infobox setting: %s; story-level)' % (label, setting)), ('dateConfidence', 'researched, one wiki page'), ('v2.dateStatus', 'researched: one wiki page'),
                 ('v2.dateSource', 'Tardis Wiki infobox setting "%s" (single setting, one explicit year); replaces an interpolated date (The Dude 21 Dec 2026)' % setting), ('v2.datePrecision', prec), ('v2.dateBeforeCorrection', before)]
        for fld, val in vals:
            assert (bid, fld) not in have, (bid, fld)
            rows.append([bid, fld, json.dumps(val) if isinstance(val, str) else val, why])
        led.append([b['title'], bid, 'date', before, 'Tardis Wiki infobox setting: %s' % setting, 'Tardis Wiki infobox (private dump, revision unrecorded here); one source, interpolated date overridden', 'applied in research batch 2'])
    beats_ = beats
    for bid, y in HELD_BY_RULING.items():
        b = beats_[bid]; led.append([b['title'], bid, 'date', '%s %s' % (b['year'], b['yearLabel']), 'Tardis Wiki infobox setting gives %s' % y, 'Tardis Wiki infobox', 'held: date set by an owner ruling (The Dude, 16 Dec 2026, present-day interpolation or spin-off bearing); The Dude to say whether the wiki year overrides'])
    for bid, why in HELD_OTHER.items():
        b = beats_[bid]; led.append([b['title'], bid, 'date', '%s %s' % (b['year'], b['yearLabel']), 'Tardis Wiki infobox setting not usable: %s' % why, 'Tardis Wiki infobox', 'held: %s' % why])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    with open('docs/research/story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    print(len(B), 'beats,', len(rows), 'correction rows')
if __name__ == '__main__': main()
