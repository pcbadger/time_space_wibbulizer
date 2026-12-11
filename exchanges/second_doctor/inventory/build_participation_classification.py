import csv, collections, re
L = list(csv.DictReader(open('consolidated_ledger_v1.csv', encoding='utf-8-sig')))
Q4 = {r['source_id']: r for r in csv.DictReader(open('adjudication_queue_v4.csv', encoding='utf-8'))}
EV2 = {r['source_id']: r for r in csv.DictReader(open('adjudication_evidence_v2.csv', encoding='utf-8'))}

# ---- Chas round 29 decisions (comment 7626963899) -> (decision text, class override, hold reason, scope override)
D = {}
def d(i, text, cls=None, hold="", scope=None): D[i] = (text, cls, hold, scope)
d('P31-0041', 'accepted: mental Land of Fiction sequence is nonplot; TARDIS encounter is a cross-reference pending scene identity', 'regression_nonphysical', 'mental sequence nonplot; TARDIS encounter cross-references The Three Doctors pending scene identity')
d('P31-0302', 'accepted: provisional TARDIS-internal strand; independent secondary synopsis (clivebanks) corroborates Second/Jamie/Zoe and a separate Seventh/Ace scene; no Gallifrey visit from the window vista; no exact anchor', 'physical_provisional', 'TARDIS-internal strand; no exact anchor; Seventh/Ace scene separate; no Gallifrey visit from the window')
d('P31-0313', 'accepted: Eighth/First only; unsupported Second Doctor attribution retained; no plot', 'unresolved', 'attribution unsupported (Eighth and First Doctors only); ID retained')
d('P31-0419', 'accepted: not positive new evidence; prior disposition retained', 'physical_provisional', 'no new evidence; presence mode and location unknown')
d('P31-0687', 'accepted: hold dream/coma/year conflicts', 'physical_provisional', 'dream or coma frame; 23 versus 25 year conflict')
d('P31-0695', 'held explicitly (no page found)', 'unresolved', 'held: no page found')
d('P31-0763', 'accepted: possible split retained with the parent', 'physical_provisional', 'possible split by world and visit, parent retained; no date')
d('P31-0764', 'accepted: location-level hold', 'physical_provisional', 'location-level hold (TARDIS versus bubble universe)')
d('P31-0821', 'held explicitly (no page found)', 'unresolved', 'held: no page found; nonphysical review')
d('P31-0944', 'accepted: hold Scandinavia versus Serpentine', 'physical_provisional', 'Scandinavia 8th/9th century versus Serpentine 1977 conflict')
d('P31-1132', 'accepted: separate strands', 'physical_provisional', 'separate Doctor strands; Second Doctor strand only')
d('P31-1199', 'accepted: hold Arctic versus Antarctic', 'physical_provisional', 'Arctic versus Antarctic wording; expedition date is an inference')
d('P31-1757', 'accepted: frame hold', 'unresolved', 'frame hold: physical visit not established')
d('P32-NEW001', 'accepted: owner ruling retained separately from independent evidence', 'unresolved', 'owner ruling (older Polly only) separate from independent evidence; multi-Doctor listing')
d('P38-0001', 'accepted: owner ruling retained separately from independent evidence', 'physical_provisional', 'owner ruling only; no independent evidence; page lists five Doctors')
d('P40-0003', 'held explicitly (page not read)', 'regression_nonphysical', 'held: telepathy and flashbacks need individual review; page not read')
d('P40-0005', 'accepted: prior Sixth Doctor regression disposition stands; the mismatched page is not evidence', 'regression_nonphysical', 'Sixth Doctor regression; no independent Second Doctor journey')
d('P41-0013', 'accepted: memory hold', 'mention', 'memory sequence hold')
d('P56-0021', 'accepted: variant', 'variant_divergent', 'Dr. Men children\'s variant; licensing and continuity not established')
d('CM01-0080', 'accepted: title attribution only', 'unresolved', 'title attribution only; no setting or date')
d('CM03-0028', 'held explicitly (no page found)', 'unresolved', 'held: no page found')
d('CM03-0032', 'held explicitly (no page found)', 'unresolved', 'held: no page found')
d('CM37-0004', 'held explicitly (no page found)', 'unresolved', 'held: multi-Doctor encounter evidence needed; no page found')
d('CM17-0007', 'accepted: altered Moonbase divergent hold', 'variant_divergent', 'altered Moonbase 2070 (Cyberman-distorted timeline) divergent hold')
d('row30', 'accepted: divergent Earth 1963; individual participation supported by the publisher; physical versus simulated held; ordinary Earth coordinates held', 'variant_divergent', 'divergent Earth 1963; publisher update describes a simulated alternative England: physical versus simulated held; no ordinary Earth coordinates', 'individual visit (publisher synopsis)')
d('row31', 'accepted: divergent Earth 1963; individual participation supported by the publisher; physical versus simulated held; ordinary Earth coordinates held', 'variant_divergent', 'divergent Earth 1963; physical versus simulated held; no ordinary Earth coordinates', 'individual visit (publisher synopsis)')
d('row32', 'accepted: hold at box-set inference; Hungry Glass synopsis does not establish individual presence', 'variant_divergent', 'box-set inference only; individual presence not established; physical versus simulated held', 'box-set level')
d('row462', 'accepted: constructed history, not literal WWII', 'variant_divergent', 'constructed (fake) WWII history; not literal WWII')
d('row464', 'accepted: alternate reality, not literal Troy or WWII; multi-Doctor', 'variant_divergent', 'alternate reality; multi-Doctor; place and date not stated')
d('row580', 'accepted: mention/participation hold, not definitive exclusion (the publisher page neither proves absence nor physical presence)', 'mention', 'participation hold: Zoe puzzle threatens the Doctor; not excluded')
# round 27 and 28 rows carried into gate 3
d('CM05-0008', 'included in gate 3 acceptance (round 27 evidence)', 'regression_nonphysical', 'Fourth Doctor regression through earlier incarnations')
d('CM34-0004', 'included in gate 3 acceptance (round 27 evidence)', 'regression_nonphysical', 'Sixth Doctor regression only')
d('CM34-0001', 'included in gate 3 acceptance (round 27 evidence)', 'mention', 'recalled memory only; Jamie is a Sixth Doctor ally here')
d('CM35-0002', 'included in gate 3 acceptance (round 27 evidence)', 'mention', 'flashback cameo in a Twelfth Doctor backup; other parts unread')
d('CM16-0001', 'included in gate 3 acceptance (round 27 evidence)', 'unresolved', 'Second Doctor not named on the page; physical versus projection unresolved')
d('CM34-0014', 'included in gate 3 acceptance (round 27 evidence)', 'unresolved', 'fetched page lists only the Eleventh Doctor; tag unsupported')
for i in ('CM35-0008', 'CM35-0015', 'CM36-0023'):
    d(i, 'included in gate 3 acceptance (round 27 evidence)', 'unresolved', 'no synopsis or incarnation list found')
d('row518', 'included in gate 3 acceptance (round 27 evidence)', 'mention', 'companion-narrated recordings only; Second Doctor never named')
d('row1627', 'included in gate 3 acceptance (round 27 evidence)', 'physical_provisional', 'Second Doctor and Jamie in Paris 1908; listed Fourth Doctor unsupported')
for i in ('P55-0003', 'CM01-0129'):
    d(i, 'included in gate 3 acceptance (round 28 identity evidence)', 'physical_provisional', 'shared story, one plot, both IDs kept; identity provisional')
for i in ('P31-1131', 'row1304'):
    d(i, 'included in gate 3 acceptance (round 28 identity evidence)', 'unresolved', 'identity supported across two editions; publisher page does not name the Doctor; place unknown')
# ---- decisions audit and queue v5
rows = []
for i, q in Q4.items():
    text, cls, hold, scope = D.get(i, ('included in gate 3 acceptance', None, '', None))
    rows.append(dict(source_id=i, story_title=q['story_title'], clive_state_v4=q['state'], clive_proposed_v4=q['proposed_effective_disposition'],
                     chas_round29_decision=text, hold_reason=hold, class_after=cls or ''))
with open('adjudication_decisions_round29.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
q5 = list(csv.DictReader(open('adjudication_queue_v4.csv', encoding='utf-8')))
dec = {r['source_id']: r for r in rows}
for r in q5:
    x = dec[r['source_id']]
    r['chas_round29_decision'] = x['chas_round29_decision']
    r['hold_reason'] = x['hold_reason']
    r['state'] = 'held (Chas round 29)' if x['chas_round29_decision'].startswith('held') else 'accepted as bounded triage (Chas round 29)'
with open('adjudication_queue_v5.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(q5[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(q5)

# ---- gate 4: participation classification of all 296 source keys
MAP = {
 'matched_existing_beat': ('physical_existing_beat', ''),
 'provisional_physical': ('physical_provisional', ''),
 'provisional_physical_held_location_date': ('physical_provisional', 'location or date conflict held'),
 'provisional_physical_held_frame_date': ('physical_provisional', 'frame or date held'),
 'provisional_physical_location_unknown': ('physical_provisional', 'location unknown'),
 'provisional_physical_location_pending': ('physical_provisional', 'location pending'),
 'provisional_physical_split_review': ('physical_provisional', 'split review'),
 'provisional_physical_separate_strands': ('physical_provisional', 'separate strands'),
 'provisional_physical_owner_ruling': ('physical_provisional', 'owner ruling'),
 'provisional_physical_review_divergent': ('variant_divergent', 'divergent-world review'),
 'shared_story_one_plot_two_source_ids': ('physical_provisional', 'shared story, two source IDs'),
 'review_nonphysical': ('regression_nonphysical', 'nonphysical review'),
 'review_nonphysical_regression': ('regression_nonphysical', 'regression'),
 'review_nonphysical_other_realities': ('variant_divergent', 'other realities'),
 'review_nonphysical_mental_plus_physical_check': ('regression_nonphysical', 'mental plus physical check'),
 'nonplot_telepathy_flashbacks_individual_review': ('regression_nonphysical', 'telepathy and flashbacks'),
 'review_appearance': ('mention', 'appearance review'),
 'provisional_nonplot_recap': ('mention', 'recap'),
 'nonplot_owner_ruling_older_polly_only': ('unresolved', 'owner ruling'),
 'attribution_unsupported_retained': ('unresolved', 'attribution unsupported'),
}
SCOPE = [('individual-visit', 'individual visit'), ('boxset', 'box-set level'), ('story-level', 'story level'), ('title match', 'existing beat title match'),
         ('medium-batch', 'story level (wiki synopsis)'), ('first-pass', 'first pass (notes only)'), ('listing', 'listing level'), ('pass11', 'listing level')]
def scope_of(lvl):
    for k, v in SCOPE:
        if k in lvl: return v
    return lvl
MEDIA = {'prose_pass60': 'prose', 'audio': 'audio', 'comics_pass37': 'comics', 'games_pass11': 'games'}
out = []
for r in L:
    i = r['source_id']; md = r['machine_disposition']
    cls, hold = MAP.get(md, ('unresolved', 'listing level only' if 'listing' in md or md.startswith('retained') else md.replace('_', ' ')))
    text, c2, h2, s2 = D.get(i, (None, None, '', None))
    if c2: cls = c2
    if h2: hold = h2
    if md == 'matched_existing_beat' and r['raw_match_status'] == 'fuzzy': hold = 'fuzzy title match: verify the beat pointer'
    ptr = r['raw_doctor_02_ids_after'] or r['raw_doctor_02_ids_before']
    out.append(dict(source=r['source'], media=MEDIA[r['source']], source_id=i, source_sha12=r['source_sha12'], story_title=r['story_title'],
        participation_class=cls, evidence_scope=s2 or scope_of(r['effective_evidence_level']), confidence=r['effective_participation_conf'],
        evidence_level=r['effective_evidence_level'], beat_pointer=ptr, hold_reason=hold, machine_disposition=md,
        chas_round29=text or '', evidence_file=EV2[i]['source_id'] and 'adjudication_evidence_v2.csv' if i in EV2 and not EV2[i]['finding'].startswith('No evidence') else r['evidence_file']))
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
with open('participation_classification_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
cnt = collections.Counter((o['media'], o['participation_class']) for o in out)
with open('participation_counts_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['media', 'participation_class', 'count'])
    for k, v in sorted(cnt.items()): w.writerow([*k, v])
hi = [o for o in out if o['participation_class'] in ('variant_divergent', 'regression_nonphysical') or (o['hold_reason'] and o['participation_class'] in ('physical_provisional', 'mention', 'unresolved') and o['evidence_scope'] != 'listing level' ) or 'owner' in o['hold_reason'] or 'identity' in o['hold_reason']]
with open('participation_high_risk_held_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(hi)
print(len(hi))
tot = collections.Counter(o['participation_class'] for o in out); print(tot)
for m in ('prose', 'audio', 'comics', 'games'): print(m, {c: n for (mm, c), n in cnt.items() if mm == m})
print(collections.Counter(o['evidence_scope'] for o in out))
