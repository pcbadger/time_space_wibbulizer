"""Gate 8 substantive checks v1 (read-only; latest files: window v9, cast v5, location v17). Writes check_report_v3.csv. Research readiness only."""
import csv, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
W = R('personal_order_window_v9.csv'); C = R('cast_draft_v5.csv'); L = R('location_class_v17.csv'); DR = R('decisions_register.csv')
K = lambda t: [r['source_id'] for r in t]
out = []
def chk(n, ok, detail=''): out.append((n, 'PASS' if ok else 'FAIL', detail))
chk('168 unique keys in window v9, cast v5, location v17', all(len(set(K(t))) == 168 == len(t) for t in (W, C, L)))
chk('same key set across the three tables', set(K(W)) == set(K(C)) == set(K(L)))
chk('same key order window v9 vs cast v5', K(W) == K(C))
chk('every row order_exactness says window only, not exact', all(r['order_exactness'].startswith('window only') for r in W))
b6 = {r['source_id'] for r in W if r['season6b_flag'] == 'applied'}
chk('nine 6B keys', len(b6) == 9, ','.join(sorted(b6)))
chk('6B keys all in band F', all(r['band_v2'].startswith('F') for r in W if r['source_id'] in b6))
chk('no non-6B row in band F', not [r['source_id'] for r in W if r['band_v2'].startswith('F') and r['source_id'] not in b6])
chk('anthology not 6B and flagged', any(r['source_id'] == 'CM35-0015' and r['season6b_flag'] == 'not_applicable_anthology' for r in W))
chk('Dumb Waiter row570 in D, not 6B', any(r['source_id'] == 'row570' and r['cohort_code'] == 'D' for r in W))
chk('Farmer P31-0872 in D', any(r['source_id'] == 'P31-0872' and r['cohort_code'] == 'D' for r in W))
chk('row577 relative D candidate (v9)', any(r['source_id'] == 'row577' and r['cohort_code'] == 'D' for r in W))
chk('cast cohort_code agrees with window for every row (v9)', all({r['source_id']: r['cohort_code'] for r in W}[c['source_id']] == c['cohort_code'] for c in C), 'row577 changed in both')
solo = [c['source_id'] for c in C if 'Solo' in c['tracked_friends_carried']]
chk('Solo only P38-0001', solo == ['P38-0001'], str(solo))
chk('effective carry equals tracked_friends_carried', all(c['effective_story_carry'] == c['tracked_friends_carried'] for c in C))
chk('no held name also in effective carry', all(not any(n and n in c['effective_story_carry'] for n in [h.split(' (')[0] for h in c['held_for_review_not_carried'].split('; ') if h]) for c in C))
chk('scoped exceptions have scope and disposition', all(c['beat_disposition'] for c in C if c['beat_scope']))
chk('no literal unknown (held) key', 'unknown (held)' not in open('cast_draft_v5.csv', encoding='utf-8').read())
chk('unknown rows carry no friends', all(not c['tracked_friends_carried'] for c in C if c['cast_status'] == 'unknown'))
out.append(('window companions vs cast carry name agreement', 'NOT RUN', 'not implemented; window companions text is free text (e.g. row577 Jamie; Victoria unknown)'))
chk('decisions_register has no blank status', all(r['status'] for r in DR), f'{len(DR)} rows; statuses {dict(collections.Counter(r["status"] for r in DR))}')
chk('location class has no unknown_not_established', not [r for r in L if r.get('location_class') == 'unknown_not_established'])
w = csv.writer(open('check_report_v3.csv', 'w', newline='')); w.writerow(['check', 'result', 'detail']); w.writerows(out)
for o in out: print(o[1], o[0], o[2][:60])
