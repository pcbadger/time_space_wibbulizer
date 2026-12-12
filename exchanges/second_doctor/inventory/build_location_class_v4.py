"""Location pass v4 = v3 + (a) Chas comics gate 6 file (chas_gate6_comics_readback_v2_copy.csv, commit 7dbe4a9): only proposals with a stated place or an unnamed world are applied; setting_candidate and multi_scene_hold rows keep unknown visit with the candidate in a separate column; (b) my audio research (location_research_audio_v1.csv) for keys in the 168. v3 untouched. No coordinates, no inferred transport. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V3 = rd('location_class_v3.csv'); CH = {r['source_id']: r for r in rd('chas_gate6_comics_readback_v2_copy.csv')}
AU = {r['source_id']: r for r in rd('location_research_audio_v1.csv')}
MAP = {'unnamed_world': 'space_or_planet_unnamed', 'earth_region': 'stated_place', 'earth_city': 'stated_place', 'stated_place': 'stated_place'}
out = []; cnt = collections.Counter()
for r in V3:
    r = dict(r); i = r['source_id']; r['candidate_setting_not_applied'] = ''; r['transport_proposal_secondary'] = ''
    if i in CH and r['location_class'] == 'unknown_not_established':
        c = CH[i]; pc = c['proposed_location_class']
        if pc in MAP:
            r.update(location=c['proposed_location'], location_class=MAP[pc], location_basis='Chas gate 6 comics proposal (secondary source; research only)',
                     evidence_scope='narrative synopsis or review (secondary), not primary comic text', source_url=c['source_url'],
                     note='Chas: ' + c['scope_and_hold'] + ' | transport kept as separate secondary proposal; not a verified visit'); r['transport_proposal_secondary'] = c['transport_proposal']; cnt['comics_applied'] += 1
        elif pc:
            r['candidate_setting_not_applied'] = c['proposed_location'] + ' (' + pc + ')'; r['note'] = 'visit location still unknown: ' + c['scope_and_hold']; r['source_url'] = c['source_url']; cnt['comics_candidate_only'] += 1
        else:
            r['note'] += ' | Chas: ' + c['scope_and_hold']; cnt['comics_held'] += 1
    if i in AU and r['location_class'] == 'unknown_not_established':
        a = AU[i]
        r.update(location=a['location'], location_class=a['location_class'], location_basis='audio research v1 (publisher or wiki story page)', evidence_scope=a['evidence_scope'], source_url=a['source_url'],
                 note='audio location research; scene-level not checked; ' + a['caveats'][:200]); cnt['audio_applied'] += 1
    out.append(r)
with open('location_class_v4.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(len(out), dict(cnt), collections.Counter(o['location_class'] for o in out))
