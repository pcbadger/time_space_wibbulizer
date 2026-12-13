"""v9: v8 with ldr_ columns refreshed from location_date_research_v1 after the URL refetch (v8 kept as read back by Chas). Never overwrites eff_ values, classes or holds.
A failed search is not a negative: rows with prior repo evidence say so. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V7 = rd('participation_classification_v8.csv'); L = {r['source_id']: r for r in rd('location_date_research_v1.csv')}
assert len(L) == 65 and set(L) <= {r['source_id'] for r in V7}
out = []
for r in V7:
    n = dict(r); l = L.get(r['source_id'])
    for k in ('presence', 'location', 'location_kind', 'date_text', 'date_kind', 'date_basis', 'companions_stated', 'source_url', 'evidence_scope', 'caveats'):
        src = {'presence': 'second_doctor_presence'}.get(k, k)
        n['ldr_' + k] = l[src] if l else ''
    n['ldr_status'] = 'research overlay (location_date_research_v1); not a verified beat; eff_ values, class and holds unchanged' if l else ''
    n['ldr_conflict_with_eff'] = ''
    if l and r.get('eff_location') and l['location'] and l['location'].lower() not in r['eff_location'].lower() and r['eff_location'].lower() not in l['location'].lower():
        n['ldr_conflict_with_eff'] = 'eff_location differs from research location: both kept, adjudicate'
    out.append(n)
assert len(out) == 296 and all(a['participation_class_v5'] == b['participation_class_v5'] for a, b in zip(V7, out))
assert all(a.get('eff_location') == b.get('eff_location') for a, b in zip(V7, out))
with open('participation_classification_v9.csv', 'w', encoding='utf-8', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(out)
print(sum(1 for o in out if o['ldr_status']), 'rows with overlay;', sum(1 for o in out if o['ldr_conflict_with_eff']), 'conflicts;', sum(1 for o in out if o['ldr_location']), 'with research location')
for o in out:
    if o['ldr_conflict_with_eff']: print(o['source_id'], '|', o['eff_location'], '|', o['ldr_location'])
