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
SEPARATE = {key('The Daleks'), key('The Gift'), key('The Revenants'), key('Return of the Daleks'), key('The Return of the Daleks'), key('Petrified'), key('Ghosts')}   # Ghosts: The Dude, 25 Dec 2026, 10:39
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
    if b['v2'].get('mentionedIn'):   # an unseen event that another story only mentions is never a beat of that story (The Dude, 24 Dec 2026): it is a story of its own
        groups.setdefault((b['_s'], k, 'mentioned', b['_doc']), []).append(b); continue
    sub = (b['_doc'], b['v2'].get('media')) if k in SEPARATE else None
    fs = fam_of[(b['_s'], k)] - {None, 'None'}
    f = family(b['v2'].get('media'))
    if f == 'Prose' and fs & {'Novel', 'Short story'}:
        f = 'Novel' if 'Novel' in fs else 'Short story'
    if f in (None, 'None'):
        same = [x for x in beats if x['_s'] == b['_s'] and key(x['title']) == k and x['_doc'] == b['_doc'] and x['v2'].get('media') not in (None, 'None')]
        CATM = {'tv': 'TV', 'audio': 'Audio', 'comic': 'Comic', 'novel': 'Novel', 'short': 'Short story', 'game': 'Interactive', 'mini': 'Video', 'stage': 'Live'}
        f = family(same[0]['v2'].get('media')) if same else (CATM.get(b.get('category')) or (sorted(fs)[0] if fs else 'None'))
    groups.setdefault((b['_s'], k, sub, f), []).append(b)
counter = collections.Counter(); rows = []; cross = []
# Persistent registries (The Dude, 19 Dec 2026): IDs are allocated once and never change when this script is rerun.
MIG = os.environ.get('GL_MIG_DIR') or (ROOT + '/docs/migration')   # tests point this at a temporary copy
def load(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig'))) if os.path.exists(p) else []
story_reg = {r['match key']: r for r in load(MIG + '/story_ids_v1.csv')}
beat_reg = {r['legacy beat id']: r for r in load(MIG + '/beat_ids_v1.csv')}
next_story = collections.Counter()
for r in story_reg.values(): next_story[r['story id'].split('-')[0]] = max(next_story[r['story id'].split('-')[0]], int(r['story id'].split('-')[1]))
next_beat = max([int(r['beat id'].split('-')[1]) for r in beat_reg.values()] or [0])
new_story = []; new_beat = []; drift = []
for (s, k, sub, fam), bl in groups.items():
    counter[s] += 1
    mkey = '|'.join([s, k, str(sub), fam])
    known = collections.Counter(beat_reg[b['id']]['story id'] for b in bl if b['id'] in beat_reg and beat_reg[b['id']]['story id'] != (b['v2'].get('mentionedIn') or {}).get('storyId'))
    if known: sid = known.most_common(1)[0][0]     # the story its beats already belong to (a story keeps its ID when other beats are dropped or its grouping key changes)
    elif mkey in story_reg and not story_reg[mkey]['status'].startswith('retired'): sid = story_reg[mkey]['story id']
    else:
        if mkey in story_reg:   # a retired story's match key never resolves to its old ID: the retired row is kept under a different key and a fresh ID is allocated (reviewer, PR 132)
            old_row = story_reg.pop(mkey); old_row['match key'] = mkey + '|retired ' + old_row['story id']; story_reg[old_row['match key']] = old_row   # the persisted key changes too, so the CSV never holds two rows with one key
        next_story[s] += 1; sid = '%s-%05d' % (s, next_story[s])
        title0 = collections.Counter(b['title'] for b in bl).most_common(1)[0][0]
        story_reg[mkey] = {'story id': sid, 'series': s, 'display title': title0, 'match key': mkey, 'status': 'active', 'allocated': '19 Dec 2026'}; new_story.append(sid)
    docs = sorted({b['_doc'] for b in bl}); core = sorted({b['_doc'] for b in bl if not b['v2'].get('mergedFootnoteFrom')}); media = sorted({str(b['v2'].get('media')) for b in bl})
    multi = any(b['v2'].get('multiDoctorStory') for b in bl)
    flag = ''
    nm = set(media) - {'None'}
    if 'Prose' in nm and nm & {'Novel', 'Short story'}: nm.discard('Prose')   # Prose is merged into Novel or Short story (The Dude, 19 Dec 2026)
    if len(core) > 1 and (s, k) not in CHECKED and k not in MULTI and k not in DIVERGENT and not multi:
        flag = 'same title and medium, several Doctors, not marked multi-Doctor: check'
    rows.append([sid, next((r['display title'] for r in story_reg.values() if r['story id'] == sid), story_reg.get(mkey, {}).get('display title', '')), s, len(bl), '; '.join(docs), '; '.join(media), flag])
    for b in bl:
        old = beat_reg.get(b['id'])
        if old and b['v2'].get('mentionedIn') and old['story id'] == b['v2']['mentionedIn'].get('storyId'): old['story id'] = sid   # leaves the story that mentions it, once (logged in identity_changes_v1.csv)
        if old:
            if old['story id'] != sid: drift.append([b['id'], old['story id'], sid]); sid_use = old['story id']
            else: sid_use = sid
            btid = old['beat id']
        else:
            next_beat += 1; btid = 'BT-%06d' % next_beat; sid_use = sid
            beat_reg[b['id']] = {'beat id': btid, 'legacy beat id': b['id'], 'story id': sid, 'file': b['_f'], 'title at allocation': b['title'], 'allocated': '19 Dec 2026'}; new_beat.append(btid)
        cross.append([b['id'], b['_f'], b['title'], sid_use, btid])
live_sids = {c[3] for c in cross}   # a story whose beats were all dropped is retired; its ID is never reused (reviewer, PR 132)
for r in story_reg.values(): r['status'] = 'active' if r['story id'] in live_sids else 'retired (no beats left; ID never reused)'
with open(MIG + '/story_ids_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['story id', 'series', 'display title', 'match key', 'status', 'allocated'], lineterminator='\n'); w.writeheader(); w.writerows(story_reg.values())
with open(MIG + '/beat_ids_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['beat id', 'legacy beat id', 'story id', 'file', 'title at allocation', 'allocated', 'status'], lineterminator='\n'); w.writeheader()
    live = {b['id'] for b in beats}
    for r in beat_reg.values(): r['status'] = 'active' if r['legacy beat id'] in live else 'retired (dropped from data; ID never reused)'
    w.writerows(beat_reg.values())
with open(MIG + '/identity_drift_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['legacy beat id', 'story id in the registry (kept)', 'story id the grouping now gives']); w.writerows(drift)
os.makedirs(MIG, exist_ok=True)
with open(MIG + '/story_register_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['story id (provisional)', 'story title', 'series', 'beats', 'Doctors or groups', 'media', 'check']); w.writerows(rows)
with open(MIG + '/beat_story_crosswalk_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['beat id (legacy)', 'file', 'beat title', 'story id', 'beat id (new)']); w.writerows(cross)
with open(MIG + '/story_register_check_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['story id (provisional)', 'story title', 'series', 'beats', 'Doctors or groups', 'media', 'check']); w.writerows([r for r in rows if r[6]])
print('new story IDs', len(new_story), 'new beat IDs', len(new_beat), 'drift', len(drift))
print(len(beats), 'beats ->', len(rows), 'stories', dict(counter), 'flagged', sum(1 for r in rows if r[6]))
