"""v7 = v6 + Chas prose gate 6 overlay (chas_gate6_prose_v1_copy.csv, commit d39a65a). Applied (bounded, secondary): P31-0597 England coast; P31-0763 two unnamed counterpart worlds (multi-scene, ten years relative, no absolute year); P31-0854 Canterbury (5 June 1866 secondary date candidate noted only; not entered in the date disposition); P31-1766 Chameleon homeworld (London simulated, not a physical visit). Candidate only (visit stays unknown): P31-0872 Texas, P31-0464 Multivarium. P31-0952 and P31-0430, P31-0980 held. Participation flags for P31-0952 (Doctor absent in synopsis) and P31-0464 (dreamlike, possible Seeds of Death overlap) carried as holds, classification not changed (a recheck fetch was refused by the proxy; search-first needed). Transport TARDIS only where Chas states it (secondary, not verified). No coordinates. v6 untouched."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V6 = rd('location_class_v6.csv'); CH = {r['source_id']: r for r in rd('chas_gate6_prose_v1_copy.csv')}
CLS = {'earth_region': 'stated_place', 'earth_city': 'stated_place', 'unnamed_world': 'space_or_planet_unnamed', 'multi_scene_hold': 'space_or_planet_unnamed'}
out = []; cnt = collections.Counter()
for r in V6:
    r = dict(r); i = r['source_id']
    if i in CH and r['location_class'] == 'unknown_not_established':
        c = CH[i]; pc = c['proposal_class']
        if pc in CLS:
            r.update(location=c['proposed_location'], location_class=CLS[pc], location_basis='Chas gate 6 prose proposal (secondary source; research only)',
                     evidence_scope='narrative synopsis (secondary), not verified', effective_evidence_scope='secondary narrative synopsis (Chas proposal)', source_url=c['source_url'],
                     note='Chas: ' + c['scope_and_hold'] + ' | not a verified visit')
            if c['transport_proposal']: r['transport_disposition'] = c['transport_proposal'] + ' (secondary proposal, not verified)'
            cnt['applied'] += 1
        elif pc in ('setting_candidate', 'nonphysical_or_internal_hold', 'participation_hold'):
            r['candidate_setting_not_applied'] = c['proposed_location'] + ' (' + pc + ')'; r['note'] = 'visit location still unknown; participation flag carried: ' + c['scope_and_hold']; r['source_url'] = c['source_url']; cnt['candidate_only'] += 1
        else:
            r['note'] += ' | Chas: ' + c['scope_and_hold']; cnt['held'] += 1
    out.append(r)
with open('location_class_v7.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(dict(cnt), collections.Counter(o['location_class'] for o in out))
