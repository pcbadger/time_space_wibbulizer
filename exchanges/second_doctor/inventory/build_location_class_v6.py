"""v6 = v5 + row561 publisher-supported TARDIS arrival proposal (Chas 7635655803) + explicit coordinate_class. v5 untouched. Research only."""
import csv
r = list(csv.DictReader(open('location_class_v5.csv', encoding='utf-8')))
for x in r:
    if x['source_id'] == 'row561': x['transport_disposition'] = 'TARDIS arrival (publisher-supported proposal, Big Finish boxset page 1329; not verified; other entries not inferred)'
    c = x['location_class']
    x['coordinate_class'] = 'not_applicable_tardis_internal' if c == 'tardis_internal' else 'not_applicable_vortex' if c == 'extra_dimensional_or_vortex' else 'unknown_no_coordinates_invented'
w = csv.DictWriter(open('location_class_v6.csv', 'w', encoding='utf-8', newline=''), fieldnames=list(r[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(r)
print(len(r))
