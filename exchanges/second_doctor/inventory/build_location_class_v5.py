"""Location pass v5 = v4 + (1) effective_evidence_scope relabelled for CM03-0042 and CM03-0025 (Chas proposals; listing scope in raw column kept, effective scope secondary narrative synopsis); (2) explicit per-key transport_disposition: 'TARDIS (secondary proposal, not verified)' only where a Chas proposal states it (Chas copy files), otherwise 'unknown (legitimate; nothing established)'. tardis_internal and vortex rows say so. No coordinates; no inferred transport. Research only. v4 untouched."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V4 = rd('location_class_v4.csv')
TP = {}
for f in ('chas_gate6_location_delta_v1_copy.csv', 'chas_gate6_comics_readback_v2_copy.csv'):
    for r in rd(f):
        t = r.get('transport_proposal', '') or r.get('transport', '')
        if t: TP[r['source_id']] = t
out = []
for r in V4:
    r = dict(r); i = r['source_id']
    r['effective_evidence_scope'] = 'secondary narrative synopsis (Chas proposal)' if i in ('CM03-0042', 'CM03-0025') else r['evidence_scope']
    r['raw_evidence_scope'] = r['evidence_scope']
    if i in TP: r['transport_disposition'] = '%s (secondary proposal, not verified)' % TP[i]
    elif r['location_class'] == 'tardis_internal': r['transport_disposition'] = 'not applicable: TARDIS-internal strand'
    elif r['location_class'] == 'extra_dimensional_or_vortex': r['transport_disposition'] = 'unknown (vortex or extra-dimensional setting; no inference)'
    else: r['transport_disposition'] = 'unknown (legitimate; nothing established)'
    out.append(r)
with open('location_class_v5.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(collections.Counter(o['transport_disposition'] for o in out))
