"""Cast draft v4 = v3 + Chas readback 7641009198 (v3 untouched). Research only; nothing verified; cast_list.csv untouched.
story_cast renamed raw_candidate_cast (never effective). beat_exceptions split into structured columns beat_scope, beat_effective_cast (blank when held),
beat_disposition, frame_visit_hold. Publisher URLs added to rows 468, 577, 578, 501. Echoes of Grey later frame: effective cast blank, disposition hold."""
import csv, collections
V3 = list(csv.DictReader(open('cast_draft_v3.csv', encoding='utf-8')))
CHK = {r['source_id']: r for r in csv.DictReader(open('cast_publisher_check_v4.csv', encoding='utf-8'))}
URL = {i: CHK[i]['publisher_url'] for i in ('row468', 'row577', 'row578', 'row501')}
FV = {'row468': 'frame/visit hold: nightmares and mind control; Jamie window bearing only, not carried'}
out = []
for r in V3:
    i = r['source_id']; d = dict(r)
    d['raw_candidate_cast'] = d.pop('story_cast')
    scope = eff = disp = ''
    if r['beat_exceptions']:
        scope, eff, reason = r['beat_exceptions'].split('|')
        if eff.startswith('unknown'): eff = ''; disp = 'hold: frame not a shared scene; effective cast blank'
        else: disp = 'effective cast for scope as stated; ' + reason
    d.pop('beat_exceptions')
    d['beat_scope'] = scope; d['beat_effective_cast'] = eff; d['beat_disposition'] = disp
    d['frame_visit_hold'] = FV.get(i, 'frame hold (later narration)' if i == 'row501' else '')
    if i in URL and not d['evidence_url']: d['evidence_url'] = URL[i]
    out.append(d)
with open('cast_draft_v4.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(dict(collections.Counter(o['cast_status'] for o in out)), sum(1 for o in out if o['beat_scope']), 'scoped rows')
