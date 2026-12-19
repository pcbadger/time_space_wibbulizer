"""Story register v1: groups the beats of data/*.json into stories by clean title and allocates provisional story IDs
(series prefix + 5-digit number, never recycled). Read-only on data/: writes docs/migration/story_register_v1.csv and
docs/migration/beat_story_crosswalk_v1.csv. Run:  python3 -I scripts/story_register_v1.py  (from the repo root)."""
import json, glob, re, csv, collections, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = {'Sarah Jane Smith': 'SJ', 'Torchwood': 'TW', 'Gallifrey': 'GAL', 'UNIT': 'UNIT', 'Bernice Summerfield': 'BS', "Companions' adventures": 'CA',
          'Adric': 'CA', 'Rose Tyler': 'RT', 'Memory Tardis (Tales of the Tardis)': 'MT', 'K9 (Australian series)': 'K9'}
def key(t):
    t = t.strip().lower()
    t = re.sub(r'^(doctor who and|dr\.? who and)\s+', '', t)
    t = re.sub(r'^(the|a|an)\s+', '', t)
    return re.sub(r'[^a-z0-9]', '', t)
def series(fn, b):
    if fn == 'spinoffs.json':
        return PREFIX.get(b['v2'].get('masterGroup'), 'XX')
    return 'DW'
beats = []
files = sorted(glob.glob(ROOT + '/data/doctor_*.json')) + [ROOT + '/data/spinoffs.json', ROOT + '/data/variants_apocrypha.json']
for f in files:
    d = json.load(open(f, encoding='utf-8')); fn = os.path.basename(f)
    for i, b in enumerate(d['beats']):
        b['_f'] = fn; b['_doc'] = d.get('doctor') or b['v2'].get('masterGroup') or fn; b['_s'] = series(fn, b); beats.append(b)
groups = collections.OrderedDict()
for b in beats:
    groups.setdefault((b['_s'], key(b['title'])), []).append(b)
counter = collections.Counter(); rows = []; cross = []
for (s, k), bl in groups.items():
    counter[s] += 1; sid = '%s-%05d' % (s, counter[s])
    docs = sorted({b['_doc'] for b in bl}); core = sorted({b['_doc'] for b in bl if not b['v2'].get('mergedFootnoteFrom')}); media = sorted({str(b['v2'].get('media')) for b in bl})
    multi = any(b['v2'].get('multiDoctorStory') for b in bl)
    flag = ''
    if len(core) > 1 and not multi and 'TV' not in media:   # merged footnotes (a guest appearance in another story) do not count as extra Doctors
        flag = 'same title, several Doctors, not marked multi-Doctor and no TV beat: one story or several?'
    elif len(docs) == 1 and len(media) > 1 and {'Audio', 'Comic', 'Short story', 'Novel', 'Prose', 'Interactive', 'Video'} & set(media) and len(set(media) - {'None'}) > 2:
        flag = 'same title and Doctor in several media: check'
    titles = collections.Counter(b['title'] for b in bl)
    rows.append([sid, titles.most_common(1)[0][0], s, len(bl), '; '.join(docs), '; '.join(media), flag])
    for b in bl: cross.append([b['id'], b['_f'], b['title'], sid])
os.makedirs(ROOT + '/docs/migration', exist_ok=True)
with open(ROOT + '/docs/migration/story_register_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['story id (provisional)', 'story title', 'series', 'beats', 'Doctors or groups', 'media', 'check']); w.writerows(rows)
with open(ROOT + '/docs/migration/beat_story_crosswalk_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id (legacy)', 'file', 'beat title', 'story id (provisional)']); w.writerows(cross)
print(len(beats), 'beats ->', len(rows), 'stories', dict(counter), 'flagged', sum(1 for r in rows if r[6]))
