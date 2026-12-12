"""Derive participation_classification_v2.csv from v1. All v1 columns are kept as raw; new fields are effective/derived."""
import csv, collections
V1 = list(csv.DictReader(open('participation_classification_v1.csv', encoding='utf-8')))
L = {r['source_id']: r for r in csv.DictReader(open('consolidated_ledger_v1.csv', encoding='utf-8-sig'))}
REJECT = {  # Chas gate 4 readback 7627066608: false title collisions
 'CM03-0035': ('unresolved', 'listing level', 'fuzzy pointer TV 48 rejected (false title collision); listing-level only'),
 'CM03-0040': ('unresolved', 'listing level', 'fuzzy pointer TV 45 rejected (false title collision); listing-level only'),
 'row20': ('physical_provisional', 'individual visit (publisher synopsis, audio_presence_evidence_v2_1 row 2)', 'fuzzy pointer COM-2-TVC21 rejected (comic is a different story); publisher evidence recovered: Cape Wrath with the Brigadier, Jupiter fleet a mention only'),
 'row1596': ('physical_provisional', 'listing level plus publisher page naming Doctor, Zoe and Jamie at the Thames dome (location evidence only)', 'fuzzy pointer TV 45 (The Invasion) rejected; independent Short Trips story; Festival of Britain 1951 is secondary and reviewed separately'),
}
HOLD_PTR = {'P31-0917': 'held pending edition identity: The Eight Doctors of Christmas versus The Eight Doctors (MD-2-EDA01)'}
VARIANT = {'P31-0047': 'Word versus World of Asiries', 'CM01-0040': 'Extortioner versus Extortioners', 'CM01-0056': 'Exterminator versus Exterminators', 'CM01-0062': 'Father versus Father of Time'}
SCOPE = {
 'CM01-0129': ('physical_provisional', 'identity-level via shared story (EI-01 with P55-0003); no participation evidence beyond the listing'),
 'P55-0003': ('physical_provisional', 'identity-level via shared story (EI-01 with CM01-0129); first-pass notes'),
 'row1627': ('physical_provisional', 'synopsis-level (publisher and fan page read; multi_doctor_synopsis_evidence_v1)'),
 'P31-0442': ('unresolved', 'first-pass notes only (title verification, not participation)'),
}
out = []
for r in V1:
    i = r['source_id']; n = dict(r)
    ptr = r['beat_pointer']; fuzzy = L[i]['raw_match_status'] == 'fuzzy'
    n['raw_beat_pointer_v1'] = ptr
    n['pointer_status'] = ''; n['candidate_beat_pointer'] = ''
    cls, scope, hold = r['participation_class'], r['evidence_scope'], r['hold_reason']
    if ptr and not fuzzy:
        n['effective_beat_pointer'] = ptr; n['pointer_status'] = 'exact title match'
    else:
        n['effective_beat_pointer'] = ''
    if i in REJECT:
        cls, scope, hold = REJECT[i]; n['pointer_status'] = 'rejected (false title collision)'
    elif i in HOLD_PTR:
        cls, hold = 'unresolved', HOLD_PTR[i]; n['pointer_status'] = 'held pending edition identity'; n['candidate_beat_pointer'] = ptr
        scope = 'title match (fuzzy), held'
    elif i in VARIANT:
        hold = 'plausible title variant (' + VARIANT[i] + '), not independently established'; n['pointer_status'] = 'title variant, unverified'; n['candidate_beat_pointer'] = ptr
        scope = 'title match (fuzzy), unverified'
    if i in SCOPE:
        cls, scope = SCOPE[i]
    n['participation_class_v2'] = ('existing_beat_title_match' if cls == 'physical_existing_beat' and not fuzzy else
                                   'existing_beat_title_variant_unverified' if cls == 'physical_existing_beat' else cls)
    n['evidence_scope_v2'] = scope; n['hold_reason_v2'] = hold
    n['participation_verified'] = 'no: title match to an existing beat, no independent ledger evidence' if n['participation_class_v2'].startswith('existing_beat') else \
        ('yes: individual-visit publisher or page evidence (medium)' if scope.startswith('individual visit') else 'no')
    out.append(n)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
assert {o['source_id'] for o in out} == set(L)
def w(name, rows):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
w('participation_classification_v2.csv', out)
cnt = collections.Counter((o['media'], o['participation_class_v2']) for o in out)
w('participation_counts_v2.csv', [dict(media=m, participation_class_v2=c, count=n) for (m, c), n in sorted(cnt.items())])
HIGH = ('variant_divergent', 'regression_nonphysical')
v1hi = {r['source_id'] for r in csv.DictReader(open('participation_high_risk_held_v1.csv', encoding='utf-8'))}
hi = [o for o in out if o['source_id'] in v1hi or o['participation_class_v2'] in HIGH or o['pointer_status'].startswith(('rejected', 'held', 'title variant')) or
      any(k in o['hold_reason_v2'] for k in ('owner', 'identity')) or o['evidence_scope_v2'].startswith(('first-pass', 'identity-level')) or 'unsupported' in o['hold_reason_v2']]
w('participation_high_risk_held_v2.csv', hi)
# listing-only unresolved batches
lo = [o for o in out if o['participation_class_v2'] == 'unresolved' and o['evidence_scope_v2'] == 'listing level']
order = {'audio': 'A', 'comics': 'B', 'prose': 'C', 'games': 'D'}
bat = []
k = collections.Counter()
for o in sorted(lo, key=lambda o: (order[o['media']], o['source_id'])):
    k[o['media']] += 1
    bat.append(dict(batch=f"{order[o['media']]}{(k[o['media']] - 1) // 12 + 1}", media=o['media'], source_id=o['source_id'], story_title=o['story_title'], machine_disposition=o['machine_disposition'], state='open'))
w('listing_only_batches_v1.csv', bat)
print(collections.Counter(o['participation_class_v2'] for o in out)); print(len(hi), len(lo), collections.Counter(b['batch'] for b in bat))
print(collections.Counter(o['pointer_status'] for o in out))
