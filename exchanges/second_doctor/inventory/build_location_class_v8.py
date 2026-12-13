"""v8 = v7 + location_inference_v1.csv (The Dude 22:07: infer locations from titles or plot where reasonable). Each inferred row is labelled inferred (carried hold or title only), with confidence; not verified, not a visit; no coordinates; no transport inferred. v7 untouched. Rows with no defensible inference stay unknown_not_established."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V7 = rd('location_class_v7.csv'); INF = {r['source_id']: r for r in rd('location_inference_v1.csv')}
out = []; n = 0
for r in V7:
    r = dict(r); i = r['source_id']; r['inference_confidence'] = ''
    if i in INF and r['location_class'] == 'unknown_not_established':
        x = INF[i]
        r.update(location=x['inferred_location'], location_class=x['location_class'], location_basis='INFERRED (The Dude 22:07): ' + x['inference_basis'], inference_confidence=x['confidence'],
                 note='inferred, not read from a story page; not verified; no coordinates; transport unknown', evidence_scope='inference from title or carried hold only'); n += 1
    out.append(r)
with open('location_class_v8.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(n, collections.Counter(o['location_class'] for o in out), collections.Counter(o['inference_confidence'] for o in out))
