"""Gate 9 step 3: field-level before/after audit by original source_id: source_disposition_draft2 vs source_disposition_v3 (shared columns),
then v3 vs effective_disposition_v2 (shared columns). Read-only; every difference listed in full text, nothing truncated."""
import csv, collections
R = lambda f: {r['source_id']: r for r in csv.DictReader(open(f, encoding='utf-8'))}
def diff(a_name, b_name, A, B, tag):
    shared = [c for c in next(iter(A.values())).keys() if c in next(iter(B.values())).keys() and c != 'source_id']
    out = []
    for i in A:
        for c in shared:
            if A[i][c] != B[i][c]: out.append((tag, i, c, A[i][c], B[i][c]))
    return shared, out
D2 = R('source_disposition_draft2.csv'); V3 = R('source_disposition_v3.csv'); EF = R('effective_disposition_v2.csv')
assert set(D2) == set(V3) == set(EF) and len(D2) == 296
sh1, o1 = diff('draft2', 'v3', D2, V3, 'draft2_to_v3')
sh2, o2 = diff('v3', 'effective_v2', V3, EF, 'v3_to_effective_v2')
rows = o1 + o2
with open('gate9_field_audit_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['stage', 'source_id', 'field', 'before', 'after']); w.writerows(rows)
print('shared draft2/v3:', sh1); print('shared v3/effective:', sh2)
print('draft2->v3 changed cells:', len(o1), dict(collections.Counter(r[2] for r in o1)), 'rows', len({r[1] for r in o1}))
print('v3->effective changed cells:', len(o2), dict(collections.Counter(r[2] for r in o2)), 'rows', len({r[1] for r in o2}))
