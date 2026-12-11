"""Single explicit effective participation disposition for all 296 Second Doctor ledger keys (Chas, 7632182806).
Derived from participation_classification_v9 + title_match_review_v1. Nothing here is a verified visit unless the ledger already said so
(participation_verified carried through unchanged). Holds are carried forward, never cleared. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V = rd('participation_classification_v9.csv'); T = {r['source_id']: r for r in rd('title_match_review_v1.csv')}
assert len(V) == 296 and len({r['source_id'] for r in V}) == 296
TXT = {
 'physical_provisional': 'provisional physical candidate: evidence overlay only, not a verified visit, no beat created',
 'existing_beat_title_match': None,
 'unresolved': 'unresolved: carried forward unchanged; no promotion; needs individual evidence review',
 'mention': 'mention only: belongs in the mentions register; no beat',
 'variant_divergent': 'variant or divergent: held for a ruling; no beat from this row',
 'regression_nonphysical': 'regression or non-physical appearance: not a physical visit; no beat',
 'existing_beat_title_variant_unverified': 'existing beat title variant, unverified: held pending identity review',
}
out = []
for r in V:
    c = r['participation_class_v5']; i = r['source_id']; t = T.get(i)
    if c == 'existing_beat_title_match':
        d = ('title match only: existing beat retained on exact title, story identity not verified, not a verified visit (title review: %s)' % t['title_identity']) if t['individual_disposition'].startswith('existing_beat_title_match retained') else ('title match HELD: %s; no participation claim' % t['review_flags'])
    else: d = TXT[c]
    holds = [x for x in (r['hold_reason_v4'], r['remaining_hold_v5'], r['eff_effective_hold'], t['review_flags'] if t else '') if x]
    loc = r['eff_effective_location'] or r['ldr_location']; lb = 'effective overlay (eff_)' if r['eff_effective_location'] else ('research overlay (ldr_)' if r['ldr_location'] else 'none')
    dt = r['eff_effective_date'] or r['ldr_date_text']; db = 'effective overlay (eff_)' if r['eff_effective_date'] else ('research overlay (ldr_)' if r['ldr_date_text'] else 'none')
    out.append(dict(source=r['source'], media=r['media'], source_id=i, story_title=r['story_title'], effective_class=c,
        effective_disposition=d, participation_verified=r['participation_verified'], confidence=r['confidence_v5'],
        evidence_scope=r['evidence_scope_v3'] or r['evidence_scope'], title_review_flag=(t['review_flags'] if t else ''),
        carried_holds=' | '.join(dict.fromkeys(holds)), location=loc, location_basis=lb, date=dt, date_basis=db,
        location_date_kind=' / '.join(x for x in (r['eff_location_kind'] or r['ldr_location_kind'], r['eff_date_kind'] or r['ldr_date_kind']) if x),
        effective_beat_pointer=r['effective_beat_pointer'], source_url=r['ldr_source_url'], gate4='open: not promoted'))
with open('effective_disposition_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 296 and all(o['effective_disposition'] for o in out)
print(collections.Counter(o['effective_class'] for o in out))
print('with hold', sum(1 for o in out if o['carried_holds']), '| location', sum(1 for o in out if o['location']), '| date', sum(1 for o in out if o['date']))
print(collections.Counter(o['participation_verified'][:3] for o in out))
