"""Beat-level report (Chas's PR 72 ask): separates the Doctor's own chronology (catalogue order, effective personal slot, order confidence), the calendar date and the location,
each with its own confidence. Date, location and order confidence are the v2 ratings (`v2.dateRating`, `v2.placeRating`, `v2.orderRating`, "unrated" only when a rating is blank); the legacy labels are listed alongside for history. masterOrder is the catalogue order only; the effective personal slot is the beat's `mainlineOrder` (blank when none is set);
order confidence is `v2.orderRating`, or "unrated" when there is no evidence (never inferred from position); `priorPersonalOrder` is carried where present.
Active beats only (read from data/); retired IDs stay in docs/migration/beat_ids_v1.csv. Read-only on data/. Run: python3 -I scripts/beat_chronology_report_v1.py (from the repo root)."""
import json, glob, csv, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(ROOT + '/data/doctor_*.json')) + [ROOT + '/data/spinoffs.json', ROOT + '/data/variants_apocrypha.json']
rows = []; cnt_d = collections.Counter(); cnt_l = collections.Counter(); cnt_o = collections.Counter()
for f in files:
    d = json.load(open(f, encoding='utf-8')); fn = os.path.basename(f)
    for b in d['beats']:
        v = b.get('v2', {})
        dc = v.get('dateRating') or 'unrated'; lc = v.get('placeRating') or 'unrated'; dl = b.get('dateConfidence'); ll = b.get('locationConfidence')
        oc = v.get('orderRating') or 'unrated'; cnt_o[oc] += 1
        cnt_d[dc] += 1; cnt_l[lc] += 1
        rows.append([b['id'], b['title'], fn, d.get('doctor') or v.get('masterGroup') or '', v.get('masterGroup'), v.get('masterOrder'), b.get('mainlineOrder'), oc, v.get('priorPersonalOrder'), b.get('eighthTimeline') or v.get('eighthTimeline') or '',
                     b.get('year'), b.get('yearLabel'), dc, dl, v.get('dateStatus'), b.get('location'), lc, ll, v.get('locationStatus'), b.get('y')])
with open(ROOT + '/docs/migration/beat_chronology_report_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['legacy beat id', 'title', 'file', 'Doctor or group', 'master group', 'catalogue order (masterOrder)', 'effective personal slot (mainlineOrder)', 'order confidence', 'priorPersonalOrder', 'Eighth Doctor timeline', 'calendar year', 'calendar date label', 'date confidence (v2.dateRating)', 'legacy date label', 'date status', 'location', 'location confidence (v2.placeRating)', 'legacy location label', 'location status', 'height band (y)'])
    w.writerows(rows)
print(len(rows), 'beats'); print('date confidence', dict(cnt_d.most_common())); print('order confidence', dict(cnt_o.most_common())); print('location confidence', dict(cnt_l.most_common()))
