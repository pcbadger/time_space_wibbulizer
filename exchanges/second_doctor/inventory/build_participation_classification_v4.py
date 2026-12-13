"""v4 research overlay: v3 + comics B1-B5, prose C1, games D1; TV Comic/annual policy hold lifted per The Dude's ruling
(relayed 7627983265, confirmed directly in chat 11 Dec 2026 17:02). Raw v3 and batch values retained. Audio deltas (Chas 7627952052)
are NOT applied: they sit in audio_readback_deltas_v1.csv until Chas's readback. Research only: no beats, no data edits."""
import csv, re, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V3 = rd('participation_classification_v3.csv'); BAT = rd('listing_only_batches_v1.csv')
FILES = {'B': 'comics_listing_batches_B1_B5_combined_v1.csv', 'C': 'prose_listing_batch_C1_v1.csv', 'D': 'games_listing_batch_D1_v1.csv'}
NEW = {}
for k, fn in FILES.items():
    for x in rd(fn): NEW[x['source_id']] = x
expected = {b['source_id'] for b in BAT if b['media'] != 'audio'}
assert set(NEW) == expected and len(NEW) == 63, (len(NEW), len(expected))
cls_of = lambda d: 'physical_provisional' if d.startswith('physical_provisional') else 'mention' if d.startswith('mention') else 'unresolved'
POL = re.compile(r';?\s*(TV Comic strip policy ruling pending|annual strip policy ruling pending|a policy decision[^;]*)', re.I)
DELTA = {x['source_id']: x for x in rd('audio_readback_deltas_v1.csv')}
out = []; dec = []
for r in V3:
    n = dict(r); i = r['source_id']
    n.update(participation_class_v4=r['participation_class_v3'], confidence_v4=r['confidence_v3'], hold_reason_v4=r['hold_reason_v3'],
             policy_hold_status='', raw_batch_disposition_v4='', setting_and_date_stated_v4='', audio_delta_pending='')
    if i in DELTA: n['audio_delta_pending'] = DELTA[i]['after_class_proposed'] + ' | ' + DELTA[i]['delta_type']
    if i in NEW:
        b = NEW[i]; disp = b['proposed_effective_disposition']; cls = cls_of(disp)
        conf = disp.split('(', 1)[1].rstrip(')') if '(' in disp else ''
        hold_flag = 'policy hold' in disp
        conf_clean = conf.replace('; policy hold', '').strip()
        cav = POL.sub('', b['caveats']).strip('; ')
        status = ''
        if hold_flag:
            status = 'lifted per The Dude ruling 11 Dec 2026 (confirmed 17:02); original retained_nonplot_listing and source ID preserved'
        n.update(participation_class_v4=cls, confidence_v4=conf_clean, hold_reason_v4=cav, policy_hold_status=status,
                 raw_batch_disposition_v4=disp, setting_and_date_stated_v4=b['setting_and_date_stated'])
        dec.append(dict(source_id=i, story_title=b['story_title'], batch=b['batch'], raw_batch_disposition=disp, raw_v3_class=r['participation_class_v3'],
                        effective_class_v4=cls, effective_confidence_v4=conf_clean, policy_hold_status=status, setting_and_date_stated=b['setting_and_date_stated'], caveats=cav))
    out.append(n)
def w(name, rows):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
w('participation_classification_v4.csv', out); w('non_audio_overlay_decisions_v4.csv', dec)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296 and len(dec) == 63
assert all('policy' not in d['effective_confidence_v4'] for d in dec)
print(collections.Counter(o['participation_class_v4'] for o in out))
print(collections.Counter(d['effective_class_v4'] for d in dec), sum(1 for d in dec if d['policy_hold_status']), 'policy-lifted rows')
print(sum(1 for o in out if o['audio_delta_pending']), 'audio deltas pending')
