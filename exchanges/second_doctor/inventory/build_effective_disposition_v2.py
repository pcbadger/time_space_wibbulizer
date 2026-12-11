"""effective_disposition_v2: v1 + Chas rounds 64-65 readback (7632325265). v1 kept untouched. Research only.
- findings v2 holds incorporated (Jungle of Doom, Night Walkers issue conflict; Vampire Plants adaptation candidate); raw pointer kept, no effective pointer for held identities
- refetched URLs are title/listing provenance only: url_role says so; date counts only calendar dates, years, centuries or ranges
- stronger earlier evidence preserved and noted (uPVC, Juror Solo, Myriapod, Golem page found vs facts pending)
- every unresolved or high-risk row carries an explicit categorised hold reason"""
import csv, collections, re
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
E1 = rd('effective_disposition_v1.csv'); V9 = {r['source_id']: r for r in rd('participation_classification_v9.csv')}
RF = {r['source_id']: r for r in rd('source_url_refetch_v1.csv')}; T = {r['source_id']: r for r in rd('title_match_review_v1.csv')}
NOTDATE = re.compile(r'^(not stated|not found|none|future|contemporary|no calendar|unknown)', re.I)
F2 = {
 'CM01-0061': 'findings v2: Jungle of Doom is TV Comic 885 to 889 per checklist readback (30 Nov 1968), beat TVC22 says 864 to 867: an issue-range conflict, not spelling; companions (Jamie only vs Jamie and Zoe) and date also disagree; identity held, no automatic renumbering',
 'CM01-0054': 'findings v2: The Night Walkers is TV Comic 934 to 936 per checklist readback (part three 22 Nov 1969), beat TVC15 (The Nightwalkers) says 834 to 837, 1967: an issue-range conflict, not just spelling; companions and year also disagree; identity held, no automatic renumbering',
 'CM01-0069': 'findings v2: Vampire Plants: two source IDs (CM01-0069, row1676) point at COM-2-ANN70A; one shared plot, adaptation candidate (Paul Magrs collection supports a comic adaptation, Doctor and Jamie in a Venusian colony); edition and medium identity not established; Zoe and about 3490 unsupported; no extra beat',
 'row1676': 'findings v2: Vampire Plants: two source IDs (CM01-0069, row1676) point at COM-2-ANN70A; one shared plot, adaptation candidate; edition and medium identity not established; no extra beat',
}
PRES = {
 'P31-0302': 'earlier independent synopsis supports a Jamie and Zoe Second Doctor strand: preserved; the page tag (TARDIS) is weaker and does not replace it; Seventh Doctor and Ace scene kept separate',
 'P38-0001': 'owner ruling Solo remains scoped with its provenance; no independent evidence for Solo; the page lists several Doctors and Susan (not scene cast); a refetched page says the Second Doctor appears as Dr Mason: noted, not applied',
 'P31-1727': 'earlier museum encounter evidence retained; the new page is page-tag-only (London tag, Thirteenth Doctor era characters listed): no automatic downgrade; possible attribution mismatch to confirm',
 'P31-1074': 'Golem: a tardis.wiki page with the Second Doctor listed was FOUND on 11 Dec 2026; location, date and cast facts are PENDING extraction (none recorded yet)',
 'P31-1132': 'multi-Doctor: shared story versus encounter not established; per-incarnation location kept separate',
 'P31-1223': 'date basis split: 1935 stated for the first strand only; later strands relative; no later Doctor visits inferred',
}
def cat(h):
    h = h.lower()
    for k, v in [('no page found', 'no source page found'), ('listing level', 'listing level only'), ('identity', 'identity or edition unresolved'), ('edition', 'identity or edition unresolved'), ('multi-doctor', 'multi-Doctor or mode hold'), ('mode', 'multi-Doctor or mode hold'), ('nonphysical', 'non-physical or frame appearance'), ('frame', 'non-physical or frame appearance'), ('prisoner', 'non-physical or frame appearance'), ('presence unresolved', 'Doctor presence unresolved'), ('attribution', 'attribution unsupported or unconfirmed'), ('incarnation', 'incarnation unconfirmed'), ('owner ruling', 'owner ruling scoped'), ('issue conflict', 'issue-number conflict'), ('box-set', 'box-set level only'), ('board game', 'edition decides eligibility'), ('alias', 'alias unverified'), ('no change', 'carried decision, no change'), ('held', 'held: see reason'), ('unconfirmed', 'attribution unsupported or unconfirmed')]:
        if k in h: return v
    return 'held: reason as carried'
out = []
for e in E1:
    i = e['source_id']; n = dict(e); v = V9[i]
    n['raw_beat_pointer'] = v['raw_beat_pointer_v1']
    t = T.get(i); held = bool(t) and not t['individual_disposition'].startswith('existing_beat_title_match retained')
    n['effective_beat_pointer_v2'] = '' if (held or i in F2) else e['effective_beat_pointer']
    n['findings_v2_hold'] = F2.get(i, '')
    n['tvc_pattern_flag'] = 'TV Comic beat range sample (19 strips): title-to-issue pairing may be misaligned; do not retain on title alone' if (e['effective_class'] == 'existing_beat_title_match' and (v['raw_beat_pointer_v1'] or '').startswith('COM-2-TVC')) else ''
    n['preserved_evidence_note'] = PRES.get(i, '')
    d = e['date']; n['date_counts_as_date'] = 'yes: calendar date, year, century or range as stated' if d and not NOTDATE.match(d.strip()) else ('no: not-a-date text' if d else 'no')
    if i in RF and RF[i]['refetched_url']:
        n['url_role'] = 'refetched 11 Dec 2026: title and Second Doctor listing only; NOT the original source of the location or date facts'
        n['provenance_url_refetched'] = RF[i]['refetched_url']
    else:
        n['url_role'] = 'original source URL as recorded in the research or evidence file' if e['source_url'] and e['source_url'] != 'url_not_recorded' else ('url_not_recorded (provenance hold)' if i in RF else 'no URL recorded in this overlay')
        n['provenance_url_refetched'] = ''
    n['location_provenance'] = e['location_basis']; n['date_provenance'] = e['date_basis']
    high = e['effective_class'] in ('unresolved', 'variant_divergent', 'regression_nonphysical', 'existing_beat_title_variant_unverified') or held or i in F2 or i in PRES
    n['explicit_hold_reason'] = ''
    if high:
        base = F2.get(i) or (e['carried_holds'].split(' | ')[0] if e['carried_holds'] else '') or e['effective_disposition']
        n['explicit_hold_reason'] = '[%s] %s' % (cat(base + ' ' + e['carried_holds']), base)
    out.append(n)
with open('effective_disposition_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
assert all(a['effective_class'] == b['effective_class'] and a['participation_verified'] == b['participation_verified'] for a, b in zip(E1, out))
assert all(o['explicit_hold_reason'] for o in out if o['effective_class'] == 'unresolved')
print('real dates', sum(1 for o in out if o['date_counts_as_date'].startswith('yes')), 'of', sum(1 for o in out if o['date']), 'date texts')
print('explicit holds', sum(1 for o in out if o['explicit_hold_reason']), '| unresolved with reason', sum(1 for o in out if o['effective_class'] == 'unresolved' and o['explicit_hold_reason']))
print('effective pointers blanked vs v1', sum(1 for a, b in zip(E1, out) if a['effective_beat_pointer'] and not b['effective_beat_pointer_v2']))
print(collections.Counter(o['explicit_hold_reason'].split(']')[0] for o in out if o['explicit_hold_reason']).most_common(14))
