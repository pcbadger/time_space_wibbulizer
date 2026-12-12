"""Gate 9 step 5: per-row basis classification for the 168 candidates (read-only; full text, nothing truncated; research only).
Location: location_class_v17. Date: date_disposition_v2 + date_hold_closure_v6 (accepted-not-integrated publisher dates listed separately, not applied).
Band: personal_order_window_v9. Cast: cast_draft_v5. Holds gathered from each file's own hold columns."""
import csv, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
L = {r['source_id']: r for r in R('location_class_v17.csv')}; D = {r['source_id']: r for r in R('date_disposition_v2.csv')}
CL = {r['source_id']: r for r in R('date_hold_closure_v6.csv')}; W = R('personal_order_window_v9.csv'); C = {r['source_id']: r for r in R('cast_draft_v5.csv')}
PENDING = {'row488': '1688 narrated event (frame unknown); accepted by Chas, integrates later', 'row561': '1920s decade only; accepted by Chas, integrates later', 'row577': 'relative D candidate, no exact date; applied in window v9 only'}
INF = ('LISTING-DERIVED', 'INFERRED', 'candidate accepted', 'PLACEHOLDER', 'OWNER')
rows = []
for w in W:
    i = w['source_id']; l = L[i]; d = D[i]; cl = CL.get(i); c = C[i]
    lb = l['location_basis']; loc_cls = 'inferred, listing-derived, owner-accepted or placeholder' if (lb.startswith(INF) or l['location_class'] == 'placeholder_unnamed_setting') else 'researched (page, publisher, overlay, Chas proposal or owner-supplied page)'
    k = d['proposal_kind']; proxy = 'publication' in k or k == 'none'
    if cl and cl['narrative_candidate']: date_cls = 'narrative candidate or owner-selected (date_hold_closure_v6)'; date_val = cl['narrative_candidate']; date_basis = cl['narrative_basis']
    elif not proxy: date_cls = 'in-story date or bearing from a source'; date_val = d['effective_date_proposal']; date_basis = k
    else: date_cls = 'publication proxy only'; date_val = d['effective_date_proposal'] or (cl or {}).get('publication_proxy_year', ''); date_basis = d['publication_basis'] or k
    holds = [x for x in (l['holds'], l['original_participation_hold'], d['carried_holds'], (cl or {}).get('holds_kept', ''), c['held_for_review_not_carried'], c['frame_visit_hold']) if x]
    rows.append(dict(source_id=i, story_title=l['story_title'], media=l['media'],
        location_class=l['location_class'], location_basis_class=loc_cls, location_basis=lb,
        date_basis_class=date_cls, date_value=date_val, date_basis=date_basis, publisher_date_accepted_not_integrated=PENDING.get(i, ''),
        band=w['band_v2'], band_kind=w['band_kind'], band_basis=w['band_basis'], cast_status=c['cast_status'], cast_evidence_kind=c['evidence_kind'], holds=' || '.join(holds)))
with open('row_basis_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
assert len(rows) == 168 and len({r['source_id'] for r in rows}) == 168
print('location', dict(collections.Counter(r['location_basis_class'][:20] for r in rows))); print('date', dict(collections.Counter(r['date_basis_class'][:25] for r in rows)))
print('rows with holds:', sum(1 for r in rows if r['holds']), 'cast', dict(collections.Counter(r['cast_status'] for r in rows)))
