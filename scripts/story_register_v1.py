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
# The Dude's rulings (19 Dec 2026): these stories have several Doctors (multi-Doctor); these titles are several unrelated stories, one per Doctor and medium
MULTI = {key(t) for t in ['Five Card Draw', "The Juror's Story", 'Heart of TARDIS', 'All-Consuming Fire', 'The Forgotten', 'The Eight Doctors',
        'That Time I Nearly Destroyed the World Whilst Looking for a Dress', 'Categorical Imperative', 'Birth of a Renegade']}
SEPARATE = {key('The Daleks'), key('The Gift'), key('The Revenants'), key('Return of the Daleks'), key('The Return of the Daleks')}
DIVERGENT = {key(t) for t in ['The Ultimate Adventure', 'The Star Beast', 'Human Nature', 'The Lodger', 'Shada']}
# Stories already checked (docs/migration/story_checks_v1.csv): the flag below never fires on them again. Add a row there when a story has been checked.
CHECKED = {(r['series'], key(r['story title'])) for r in csv.DictReader(open(ROOT + '/docs/migration/story_checks_v1.csv', encoding='utf-8-sig'))} if os.path.exists(ROOT + '/docs/migration/story_checks_v1.csv') else set()
groups = collections.OrderedDict()
def family(m):
    return {'Prose': 'Prose', 'Novel': 'Novel', 'Short story': 'Short story', 'Video': 'Video', 'TV': 'TV'}.get(m, m)
# A story is one title in one medium: the same title in a different medium is a different story (The Dude, 19 Dec 2026).
# Prose beats join the Novel or Short story of the same title when there is one; a beat with no medium joins the group of the same title and file.
fam_of = {}
for b in beats:
    fam_of.setdefault((b['_s'], key(b['title'])), set()).add(family(b['v2'].get('media')))
for b in beats:
    k = key(b['title'])
    sub = (b['_doc'], b['v2'].get('media')) if k in SEPARATE else None
    fs = fam_of[(b['_s'], k)] - {None, 'None'}
    f = family(b['v2'].get('media'))
    if f == 'Prose' and fs & {'Novel', 'Short story'}:
        f = 'Novel' if 'Novel' in fs else 'Short story'
    if f in (None, 'None'):
        same = [x for x in beats if x['_s'] == b['_s'] and key(x['title']) == k and x['_doc'] == b['_doc'] and x['v2'].get('media') not in (None, 'None')]
        f = family(same[0]['v2'].get('media')) if same else (sorted(fs)[0] if fs else 'None')
    groups.setdefault((b['_s'], k, sub, f), []).append(b)
counter = collections.Counter(); rows = []; cross = []
for (s, k, sub, fam), bl in groups.items():
    counter[s] += 1; sid = '%s-%05d' % (s, counter[s])
    docs = sorted({b['_doc'] for b in bl}); core = sorted({b['_doc'] for b in bl if not b['v2'].get('mergedFootnoteFrom')}); media = sorted({str(b['v2'].get('media')) for b in bl})
    multi = any(b['v2'].get('multiDoctorStory') for b in bl)
    flag = ''
    nm = set(media) - {'None'}
    if 'Prose' in nm and nm & {'Novel', 'Short story'}: nm.discard('Prose')   # Prose is merged into Novel or Short story (The Dude, 19 Dec 2026)
    if len(core) > 1 and (s, k) not in CHECKED and k not in MULTI and k not in DIVERGENT and not multi:
        flag = 'same title and medium, several Doctors, not marked multi-Doctor: check'
    titles = collections.Counter(b['title'] for b in bl)
    rows.append([sid, titles.most_common(1)[0][0], s, len(bl), '; '.join(docs), '; '.join(media), flag])
    for b in bl: cross.append([b['id'], b['_f'], b['title'], sid])
os.makedirs(ROOT + '/docs/migration', exist_ok=True)
with open(ROOT + '/docs/migration/story_register_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['story id (provisional)', 'story title', 'series', 'beats', 'Doctors or groups', 'media', 'check']); w.writerows(rows)
with open(ROOT + '/docs/migration/beat_story_crosswalk_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id (legacy)', 'file', 'beat title', 'story id (provisional)']); w.writerows(cross)
with open(ROOT + '/docs/migration/story_register_check_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['story id (provisional)', 'story title', 'series', 'beats', 'Doctors or groups', 'media', 'check']); w.writerows([r for r in rows if r[6]])
print(len(beats), 'beats ->', len(rows), 'stories', dict(counter), 'flagged', sum(1 for r in rows if r[6]))
