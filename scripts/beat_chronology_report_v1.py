"""Beat-level report (Chas's PR 72 ask): separates the Doctor's own chronology (position in that Doctor's timeline), the calendar date and the location,
each with its own confidence. Read-only on data/. Run: python3 -I scripts/beat_chronology_report_v1.py (from the repo root)."""
import json, glob, csv, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(ROOT + '/data/doctor_*.json')) + [ROOT + '/data/spinoffs.json', ROOT + '/data/variants_apocrypha.json']
rows = []; cnt_d = collections.Counter(); cnt_l = collections.Counter()
for f in files:
    d = json.load(open(f, encoding='utf-8')); fn = os.path.basename(f)
    for b in d['beats']:
        v = b.get('v2', {})
        dc = b.get('dateConfidence') or 'unrated'; lc = b.get('locationConfidence') or 'unrated'
        cnt_d[dc] += 1; cnt_l[lc] += 1
        rows.append([b['id'], b['title'], fn, d.get('doctor') or v.get('masterGroup') or '', v.get('masterGroup'), v.get('masterOrder'), b.get('eighthTimeline') or v.get('eighthTimeline') or '',
                     b.get('year'), b.get('yearLabel'), dc, v.get('dateStatus'), b.get('location'), lc, v.get('locationStatus'), b.get('y')])
with open(ROOT + '/docs/migration/beat_chronology_report_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['beat id', 'title', 'file', 'Doctor or group', 'master group', "position in the Doctor's own order (masterOrder)", 'Eighth Doctor timeline', 'calendar year', 'calendar date label', 'date confidence', 'date status', 'location', 'location confidence', 'location status', 'height band (y)'])
    w.writerows(rows)
print(len(rows), 'beats'); print('date confidence', dict(cnt_d.most_common())); print('location confidence', dict(cnt_l.most_common()))
