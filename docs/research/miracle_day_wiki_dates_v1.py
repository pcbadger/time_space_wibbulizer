"""Torchwood: Miracle Day moved to the wiki dates (The Dude, 21 Dec 2026 20:38, answering whether the series should start in March 2011 or keep the 16 Dec ruling: "use wiki dates").
Supersedes the 16 Dec ruling that spaced the ten episodes two years after Children of Earth (tests/test_spinoff_placement.py is updated).
Wiki settings (Tardis Wiki dump infobox; TARDIS.wiki checked for The New World, Dead of Night and the 2l episodes): The New World "Jacksonville, rural Wales and Langley, 18-21 March 2011"; Rendition "A flight between Heathrow and Dulles, 22 March 2011";
the other eight episodes give only "2011". The New World is entered as the days 18 to 21 March (midpoint 2011.215, day precision); Rendition 22 March 2011 (2011.219). Episodes three to ten give a year only, so they keep series order inside 2011 and are spaced
after Rendition (2011.24 to 2011.3625, plotting positions). Immortal Sins (1927, 1928 and 2011) stays interpolated for the same reason as before (more than one setting year); its position is only respaced.
Locations stay "United States" (unchanged). Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
beats = {}
for f in glob.glob('data/*.json'):
    d = json.load(open(f)); d = d.get('beats', []) if isinstance(d, dict) else d
    for b in d:
        if isinstance(b, dict) and 'id' in b: beats.setdefault(b['id'], b)
E_ = {  # id: (year, label, confidence, status, precision, source text)
 'V2-TORCHW-0069': (2011.215, '18 to 21 March 2011 CE (Tardis Wiki and TARDIS.wiki setting; midpoint)', 'medium', 'researched: two wikis', 'day', 'Tardis Wiki and TARDIS.wiki setting "Jacksonville, rural Wales and Langley, 18-21 March 2011" (one source family); entered as the days 18 to 21 March, plotted at the midpoint'),
 'V2-TORCHW-0070': (2011.219, '22 March 2011 CE (Tardis Wiki setting)', 'medium', 'researched: one wiki page', 'day', 'Tardis Wiki setting "A flight between Heathrow and Dulles, 22 March 2011" (one wiki checked)'),
 'V2-TORCHW-0071': (0.24, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Washington DC, Atlanta and Cardiff, 2011"'),
 'V2-TORCHW-0072': (0.2575, '2011 CE (TARDIS.wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'TARDIS.wiki setting "Washington DC, Los Angeles and Cardiff, 2011" (the Tardis Wiki page is not in the dump; one wiki checked)'),
 'V2-TORCHW-0073': (0.275, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Cowbridge and San Pedro Overflow Camps, 2011"'),
 'V2-TORCHW-0074': (0.2925, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Los Angeles, Cowbridge and San Pedro Overflow Camps, 2011"'),
 'V2-TORCHW-0075': (0.31, None, None, None, None, None),
 'V2-TORCHW-0076': (0.3275, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Swansea, Colasanto Residence and Langley, 2011"'),
 'V2-TORCHW-0077': (0.345, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Wales, Scotland, CIA Headquarters, Shanghai, Buenos Aires, 2011"'),
 'V2-TORCHW-0078': (0.3625, '2011 CE (Tardis Wiki setting; position inside the year is series order)', 'medium', 'researched: one wiki page', 'year', 'Tardis Wiki setting "Shanghai, Buenos Aires, Swansea, Los Angeles and Langley, 2011"'),
}
why = 'Miracle Day on the wiki dates (The Dude, 21 Dec 2026 20:38: "use wiki dates"), replacing the 16 Dec ruling that placed the series two years after Children of Earth'
rows, led = [], []
for bid, (y, label, conf, st, prec, src) in E_.items():
    b = beats[bid]; before = '%s %s (%s)' % (b['year'], b['yearLabel'], b['v2'].get('dateStatus'))
    y = round(2011 + y, 4) if y < 1 else y
    vals = [('year', y)]
    if label is None:   # Immortal Sins: only the position moves; label says why
        vals.append(('yearLabel', '~%.2f (PLACED: Miracle Day episode 7 of 10; plotting proxy: the story has 1927, 1928 and 2011 settings, so no single year is entered)' % y))
    else:
        vals += [('yearLabel', label), ('dateConfidence', conf), ('v2.dateStatus', st), ('v2.dateSource', src + '; replaces the 16 Dec placement (The Dude 21 Dec 2026)'), ('v2.datePrecision', prec), ('v2.dateBeforeCorrection', before)]
    if label is None: vals.append(('v2.dateSource', 'Plotting position only (series order after Rendition, inside March to May 2011): the Tardis Wiki setting lists New York 1927 and 1928 and Swansea Bay and Los Angeles 2011, so no single story date is entered; the earlier 16 Dec ruling (two years after Children of Earth) is superseded by The Dude, 21 Dec 2026 20:38'))
    for f, val in vals: rows.append([bid, f, json.dumps(val) if isinstance(val, str) else val, why])
    led.append([b['title'], bid, 'date', before, src or 'Tardis Wiki setting has 1927, 1928 and 2011 (multi-year); position respaced only', 'Tardis Wiki dump; TARDIS.wiki checked for episodes 1, 3 and the earlier 2l batch', 'applied: Miracle Day on the wiki dates (The Dude, 21 Dec 2026)'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(E_)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date' and r[6].startswith('held'))]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(E_), 'beats,', len(rows), 'correction rows')
