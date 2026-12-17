"""Writes the reviewed present-day-Earth interpolation dates (The Dude, 16 Dec 2026 23:25) into beat_corrections_v1.csv.
Input: docs/eyespider_combined_list/present_day_interp_v1.csv (beat id, current year, proposed year, prev TV, next TV).
Rule: linear between the nearest sourced TV stories (never an interpolated one) before/after in the same Doctor group master order; gap <= 3 years;
current date within 3 years of the bracket. Idempotent: rows carrying MARK are removed and re-added."""
import csv, json, os
D = os.path.join(os.environ.get('GL_REPO', '.'), 'docs/eyespider_combined_list/')
MARK = 'Present-day interpolation (The Dude, 16 Dec 2026)'
C = D + 'beat_corrections_v1.csv'
raw = open(C, 'rb').read().decode('utf-8')
# idempotent: drop an earlier block of our rows (they are appended last, contiguous)
i = raw.find('"' + MARK) if False else -1
lines = raw.split('\r\n')
keep = [l for l in lines if MARK not in l]
raw = '\r\n'.join(keep)
if not raw.endswith('\r\n'): raw += '\r\n'
new = []
for r in csv.DictReader(open(D + 'present_day_interp_v1.csv', encoding='utf-8')):
    y = round(float(r['proposed year']), 2)
    why = '%s: old year %s; placed by master order between TV stories "%s" (%s) and "%s" (%s)' % (MARK, r['current year'], r['prev TV'], r['prev year'], r['next TV'], r['next year'])
    lab = '~%.2f (interpolated by story order between TV stories; not a story date)' % y
    src = 'interpolated between "%s" and "%s" in the master order, present-day Earth rule (The Dude, 16 Dec 2026)' % (r['prev TV'], r['next TV'])
    for f, v in (('year', y), ('yearLabel', lab), ('dateConfidence', 'interpolated'), ('v2.dateStatus', 'interpolated'), ('v2.dateSource', src)):
        new.append([r['beat id'], f, json.dumps(v), why])
import io
buf = io.StringIO(); csv.writer(buf, lineterminator='\r\n').writerows(new)
open(C, 'wb').write((raw + buf.getvalue()).encode('utf-8'))
print('wrote', len(new) // 5, 'beats')
