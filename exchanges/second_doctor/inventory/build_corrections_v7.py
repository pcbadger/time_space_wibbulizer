"""v7: v6 + Chas's scoping corrections (comment 7631043643). Raw v6 retained. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V6 = rd('participation_classification_v6.csv')
FIX = {
 'CM35-0015': dict(eff_effective_scene_cast='', eff_cast_status='Cyberfactory scene cast unknown', cohort='London 1953 synopsis (conflicting, kept separate): Second Doctor and Jamie; not inherited by the Cyberfactory scene'),
 'P31-0569': dict(eff_effective_scene_cast='', eff_cast_status='spaceship scene cast not established', cohort='wiki cohort evidence (not scene cast): Second Doctor, Jamie, Zoe featured'),
 'CM05-0006': dict(eff_effective_scene_cast='', eff_cast_status='not established for the owner-relayed alien world / 5629 setting', cohort='publisher cast (story and Denossus context only): Second Doctor, Jamie, Zoe; scoped to Denossus arrival, not to the owner-relayed setting'),
 'P31-0442': dict(eff_effective_scene_cast='First, Second, Third, Fifth and Sixth Doctors (Peri is Fifth Doctor crew)', eff_cast_status='Second Doctor crew unknown', cohort='Peri: Fifth Doctor companion, not Second Doctor crew'),
}
out = []
for r in V6:
    n = dict(r); i = r['source_id']
    n['eff_cohort_or_conflicting_cast_evidence'] = ''
    if i in FIX:
        f = dict(FIX[i]); n['eff_cohort_or_conflicting_cast_evidence'] = f.pop('cohort')
        n.update(f)
    n['eff_overlay_scope'] = 'evidence overlay, not a verified beat; rows without overlay values retain their v5 holds (blank is not cleared)'
    out.append(n)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
assert all(a['participation_class_v5'] == b['participation_class_v5'] for a, b in zip(V6, out))
with open('participation_classification_v7.csv', 'w', encoding='utf-8', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(out)
print(collections.Counter(o['participation_class_v5'] for o in out))
for i in FIX: print(i, [o['eff_cast_status'] for o in out if o['source_id'] == i])
