"""Gate 9 semantic field audit v1 (Chas 7641340297). Read-only; full text; research only; no data edits.
Maps renamed fields and null-to-new fields across stages and records every non-identical pair per original source_id with its source file.
Stages: draft2 -> source_disposition_v3 -> consolidated_ledger_v1 -> effective_disposition_v2 -> candidate tables (location v17, date_disposition_v2, date closure v6, window v9, cast v5)."""
import csv, collections
R = lambda f: {r['source_id']: r for r in csv.DictReader(open(f, encoding='utf-8'))}
D2 = R('source_disposition_draft2.csv'); V3 = R('source_disposition_v3.csv'); LG = R('consolidated_ledger_v1.csv'); EF = R('effective_disposition_v2.csv')
LOC = R('location_class_v17.csv'); DT = R('date_disposition_v2.csv'); CL = R('date_hold_closure_v6.csv'); WIN = R('personal_order_window_v9.csv'); CAST = R('cast_draft_v5.csv')
ids = list(D2); assert set(D2) == set(V3) == set(LG) == set(EF) and len(ids) == 296
rows = []; summ = collections.Counter()
def rec(group, field_map, i, before, after, src):
    kind = 'same' if before == after else ('null_to_new' if before == '' and after != '' else ('value_to_null' if before != '' and after == '' else 'changed'))
    summ[(group, field_map, kind)] += 1
    if kind != 'same': rows.append([group, field_map, i, kind, before, after, src])
for i in ids:
    # pointers: draft2.doctor_02_ids -> v3.before ; v3.after -> ledger raw_after ; v3.after -> effective pointer chain
    rec('pointer', 'draft2.doctor_02_ids -> v3.doctor_02_ids_before', i, D2[i]['doctor_02_ids'], V3[i]['doctor_02_ids_before'], 'source_disposition_draft2.csv; source_disposition_v3.csv')
    rec('pointer', 'v3.doctor_02_ids_before -> ledger.raw_doctor_02_ids_before', i, V3[i]['doctor_02_ids_before'], LG[i]['raw_doctor_02_ids_before'], 'consolidated_ledger_v1.csv')
    rec('pointer', 'v3.doctor_02_ids_after -> ledger.raw_doctor_02_ids_after', i, V3[i]['doctor_02_ids_after'], LG[i]['raw_doctor_02_ids_after'], 'consolidated_ledger_v1.csv')
    rec('pointer', 'v3.doctor_02_ids_after -> effective.raw_beat_pointer', i, V3[i]['doctor_02_ids_after'], EF[i]['raw_beat_pointer'], 'effective_disposition_v2.csv')
    rec('pointer', 'effective.raw_beat_pointer -> effective.effective_beat_pointer', i, EF[i]['raw_beat_pointer'], EF[i]['effective_beat_pointer'], 'effective_disposition_v2.csv')
    rec('pointer', 'effective.effective_beat_pointer -> effective_beat_pointer_v2', i, EF[i]['effective_beat_pointer'], EF[i]['effective_beat_pointer_v2'], 'effective_disposition_v2.csv')
    # status / scope / class
    rec('status', 'draft2.status2 -> v3.status2', i, D2[i]['status2'], V3[i]['status2'], 'source_disposition_draft2.csv; source_disposition_v3.csv')
    rec('status', 'v3.status2 -> ledger.raw_match_status', i, V3[i]['status2'], LG[i]['raw_match_status'], 'consolidated_ledger_v1.csv')
    rec('status', 'ledger.machine_disposition -> effective.effective_disposition', i, LG[i]['machine_disposition'], EF[i]['effective_disposition'], 'consolidated_ledger_v1.csv; effective_disposition_v2.csv')
    rec('scope', 'ledger.effective_evidence_level -> effective.evidence_scope', i, LG[i]['effective_evidence_level'], EF[i]['evidence_scope'], 'consolidated_ledger_v1.csv; effective_disposition_v2.csv')
    rec('scope', 'ledger.effective_participation_conf -> effective.confidence', i, LG[i]['effective_participation_conf'], EF[i]['confidence'], 'consolidated_ledger_v1.csv; effective_disposition_v2.csv')
    # location / date / transport: effective overlay field versus the candidate-stage tables
    if i in LOC:
        rec('location', 'effective.location -> location_class_v17.location', i, EF[i]['location'], LOC[i]['location'], 'effective_disposition_v2.csv; location_class_v17.csv')
        rec('location', 'effective.location_basis -> location_class_v17.location_basis', i, EF[i]['location_basis'], LOC[i]['location_basis'], 'location_class_v17.csv')
        rec('transport', '(no field in effective) -> location_class_v17.transport_disposition', i, '', LOC[i]['transport_disposition'], 'location_class_v17.csv')
        rec('date', 'effective.date -> date_disposition_v2.effective_date_proposal', i, EF[i]['date'], DT[i]['effective_date_proposal'], 'effective_disposition_v2.csv; date_disposition_v2.csv')
        rec('date', 'effective.date_basis -> date_disposition_v2.proposal_kind', i, EF[i]['date_basis'], DT[i]['proposal_kind'], 'date_disposition_v2.csv')
        rec('date', '(no field in effective) -> date_hold_closure_v6.narrative_candidate', i, '', (CL.get(i) or {}).get('narrative_candidate', ''), 'date_hold_closure_v6.csv')
        rec('order', '(no field in effective) -> personal_order_window_v9.band_v2', i, '', WIN[i]['band_v2'], 'personal_order_window_v9.csv')
        rec('cast', '(no field in effective) -> cast_draft_v5.tracked_friends_carried', i, '', CAST[i]['tracked_friends_carried'], 'cast_draft_v5.csv')
with open('semantic_field_audit_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['group', 'field_map', 'source_id', 'change_kind', 'before', 'after', 'source_files']); w.writerows(rows)
with open('semantic_field_audit_summary_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['group', 'field_map', 'change_kind', 'count', 'of']); [w.writerow([g, m, k, n, 296 if g in ('pointer', 'status', 'scope') else 168]) for (g, m, k), n in sorted(summ.items())]
for (g, m, k), n in sorted(summ.items()):
    if k != 'same': print(g, '|', m, '|', k, n)
