"""v11 = v10 + The Dude (22:16, direct): the candidate settings seem reasonable and the Multivarium is another dimension. Every candidate_setting_not_applied row is now applied as INFERRED (owner-accepted candidate), unverified; participation holds stay as holds (P31-0952 Doctor absent in synopsis, P31-0464 dreamlike or Seeds of Death overlap, row1549 and CM03-0055 multi-scene, row49 per-incarnation); multi-scene rows carry no single coordinate. No coordinates; transport unknown. v10 untouched."""
import csv, collections
r = list(csv.DictReader(open('location_class_v10.csv', encoding='utf-8')))
CLS = {'P31-0464': ('Multivarium (another dimension)', 'extra_dimensional_or_vortex'), 'P31-0952': ('the TARDIS in the time vortex', 'extra_dimensional_or_vortex'),
       'P31-0872': ('Texas', 'stated_place'), 'CM03-0035': ('the planet Neon', 'stated_place'), 'CM03-0039': ('Earth', 'stated_place'),
       'CM03-0055': ('Arizona desert and London (multi-scene; no single place)', 'stated_place'), 'row49': ('Lewgate Docks and a city morgue in the North of England', 'stated_place'),
       'row1549': ('USA 2 Oct 1959 and Planet 801 in the 28th century (two settings; no single place)', 'stated_place')}
n = 0
for x in r:
    i = x['source_id']
    if i in CLS and x['location_class'] == 'unknown_not_established':
        loc, c = CLS[i]
        x.update(location=loc, location_class=c, location_basis='INFERRED, candidate accepted by The Dude (22:16): ' + x['candidate_setting_not_applied'], inference_confidence='candidate accepted (owner)',
                 note='candidate setting accepted; not verified; participation or multi-scene hold still applies; no coordinates; transport unknown', evidence_scope='tag, synopsis or listing (secondary), not verified', candidate_setting_not_applied=''); n += 1
w = csv.DictWriter(open('location_class_v11.csv', 'w', encoding='utf-8', newline=''), fieldnames=list(r[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(r)
print(n, collections.Counter(x['location_class'] for x in r))
