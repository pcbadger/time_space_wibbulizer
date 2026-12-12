"""Gate 9 step 2 v2 (no truncation, provenance columns; v1 preserved): reconcile the 296 source dispositions against the 168 candidates and the remainder (read-only; research only)."""
import csv, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
E = R('effective_disposition_v2.csv'); S = {r['source_id']: r for r in R('source_disposition_v3.csv')}
W = {r['source_id'] for r in R('personal_order_window_v9.csv')}; C = {r['source_id'] for r in R('cast_draft_v5.csv')}; L = {r['source_id'] for r in R('location_class_v17.csv')}
rows = []
for e in E:
    i = e['source_id']; s = S[i]; cand = i in W
    rows.append(dict(source_id=i, media=e['media'], story_title=e['story_title'], partition='candidate_168' if cand else 'remainder',
        effective_class=e['effective_class'], effective_disposition=e['effective_disposition'], participation_verified=e['participation_verified'],
        in_window_v9=i in W, in_cast_v5=i in C, in_location_v17=i in L, ids_before=s['doctor_02_ids_before'], ids_after=s['doctor_02_ids_after'],
        ids_changed=s['doctor_02_ids_before'] != s['doctor_02_ids_after'], source_file=s['source_file'], source_sha12=s['source_sha12'], provenance='effective_disposition_v2.csv + source_disposition_v3.csv (+ consolidated_ledger_v1.csv one row per record)', hold_reason=e['explicit_hold_reason']))
with open('gate9_reconciliation_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
cnt = collections.Counter((r['partition'], r['effective_class']) for r in rows)
print(len(rows), len({r['source_id'] for r in rows}), dict(collections.Counter(r['partition'] for r in rows)))
for k, v in sorted(cnt.items()): print(k, v)
print('candidates in all three tables:', sum(1 for r in rows if r['partition'] == 'candidate_168' and r['in_window_v9'] and r['in_cast_v5'] and r['in_location_v17']))
print('remainder in any candidate table:', sum(1 for r in rows if r['partition'] == 'remainder' and (r['in_window_v9'] or r['in_cast_v5'] or r['in_location_v17'])))
print('ids changed:', [(r['source_id'], r['ids_before'], r['ids_after']) for r in rows if r['ids_changed']])
print('remainder media:', dict(collections.Counter(r['media'] for r in rows if r['partition'] == 'remainder')))

led = {r['source_id'] for r in R('consolidated_ledger_v1.csv')}
print('ledger set equals reconciliation set:', led == {r['source_id'] for r in rows})
v1 = {r['source_id']: r for r in R('gate9_reconciliation_v1.csv')}
print('v1 truncated fields now restored:', sum(1 for r in rows if len(r['hold_reason']) > len(v1[r['source_id']]['hold_reason'])), 'holds;', sum(1 for r in rows if len(r['effective_disposition']) > len(v1[r['source_id']]['effective_disposition'])), 'dispositions')
