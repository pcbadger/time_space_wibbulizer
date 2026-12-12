"""v9 = v8 + location_inference_v2.csv: (a) settings already stated in the repo's own listing synopses (audio and comics listing batches) that v3 to v8 had not carried into the location class; (b) a name cue column (do character or place names read human or alien; The Dude 22:09). Rows marked applied=no are recorded in candidate_setting_not_applied only. Labelled INFERRED or LISTING-DERIVED, not verified, no coordinates, transport unknown. v8 untouched."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V8 = rd('location_class_v8.csv'); INF = {r['source_id']: r for r in rd('location_inference_v2.csv')}
out = []; cnt = collections.Counter()
for r in V8:
    r = dict(r); i = r['source_id']; r['name_cue'] = ''
    if i in INF and r['location_class'] == 'unknown_not_established':
        x = INF[i]; r['name_cue'] = x['name_cue']
        if x['applied'] == 'yes':
            r.update(location=x['location'], location_class=x['location_class'], location_basis='LISTING-DERIVED or INFERRED (The Dude 22:09): ' + x['basis'], inference_confidence=x['confidence'],
                     note='from the repo listing synopsis, not a fresh story page; not verified; no coordinates; transport unknown; carried holds still apply', evidence_scope='listing synopsis (secondary), not verified'); cnt['applied'] += 1
        else:
            r['candidate_setting_not_applied'] = x['location'] + ' (' + x['applied'] + ')'; cnt['candidate'] += 1
    out.append(r)
with open('location_class_v9.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(dict(cnt), collections.Counter(o['location_class'] for o in out))
