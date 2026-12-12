"""v5 research integration: v4 + all pending delta files, raw v4 values retained. Research only: no beats, no production edits."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V4 = rd('participation_classification_v4.csv')
INT = {r['source_id']: r for r in rd('chas_owner_integration_v1_copy.csv')}
# class changes: id -> (new class, confidence, source)
CH = {
 'row570': ('physical_provisional', 'medium-low; incarnation from collection and compatible crew', 'audio_readback_deltas_v1 (Chas 7627952052)'),
 'P31-0442': ('physical_provisional', 'medium-low; shared encounter, summoning hold', 'five_card_draw_delta_v1; agreed by Chas 7628955481'),
 'CM03-0049': ('physical_provisional', 'medium-low; no year', 'readback_deltas_7628955481_v1 (Chas)'),
 'CM01-0080': ('physical_provisional', 'medium-low; location and date held', 'readback_deltas_7629149011_v1 (Chas)'),
 'P31-1194': ('physical_provisional', 'medium-low; location, date and cast unknown', 'readback_deltas_7629149011_v1 (Chas)'),
 'CM35-0015': ('physical_provisional', 'medium; owner evidence, 1953 conflict held', 'owner_confirmed_values_v1 and chas_owner_integration_v1'),
}
SRC = {}
for fn in ['audio_readback_deltas_v1.csv', 'readback_deltas_7628955481_v1.csv', 'readback_deltas_7629051612_v1.csv',
           'readback_deltas_7629149011_v1.csv', 'readback_deltas_7629200948_v1.csv', 'readback_deltas_7629335521_v1.csv',
           'five_card_draw_delta_v1.csv', 'owner_confirmed_values_v1.csv']:
    for r in rd(fn):
        for k in r['source_id'].replace(' ', '').split('/'):
            SRC.setdefault(k, []).append(fn)
keys = {r['source_id'] for r in V4}
assert len(V4) == 296 and len(keys) == 296
missing = [k for k in list(SRC) + list(CH) + list(INT) if k not in keys]
assert not missing, missing
out = []; log = []
for r in V4:
    n = dict(r); i = r['source_id']
    n.update(participation_class_v5=r['participation_class_v4'], confidence_v5=r['confidence_v4'], delta_files_v5='; '.join(sorted(set(SRC.get(i, [])))),
             location_v5='', year_v5='', date_precision_v5='', scene_cast_v5='', remaining_hold_v5='', change_v5='')
    if i in CH:
        c = CH[i]; assert r['participation_class_v4'] == 'unresolved', i
        n.update(participation_class_v5=c[0], confidence_v5=c[1], change_v5='class unresolved to physical_provisional: ' + c[2])
    if i in INT:
        x = INT[i]; assert x['before_class'] == r['participation_class_v4'], i
        n.update(location_v5=x['after_location'], year_v5=x['after_year'], date_precision_v5=x['date_precision'], scene_cast_v5=x['scene_cast'], remaining_hold_v5=x['remaining_hold'])
    if n['change_v5'] or n['delta_files_v5'] or i in INT:
        log.append(dict(source_id=i, story_title=r['story_title'], class_v4=r['participation_class_v4'], class_v5=n['participation_class_v5'], delta_files=n['delta_files_v5'], change=n['change_v5']))
    out.append(n)
def w(name, rows):
    with open(name, 'w', encoding='utf-8', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
w('participation_classification_v5.csv', out); w('integration_log_v5.csv', log)
c4 = collections.Counter(r['participation_class_v4'] for r in V4); c5 = collections.Counter(o['participation_class_v5'] for o in out)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296 and sum(c5.values()) == 296
print('v4', dict(c4)); print('v5', dict(c5)); print(len(log), 'logged rows;', sum(1 for l in log if l['class_v4'] != l['class_v5']), 'class changes')
