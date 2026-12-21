"""The Tourist (V2-FUGITI-0016, Short story, Adventures in Lockdown): The Dude, 21 Dec 2026 18:55: "The Tourist, 13th doctor short story, Gloucester 2019,
no companions or monsters appear". Date 2019 (year only), location Gloucester, England, companions none (Solo), no monster tags (none exist).
NOT changed here: the beat still sits under the "Fugitive Doctor" label in doctor_13.json although The Dude says it is a Thirteenth Doctor story; the Doctor label
comes from the master order, so it is flagged to Chas and The Dude rather than edited by a correction row. Gazetteer has no Gloucester: y 3.38 is interpolated by latitude
between Bristol (3.32, 51.45N) and Birmingham (3.48, 52.48N), Gloucester being 51.86N, the gazetteer's own rule for England. Run from a repo worktree before a build."""
import csv, json
D = 'docs/eyespider_combined_list/'
H = 'V2-FUGITI-0016'
why = 'The Dude, 21 Dec 2026 18:55 (stated): "The Tourist, 13th doctor short story, Gloucester 2019, no companions or monsters appear"; replaces an interpolated date and the typical Vortex placement; not scene-checked'
b = {x['id']: x for x in json.load(open('data/doctor_13.json'))['beats']}[H]
assert b['v2']['dateStatus'] == 'interpolated'
vals = [('year', 2019.0), ('yearLabel', '2019 CE (The Dude, stated)'), ('dateConfidence', 'high'), ('v2.dateStatus', 'ruling'),
        ('v2.dateSource', 'The Dude, 21 Dec 2026 18:55 (stated: Gloucester, 2019); replaces an interpolated date'), ('v2.datePrecision', 'year'),
        ('v2.dateBeforeCorrection', '%s %s (interpolated)' % (b['year'], b['yearLabel'])),
        ('location', 'Gloucester, England'), ('y', 3.38), ('locationConfidence', 'sourced'), ('v2.locationStatus', 'sourced'),
        ('v2.locationSource', 'The Dude, 21 Dec 2026 18:55 (stated: Gloucester); y by latitude between Bristol and Birmingham (gazetteer rule for England)'),
        ('companions', 'Solo')]
rows = [[H, f, json.dumps(v) if isinstance(v, str) else v, why] for f, v in vals]
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
led = [[b['title'], H, 'date', '%s %s (interpolated)' % (b['year'], b['yearLabel']), 'The Dude: Gloucester, 2019, Thirteenth Doctor short story, no companions or monsters', 'The Dude (stated); neither wiki checked', 'applied (The Dude, 21 Dec 2026)']]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(rows), 'correction rows')
