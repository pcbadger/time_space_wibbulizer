"""Third Doctor gate 2 step 1 (Chas 7641477695): new versioned files, nothing rewritten in place. Research only.
source_disposition_v2.csv: 330 source rows; raw pointer (raw_title_hit_beat_ids) kept separate from effective pointer (blank: no row has been adjudicated), variant eligibility kept, fuzzy proposal kept as a separate non-decision column.
beat_reconciliation_v1.csv: 187 baseline beats and every source row that points at them (exact, fuzzy proposal), or none.
frozen_pins_v1.csv: SHA256 and bytes of the four source files and data/doctor_03.json, re-verified now against source_manifest.csv."""
import csv, json, hashlib, collections
R = '../../../'
S = list(csv.DictReader(open('source_disposition_draft.csv', encoding='utf-8'))); P = {(r['source'], r['source_id']): r for r in csv.DictReader(open('title_match_review_v1.csv', encoding='utf-8'))}
beats = json.load(open(R + 'data/doctor_03.json'))['beats']; BID = [b['id'] for b in beats]
assert len(S) == 330 and len({(r['source'], r['source_id']) for r in S}) == 330 and len(beats) == 187 and len(set(BID)) == 187
out = []
for r in S:
    p = P.get((r['source'], r['source_id'])); elig = r['effective_eligibility'].startswith('eligible')
    cls = ('variant_label_excluded_pending_review' if not elig else 'exact_title_match_unverified_participation' if r['raw_title_match'] != 'unmatched' else 'eligible_unmatched_fuzzy_possible_review' if p and p['review_class'] != 'no close beat title' else 'eligible_unmatched_needs_research')
    out.append(dict(source=r['source'], source_id=r['source_id'], csv_row_ordinal=r['csv_row_ordinal'], doctor_label=r['doctor_label'], story_title=r['story_title'], label_status=r['label_status'],
        raw_title_hit_beat_ids=r['raw_title_hit_beat_ids'], effective_beat_pointer='', effective_pointer_status='none adjudicated: no title match or fuzzy proposal is a verified visit',
        variant_eligibility=r['effective_eligibility'], fuzzy_proposal_beat_id=(p['best_beat_id'] if p and p['review_class'] != 'no close beat title' else ''), fuzzy_proposal_class=(p['review_class'] if p else ''),
        effective_class=cls, counts_as_approved_coverage='no'))
with open('source_disposition_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
ex = collections.defaultdict(list); fz = collections.defaultdict(list)
for o in out:
    for b in [x for x in o['raw_title_hit_beat_ids'].split(';') if x]: ex[b].append(f"{o['source']}:{o['source_id']}" + (' [variant]' if o['effective_class'].startswith('variant') else ''))
    if o['fuzzy_proposal_beat_id']: fz[o['fuzzy_proposal_beat_id']].append(f"{o['source']}:{o['source_id']}")
rows = []
for b in beats:
    i = b['id']; rows.append(dict(beat_id=i, beat_title=b['title'], category=b.get('category', ''), exact_title_source_rows='; '.join(ex.get(i, [])), fuzzy_proposed_source_rows='; '.join(fz.get(i, [])),
        reconciliation='exact title row(s), not a verified visit' if any('[variant]' not in x for x in ex.get(i, [])) else 'variant-label exact hit only (does not count)' if ex.get(i) else 'fuzzy proposal only' if fz.get(i) else 'no source row'))
with open('beat_reconciliation_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
M = list(csv.DictReader(open('source_manifest.csv', encoding='utf-8'))); pins = []
for m in M:
    raw = open(R + m['path'], 'rb').read(); pins.append(dict(path=m['path'], sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), matches_manifest=hashlib.sha256(raw).hexdigest() == m['sha256']))
raw = open(R + 'data/doctor_03.json', 'rb').read(); pins.append(dict(path='data/doctor_03.json (baseline, read only)', sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), matches_manifest='n/a (not in manifest)'))
with open('frozen_pins_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(pins[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(pins)
print(dict(collections.Counter(o['effective_class'] for o in out))); print(dict(collections.Counter(r['reconciliation'] for r in rows))); print([p['matches_manifest'] for p in pins])
