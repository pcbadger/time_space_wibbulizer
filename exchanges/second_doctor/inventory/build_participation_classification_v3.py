"""Derive v3 from v2 + audio batches A1-A6, applying the Chas's-cousin readback (comment 7627626419). Raw v2 and batch values kept."""
import csv, glob, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V2 = rd('participation_classification_v2.csv')
BAT = rd('listing_only_batches_v1.csv')
A = []
for fn in sorted(glob.glob('audio_listing_batch_A?_v1.csv')): A += rd(fn)
# ---- ID set equality: original listing-only inventory vs batches vs six files vs combined
orig = {x['source_id'] for x in V2 if x['participation_class_v2'] == 'unresolved' and x['evidence_scope_v2'] == 'listing level'}
audio_orig = {x['source_id'] for x in V2 if x['media'] == 'audio' and x['source_id'] in orig}
bat_audio = {b['source_id'] for b in BAT if b['media'] == 'audio'}
six = [x['source_id'] for x in A]
comb = [x['source_id'] for x in rd('audio_listing_batches_A1_A6_combined_v1.csv')]
assert len(six) == len(set(six)) == 68 and set(six) == bat_audio == audio_orig == set(comb) and len(comb) == 68, (len(audio_orig), len(bat_audio))
assert {b['source_id'] for b in BAT} == orig and len(BAT) == len(orig)
# ---- readback overrides: id -> (class override or None, confidence override or None, hold/notes)
O = {
 'row1197': (None, 'medium-low', 'confidence medium to medium-low: Doctor identified by incarnation metadata only'),
 'row530': ('unresolved', None, 'range listing alone does not give the incarnation; held pending incarnation evidence'),
 'row1496': (None, None, 'identity hold before promotion: title-only match to Rutans vs Sontarans 2: Rendition; shared story is not the same as an encounter; per-incarnation location not established'),
 'row1300': (None, None, 'audio/prose identity hold: the page read is the prose short story; no duplicate beat'),
 'row1527': (None, None, 'Slab non-visit retained; sandy-world physical participation held separately (seen through a window)'),
 'row569': (None, None, 'Dorset non-visit retained; Doctor-and-Ben offstage sea strand held separately'),
 'row494': (None, None, 'preserve the 210 BC (infobox) versus about 200 BC (publisher) conflict; no exact date'),
 'row578': (None, None, 'preserve the literal colony calendar (3 Sol 2419); do not convert to CE'),
 'row624': (None, None, '3 June 1944 is inferred from the D-Day anchor, not stated'),
 'row476': (None, None, 'Tara Kerley is a story character, not automatically a travelling companion'),
 'row49': (None, None, 'cast listed is the Third Doctor cast, not Second Doctor crew; shared story versus actual encounter and per-incarnation location not established'),
 'row92': (None, None, 'cast listed is the Fourth Doctor strand cast, not Second Doctor crew; shared story versus encounter and per-incarnation location not established'),
 'row1241': (None, None, 'multi-Doctor: shared story versus actual encounter and per-incarnation location not established; no automatic one beat per Doctor'),
 'row586': (None, None, 'multi-incarnation crossover: shared story versus actual encounter and per-incarnation location not established; no automatic one beat per Doctor'),
 'row472': (None, None, 'narration frame kept separate from narrated events'),
 'row488': (None, None, 'narration frame kept separate from narrated events'),
 'row501': (None, None, 'narration frame kept separate from narrated events'),
 'row509': (None, None, 'narration frame kept separate from narrated events'),
 'row534': (None, None, 'narration frame kept separate from narrated events; Meg identity unmerged with The Yes Men (row446)'),
 'row556': (None, None, 'narration frame kept separate from narrated events'),
 'row446': (None, None, 'Meg Carvossa identity unmerged with The Uncertainty Principle (row534)'),
}
cls_of = lambda d: ('physical_provisional' if d.startswith('physical_provisional') else 'mention' if d.startswith('mention') else 'unresolved')
BY = {x['source_id']: x for x in A}
dec = []; out = []
for r in V2:
    n = dict(r); i = r['source_id']
    n['participation_class_v3'] = r['participation_class_v2']; n['evidence_scope_v3'] = r['evidence_scope_v2']
    n['confidence_v3'] = r['confidence']; n['hold_reason_v3'] = r['hold_reason_v2']; n['audio_batch_evidence'] = ''
    if i in BY:
        b = BY[i]; disp = b['proposed_effective_disposition']
        cls = cls_of(disp); conf = disp.split('(', 1)[1].rstrip(')') if '(' in disp else ''
        o = O.get(i, (None, None, ''))
        cls_v3 = o[0] or cls
        conf_v3 = o[1] or conf
        hold = '; '.join(x for x in (b['caveats'], o[2]) if x)
        n.update(participation_class_v3=cls_v3, evidence_scope_v3='keyword plus compatible crew is provisional only' if 'keyword' in b['access_notes'].lower() else 'story-level page evidence',
                 confidence_v3=conf_v3, hold_reason_v3=hold, audio_batch_evidence=b['batch'] + ':' + b['pages_read'])
        dec.append(dict(source_id=i, story_title=b['story_title'], batch=b['batch'], raw_batch_disposition=disp, raw_v2_class=r['participation_class_v2'],
                        effective_class_v3=cls_v3, effective_confidence_v3=conf_v3, readback_decision=o[2], changed_by_readback='yes' if (o[0] or o[1]) else ('note' if o[2] else '')))
    out.append(n)
def w(name, rows):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
w('participation_classification_v3.csv', out)
w('audio_readback_decisions_v1.csv', dec)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
assert {d['source_id'] for d in dec if d['readback_decision']} >= set(O), set(O) - {d['source_id'] for d in dec}
c = collections.Counter(o['participation_class_v3'] for o in out); print(c)
print(collections.Counter(d['effective_class_v3'] for d in dec))
print(sum(1 for d in dec if d['changed_by_readback'] == 'yes'), 'changed;', sum(1 for d in dec if d['changed_by_readback'] == 'note'), 'notes')
