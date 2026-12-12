"""Cast draft v3 = v2 + Chas readback 7640967723 (v2, v4 check untouched). Research only; nothing verified; cast_list.csv untouched.
Adds machine-readable columns: story_cast (what the story carries), effective_story_carry (after holds), beat_exceptions (scope|effective cast|reason),
held_after_v3, v3_change, publisher evidence. Nothing silently carried: Fear Jamie and Death/Phantom Zoe moved to held."""
import csv, collections
V2 = list(csv.DictReader(open('cast_draft_v2.csv', encoding='utf-8')))
CHK = {r['source_id']: r for r in csv.DictReader(open('cast_publisher_check_v4.csv', encoding='utf-8'))}
HOLD3 = {'row468': 'Jamie McCrimmon', 'row577': 'Zoe Heriot', 'row578': 'Zoe Heriot'}
BEAT = {
 'row483': 'separated strand (Doctor and Polly)|Polly Wright|Ben and Jamie separated from the TARDIS per publisher synopsis; owner carry-rule exception',
 'row457': 'post-crash strand|Jamie McCrimmon|Zoe spacewalking, separated from Doctor and Jamie after the crash per publisher page',
 'row597': 'incarcerated strand|Jamie McCrimmon|episode has Doctor and Jamie incarcerated and Zoe in a separate strand; not shared throughout',
 'row501': 'later frame (Zoe narration)|unknown (held)|Zoe later frame versus earlier Doctor and Jamie; frame held, not a shared scene',
}
NOTE = {'row468': 'Zoe page-stated; Jamie was window bearing only; frame/visit hold (nightmares, mind control)',
        'row577': 'Jamie per blurb; Zoe held until episode evidence', 'row578': 'Jamie per blurb; Zoe held until episode evidence'}
out = []
for r in V2:
    i = r['source_id']; story = [x for x in r['tracked_friends_carried'].split('; ') if x]
    held = [x for x in r['held_for_review_not_carried'].split('; ') if x]
    eff = list(story)
    if i in HOLD3 and HOLD3[i] in eff: eff.remove(HOLD3[i]); held.append(HOLD3[i] + ' (held after v3, not silently carried)')
    kind, url = r['evidence_kind'], r['evidence_url']
    c = CHK.get(i)
    if c and c['comparison'].startswith('MATCH') and eff and not kind.startswith(('held','publisher page')):
        kind = 'publisher page synopsis or keywords name the companions (secondary; not verified)'; url = c['publisher_url']
    d = dict(r); d['story_cast'] = '; '.join(story); d['effective_story_carry'] = '; '.join(eff)
    d['tracked_friends_carried'] = '; '.join(eff); d['held_for_review_not_carried'] = '; '.join(sorted(set(held)))
    d['beat_exceptions'] = BEAT.get(i, ''); d['v3_change'] = NOTE.get(i, 'publisher evidence upgrade' if kind != r['evidence_kind'] else '')
    d['evidence_kind'] = kind; d['evidence_url'] = url
    out.append(d)
with open('cast_draft_v3.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(dict(collections.Counter(o['cast_status'] for o in out)), 'beat exceptions', sum(1 for o in out if o['beat_exceptions']), 'publisher upgrades', sum(1 for o in out if o['v3_change'] == 'publisher evidence upgrade'))
for o in out:
    if o['v3_change']: print(o['source_id'], '|', o['effective_story_carry'], '|', o['held_for_review_not_carried'][:60], '|', o['v3_change'][:30])
