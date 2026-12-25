import os
"""Build the version 2 working JSON files from the staged master beats.
Run from /home/claude/af_wt:  python3 /home/claude/eyespider_scripts/build_v2.py
Reads: docs/eyespider_combined_list/master_story_list_v0.1.0.csv, master_beats_v0.1.0.csv, data/*.json, first-pass CSVs.
Writes: data_v2/doctor_01..15.json, spinoffs.json, variants_apocrypha.json, manifest.json, README.md
"""
import csv, re, glob, json, os
from collections import defaultdict, Counter

REPO = os.environ.get('GL_REPO', '/home/claude/af_wt').rstrip('/') + '/'
D = REPO + 'docs/eyespider_combined_list/'
OUT = REPO + 'data/'
os.makedirs(OUT, exist_ok=True)
M = list(csv.DictReader(open(D + 'master_story_list_v0.1.0.csv', encoding='utf-8-sig')))
S = list(csv.DictReader(open(D + 'master_beats_v0.1.0.csv', encoding='utf-8-sig')))
assert len(M) == len(S) == 7064
ORDN = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh', 'Twelfth', 'Thirteenth', 'Fourteenth', 'Fifteenth']
SUF = ['st', 'nd', 'rd'] + ['th'] * 12
LABEL = {ORDN[i] + ' Doctor': '%d%s Doctor' % (i + 1, SUF[i]) for i in range(15)}
FILE_OF = {'%d%s Doctor' % (i + 1, SUF[i]): i + 1 for i in range(15)}
FILE_OF.update({'War Doctor': 9, 'Fugitive Doctor': 13})
SPIN = {'Sarah Jane Smith', 'Torchwood', 'UNIT', 'Gallifrey', 'Bernice Summerfield', "Companions' adventures", 'Rose Tyler', 'Adric', 'Memory Tardis (Tales of the Tardis)', 'K9 (Australian series)'}
CODE = {'%02d' % (i + 1): ORDN[i] + ' Doctor' for i in range(15)}
CODE.update({'WD': 'War Doctor', 'FD': 'Fugitive Doctor'})
ORDLAB = list(LABEL.values())


def remap(v):  # the app's legacy y remap, applied to non-conformed sources
    v = float(v)
    if v >= 16.0: return v - 19.0
    if v >= 15.0: return v - 17.0
    if 14.0 <= v < 15.0: return v - 1.0
    return v


def fnum(v):
    try: return float(v)
    except Exception: return None


def jdoc_file(path):
    return int(re.search(r'doctor_(\d+)\.json', path).group(1))

# old JSON beats, with file and conformed flag
OLDHDR = {}
JB = {}      # id -> list of (file, beat)  (ids can repeat across files)
for f in sorted(glob.glob(REPO + 'data/archive_v1/doctor_*.json')) + [REPO + 'data/archive_v1/spinoffs.json']:
    d = json.load(open(f, encoding='utf-8'))
    name = os.path.basename(f)
    OLDHDR[name] = {k: v for k, v in d.items() if k != 'beats'}
    conf = str(d.get('datasetType', '')).lower() in ('conformed', 'test')
    for i, b in enumerate(d['beats']):
        JB.setdefault(b['id'], []).append((name, b, conf, i))
# first-pass rows (latest version per Doctor code)
latest = {}
for f in glob.glob(REPO + 'exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv'):
    m = re.search(r'doctor_(\w+?)_first_pass_v(\d+)\.csv', f)
    if m and (m.group(1) not in latest or int(m.group(2)) > latest[m.group(1)][0]): latest[m.group(1)] = (int(m.group(2)), f)
FPR = {}
for k, (v, f) in latest.items():
    for r in csv.DictReader(open(f, encoding='utf-8-sig')):
        r['_doc'] = CODE.get(k, k); FPR.setdefault(r['source_id'], r)

# ---- Placement flag (The Dude, 16 Dec 2026): 'default' = a generic, unnamed or band-wide placement; 'deliberate' = a named place at the band's own scale.
# The interface may add a little visual wobble to default placements only; the data y never changes.
import re as _re
_GENERIC = {'london','greater london','england','outer solar system','alien world / space','alien world / space (unnamed)','unspecified','earth','deep space','space','unnamed planet','unnamed location','unnamed island','unnamed alien world','spacecraft','unknown','earth orbit','solar system','time vortex','the solar system'}
def _placement(b):
    loc = str(b.get('location') or '')
    if 'inferred: ' in loc: return 'default', 'location is an inferred typical placement'
    core = _re.sub(r'\[[^\]]*\]', '', loc)
    core = _re.sub(r'\([^)]*\)', '', core).strip(' .,;').lower()
    core = core.split(' \u2014 ')[-1].strip() if core.startswith(('earth \u2014','greater london \u2014','england \u2014')) and core.split(' \u2014 ')[-1].strip() in _GENERIC else core
    if core in _GENERIC: return 'default', 'generic place name "%s"' % core
    if _re.match(r'^(an? )?unnamed\b|^unspecified\b|^unknown\b', core): return 'default', 'unnamed place'
    return 'deliberate', 'named place'
PLACEMENT_ROWS = []
REMOVED = {r['beat id'] for r in csv.DictReader(open(D + 'removed_json_beats_provenance_v1.csv', encoding='utf-8-sig'))}

CAT = {'Audio': 'audio', 'Comic': 'comic', 'Short story': 'short', 'Prose': 'novel', 'Novel': 'novel', 'TV': 'tv', 'Interactive': 'game', 'Other': 'untelevised', 'Video': 'mini', 'Live': 'stage'}
JC2CAT = {'novel': 'novel', 'prose': 'novel', 'audio': 'audio', 'comic': 'comic', 'game': 'game', 'tv': 'tv', 'live': 'stage', 'other': 'untelevised'}


def route(group, doc_label):
    """(file name, doctor label) for a master group"""
    if group in LABEL: return 'doctor_%02d.json' % FILE_OF[LABEL[group]], LABEL[group]
    if group == 'War Doctor': return 'doctor_09.json', 'War Doctor'
    if group == 'Fugitive Doctor': return 'doctor_13.json', 'Fugitive Doctor'
    if group in SPIN: return 'spinoffs.json', group
    return 'variants_apocrypha.json', group


VARIANT_GROUPS = {m['order_group'] for m in M} - set(LABEL) - SPIN - {'War Doctor', 'Fugitive Doctor'}
used_ids = set()
used_json = set()   # (file,id,index) of old beats used as a base
out = defaultdict(list)   # file -> list of (sortkey, beat)
stats = Counter()


def uniq(i, suffix):
    if i not in used_ids: used_ids.add(i); return i
    j = i + '/' + suffix
    n = 2
    while j in used_ids: j = '%s/%s-%d' % (i, suffix, n); n += 1
    used_ids.add(j); return j


CONF = {'existing': None, 'existing (lead only)': 'lead only', 'matched': 'matched, not verified', 'interpolated': 'interpolated', 'inferred': 'inferred', 'placeholder': 'placeholder', 'researched': 'researched, one wiki page'}


def status_class(s):
    s = s.strip()
    return s.split(':')[0] if s.split(':')[0] in CONF else 'inferred'


rowbeat = {}
for idx, (m, s) in enumerate(zip(M, S)):
    assert m['order_group'] == s['order_group'] and m['order_position'] == s['order_position']
    group = m['order_group']; fname, dlabel = route(group, m['doctor'])
    ids = [i for i in re.split(r'[;\s]+', s['source_ids']) if i]
    base = None; src = s['beat_source']
    jhit = [(i, JB[i]) for i in ids if i in JB]
    if src == 'existing JSON beat' and jhit:
        # prefer an old beat from the same Doctor's file when the id exists in several files
        i, lst = jhit[0]
        pick = [x for x in lst if x[0] == fname] or lst
        name, ob, conf, pos = pick[0]
        b = json.loads(json.dumps(ob)); used_json.add((name, i, pos))
        if not conf and 'y' in b and b['y'] is not None and name != 'spinoffs.json': b['y'] = round(remap(b['y']), 4)
        if not conf and b.get('category') == 'short':   # legacy short = screen mini episode (the app showed it as mini)
            b['category'] = 'mini'; b['flags'] = ['mini' if x == 'short' else x for x in b.get('flags', [])]; stats['legacy short -> mini'] += 1
        oldid = b['id']
        stats['base: existing JSON beat'] += 1
    elif src == 'first-pass row' and ids and ids[0] in FPR:
        r = FPR[ids[0]]; oldid = r['source_id']
        b = {'id': oldid, 'era': '', 'title': m['title'], 'location': r['location'], 'year': fnum(r['year']), 'yearLabel': r['yearLabel'], 'y': fnum(r['y']), 'transit': r['transit'] or None, 'category': None}
        fl = [x for x in r['flags'].split(';') if x]
        b['_fl'] = fl
        stats['base: first-pass row'] += 1
    else:
        oldid = 'V2-%s-%04d' % (re.sub(r'[^A-Za-z0-9]+', '', group)[:6].upper(), int(m['order_position']))
        b = {'id': oldid, 'era': '', 'title': m['title']}
        stats['base: new beat'] += 1
    b['id'] = uniq(b['id'], 'r%s' % m['order_position'] + re.sub(r'[^A-Za-z0-9]+', '', group)[:4])
    if b['id'] != oldid: stats['id suffixed (shared source)'] += 1
    if src == 'existing JSON beat' and b.get('doctor') and b['doctor'] != dlabel and group in LABEL:
        stats['doctor label changed to the master row'] += 1
    b['title'] = b.get('title') or m['title']
    # doctor / series label
    if fname == 'spinoffs.json' or fname == 'variants_apocrypha.json':
        b['series'] = dlabel
        if fname == 'variants_apocrypha.json': b['doctor'] = dlabel
        else: b.pop('doctor', None)
    else:
        b['doctor'] = dlabel
    # category
    cat = b.get('category') or CAT.get(m['media'])
    if not cat:
        mm = (m.get('my_media') or '').split(';')[0].strip().lower()
        cat = JC2CAT.get(mm) or {'novel': 'novel'}.get(mm) or 'untelevised'
    b['category'] = cat
    # era
    if not b.get('era'):
        pub = (m.get('eyespider_publication') or '').strip()
        b['era'] = m['media'] + (' • ' + pub if pub else '')
    # location and date from the staged pass
    lcl = status_class(s['location_status']); dcl = status_class(s['date_status'])
    if lcl != 'existing' or not b.get('location'):
        b['location'] = s['location']; b['y'] = fnum(s['y'])
        if s['transit']: b['transit'] = s['transit']
    if dcl != 'existing' or b.get('year') is None:
        b['year'] = fnum(s['year'])
        yl = s['yearLabel']
        if dcl == 'matched': yl = '~%d CE (matched from %s; not verified)' % (round(fnum(s['year'])), s['date_source'])
        b['yearLabel'] = yl
    for k in ('transit',):
        if not b.get(k): b.pop(k, None)
    # confidence labels
    for fld, cl in (('locationConfidence', lcl), ('dateConfidence', dcl)):
        lab = CONF[cl]
        if lab is None:
            if fld not in b: b[fld] = 'unrated'
        else: b[fld] = lab
    fl = list(b.get('flags') or [])
    for x in b.pop('_fl', []):
        if x not in fl: fl.append(x)
    if cat not in fl: fl.insert(0, cat)
    b['flags'] = fl
    b['v2'] = {'masterRow': s['master_row'], 'masterGroup': group, 'masterOrder': int(m['order_position']), 'media': m['media'],
               'beatSource': {'existing JSON beat': 'existing JSON beat', 'first-pass row': 'first-pass row', 'new beat (no JSON beat or first-pass row)': 'new beat'}[src],
               'sourceIds': ids, 'locationStatus': s['location_status'], 'locationSource': s['location_source'], 'dateStatus': s['date_status'], 'dateSource': s['date_source']}
    if s['notes']: b['v2']['notes'] = s['notes']
    if 'low confidence' in s['notes']: b['v2']['lowConfidence'] = True
    if m['multi_doctor_story'] == 'yes': b['v2']['multiDoctorStory'] = True
    if m['needs_new_beat'].lower().startswith('y'): b['v2']['newBeat'] = True
    b = {k: v for k, v in b.items() if v is not None and v != '' and v != []}
    rowbeat[idx] = b
    out[fname].append(((int(FILE_OF.get(dlabel, 0)) if False else 0, idx, 0), b))

# carry every old JSON beat not used as a base, so nothing is lost
import os
# Fixed Vortex point per Doctor key for the typical-placement proxy (The Dude, 16 Dec 2026; fixed table, so it does not depend on the order beats are met): band -3, from -3.99 in steps of 0.02
TYPICAL_ORDER = ['1st Doctor','2nd Doctor','3rd Doctor','4th Doctor','5th Doctor','6th Doctor','7th Doctor','8th Doctor','War Doctor','9th Doctor','10th Doctor','11th Doctor','12th Doctor','13th Doctor','Fugitive Doctor','14th Doctor','15th Doctor','','Alternative first Doctor','Alternative ninth Doctor','Alternative third Doctor','Cinematic Doctor (Peter Cushing)','Doctor of War','Future Merlin Doctor','Future Variant','Meta-Crisis Doctor','Other alternative realities and divergent timelines','Other potential future Doctors','Pragmatic future Doctor','Shalka Doctor','The Curator','The Valeyard','Theatrical future Doctors','Unbound Doctor','apocrypha']
TYPICAL_Y = {n: round(-3.99 + 0.02 * i, 3) for i, n in enumerate(TYPICAL_ORDER)}
DROP_NEW = {r['beat id'] for r in csv.DictReader(open(D + 'dropped_new_beats_v1.csv', encoding='utf-8-sig'))} if os.path.exists(D + 'dropped_new_beats_v1.csv') else set()
DROPPED = {r['beat id'] for r in csv.DictReader(open(D + 'dropped_old_beats_v1.csv', encoding='utf-8-sig'))}
GONE = DROPPED | DROP_NEW   # side files (pass 2 fills, cast, status, AHistory dates, corrections) may still name a dropped beat; those rows are skipped, not an error
carried = 0
for i, lst in JB.items():
    for (name, ob, conf, pos) in lst:
        if (name, i, pos) in used_json: continue
        if i in DROPPED: continue
        b = json.loads(json.dumps(ob))
        if not conf and 'y' in b and b['y'] is not None and name != 'spinoffs.json': b['y'] = round(remap(b['y']), 4)
        if not conf and b.get('category') == 'short':
            b['category'] = 'mini'; b['flags'] = ['mini' if x == 'short' else x for x in b.get('flags', [])]; stats['legacy short -> mini'] += 1
        # find the master row that lists this id, if any
        row = next((k for k, s in enumerate(S) if i in re.split(r'[;\s]+', s['source_ids'])), None)
        b['id'] = uniq(b['id'], 'c')
        if row is not None and 'UNRESOLVED' in S[row].get('notes', ''): b['note'] = (b.get('note', '') + ' ' + S[row]['notes'][S[row]['notes'].index('UNRESOLVED'):]).strip()
        if i == 'COM-7-DWM20':  # The Mark of Mandragora (DWM): setting from the Tardis Fandom page (The Dude, 13 Dec 22:34)
            b.update(location='London (1999)', y=1.45, year=1999, yearLabel='1999 CE (setting stated on the page; DWM 170-172)', locationConfidence='researched, one wiki page', dateConfidence='researched, one wiki page')
            b['note'] = (b.get('note', '') + ' Location and date from the Tardis Fandom page; y is the median of existing London beats (1.45), not a measured value.').strip()
        for fld in ('locationConfidence', 'dateConfidence'):
            if fld not in b: b[fld] = 'unrated'
        b['v2'] = {'beatSource': 'carried JSON beat (extra beat of a story, kept as it was)', 'sourceIds': [i], 'locationStatus': 'existing', 'locationSource': 'JSON beat ' + i, 'dateStatus': 'existing', 'dateSource': 'JSON beat ' + i}
        if i == 'COM-7-DWM19':  # Distractions: the Tardis Fandom page gives no story date
            b['yearLabel'] = '1990 CE (inherited from the old beat; unverified plotting proxy, the page gives Distractions no story date)'; b['dateConfidence'] = 'unverified plotting proxy'
            b['v2']['dateStatus'] = 'existing (unverified plotting proxy)'; b['v2']['dateSource'] = 'JSON beat COM-7-DWM19; Tardis Fandom page, Distractions (comic story), gives no story date'
        if i == 'COM-7-DWM20': b['v2'].update(locationStatus='researched: one wiki page', locationSource='Tardis Fandom page, The Mark of Mandragora (comic story)', dateStatus='researched: one wiki page', dateSource='Tardis Fandom page, The Mark of Mandragora (comic story)')
        if row is not None: b['v2']['masterRow'] = S[row]['master_row']; b['v2']['masterGroup'] = S[row]['order_group']
        # file: where the master row lives, else the old file
        lab = b.get('doctor')
        if lab in FILE_OF: fname = 'doctor_%02d.json' % FILE_OF[lab]
        elif lab in VARIANT_GROUPS: fname = 'variants_apocrypha.json'
        elif lab in SPIN or b.get('series') in SPIN or name == 'spinoffs.json': fname = 'spinoffs.json'
        elif row is not None: fname, _ = route(S[row]['order_group'], '')
        else: fname = name
        if row is not None:  # a carried beat folded into a row on another Doctor moves to that row's file and takes its label
            rf, rl = route(S[row]['order_group'], '')
            if rf != fname:
                fname = rf; stats['carried beats moved to their row\'s file'] += 1
                if rf in ('spinoffs.json', 'variants_apocrypha.json'):
                    b['series'] = rl
                    if rf == 'variants_apocrypha.json': b['doctor'] = rl
                    else: b.pop('doctor', None)
                else: b['doctor'] = rl
        # beats moved to the variants or spin-off file keep their own doctor label
        out[fname].append(((0, row if row is not None else 10 ** 6, 1), b)); carried += 1
stats['carried JSON beats'] = carried

# foes added by The Dude (13 Dec 22:51)
FOES = list(csv.DictReader(open(D + 'foes_additions_v1.csv', encoding='utf-8-sig')))
_seen = set()
for fr in FOES:
    hit = [b for _, b in out[fr['v2 file']] if b['id'] == fr['beat id']]
    assert len(hit) == 1, fr['beat id']
    hit[0]['foes'] = fr['foes']; hit[0]['v2']['foesSource'] = fr['source']; _seen.add(fr['beat id'])
stats['foes added'] = len(_seen)
# write files
hdr_label = {i + 1: '%d%s Doctor' % (i + 1, SUF[i]) for i in range(15)}
manifest = []
total = 0
# ---- date and location pass 2 (build guide 7.54): fills and no-source statuses are read from CSV; the build is the only writer ----
POOL_LOC = ('inferred', 'placeholder', 'matched', 'existing (lead only)')
POOL_DATE = ('inferred', 'placeholder', 'interpolated', 'matched', 'no date available')
def in_pool(b, field):
    v = b.get('v2', {})
    if field == 'location': return status_class(v.get('locationStatus', '')) in POOL_LOC or (v.get('locationStatus', '') or '').startswith('no ')
    return status_class(v.get('dateStatus', '')) in POOL_DATE or 'proxy' in (b.get('yearLabel') or '').lower() or 'placeholder' in (b.get('yearLabel') or '').lower()
P2F = D + 'pass2_fills_v1.csv'
p2_applied = Counter() if 'collections' in globals() else __import__('collections').Counter()
if os.path.exists(P2F):
    allb = {b['id']: b for fn in out for _, b in out[fn]}
    seen = set()
    P2FR = list(csv.DictReader(open(P2F, encoding='utf-8-sig')))
    if os.path.exists(D + 'pass2_fills_chas_v1.csv'): P2FR += list(csv.DictReader(open(D + 'pass2_fills_chas_v1.csv', encoding='utf-8-sig')))
    for r in P2FR:
        if r['beat id'] in GONE: continue
        b = allb.get(r['beat id']); assert b is not None, 'pass 2 fill for an unknown beat ' + r['beat id']
        fld = r['field']; assert fld in ('location', 'date'), fld
        assert (r['beat id'], fld) not in seen, 'two pass 2 fills for ' + r['beat id'] + ' ' + fld; seen.add((r['beat id'], fld))
        assert in_pool(b, fld), 'pass 2 fill on a beat/field that is not in the pool: %s %s' % (r['beat id'], fld)
        fz = r['fuzzy'].strip().lower() == 'yes'
        stat = 'pass 2%s: %s' % (' fuzzy' if fz else '', r['source'])
        ref = '%s | listing: %s | level %s | %s' % (r['source'], r['listing'], r['level'], r['locator'])
        if fld == 'location':
            b['location'] = r['location']; b['y'] = float(r['y']); b['locationConfidence'] = 'pass 2' + (' fuzzy' if fz else '') + ' (' + r['source'] + ')'
            b['v2']['locationStatus'] = stat; b['v2']['locationSource'] = ref
            if r['band basis']: b['v2']['bandBasis'] = r['band basis']
        else:
            b['year'] = float(r['year']) if '.' in r['year'] else int(r['year']); b['yearLabel'] = r['yearLabel']; b['dateConfidence'] = 'pass 2' + (' fuzzy' if fz else '') + ' (' + r['source'] + ')'
            b['v2']['dateStatus'] = stat; b['v2']['dateSource'] = ref
        if r['note']: b['v2']['notes'] = (b['v2'].get('notes', '') + '; ' if b['v2'].get('notes') else '') + r['note']
        p2_applied[fld + (' fuzzy' if fz else '')] += 1
P2N = D + 'pass2_nosource_v1.csv'
if os.path.exists(P2N):
    allb = {b['id']: b for fn in out for _, b in out[fn]}
    for r in csv.DictReader(open(P2N, encoding='utf-8-sig')):
        if r['beat id'] in GONE: continue
        b = allb.get(r['beat id']); assert b is not None, 'pass 2 status for an unknown beat ' + r['beat id']
        assert r['status'] in ('unsourced after pass 2', 'wiki not checked (rate limit)'), r['status']
        assert in_pool(b, r['field']), 'pass 2 status on a field not in the pool: %s %s' % (r['beat id'], r['field'])
        b['v2'].setdefault('pass2', {})[r['field']] = r['status']; p2_applied['status ' + r['status']] += 1
print('pass 2', dict(p2_applied))
# beat-level corrections and added beats from the Third Doctor inventory PR #12 (re-entered on version 2, The Dude 13 Dec 23:57)
# Date precision (The Dude, 15 Dec 2026): say how precise each date really is, so a year is never read as a month or day.
# day / month / year / approximate; v2.dateOffsetDerived marks a decimal that is only a sort offset inside the year.
import re as _re
_MON = r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\.?'
def date_precision(b):
    _f = (b.get('v2') or {}).get('datePrecisionForced')
    if _f: return _f   # set by a correction row with a stated reason
    lab = str(b.get('yearLabel') or ''); main = lab.split('(')[0]
    inner = ' '.join(_re.findall(r'\(([^)]*)\)', lab)) if _re.search(r'infobox|setting', lab, _re.I) else ''
    for txt in (main, inner):
        if _re.search(r'\b\d{1,2}(?:st|nd|rd|th)?(?:[-–]\d{1,2})?\s+' + _MON + r'\b|\b' + _MON + r'\s+\d{1,2}(?:st|nd|rd|th)?\b(?!\s*\d{3})', txt): return 'day'
    for txt in (main, inner):
        if _re.search(r'\b' + _MON + r'\b', txt) and _re.search(r'\b\d{3,4}\b', txt): return 'month'
    if _re.search(r'~|\bc\.|\bcirca\b|approx|\?|\b\d{3,4}s\b|\bcentury\b|\bdecade\b|\bearly\b|\blate\b|\bmid\b', main, _re.I): return 'approximate'
    if _re.search(r'inferr|midpoint|interpolat|placeholder', lab, _re.I): return 'approximate'
    v2 = b.get('v2', {}); st = str(v2.get('dateStatus') or '') + ' ' + str(b.get('dateConfidence') or '')
    if _re.search(r'inferred|interpolated|weak|placeholder|unverified', st, _re.I): return 'approximate'
    try:
        y = float(b['year'])
        if y == int(y) and int(y) % 50 == 0 and not v2.get('dateStatus', '').startswith('sourced'): return 'approximate'
    except Exception: pass
    return 'year'
def apply_precision(bs):
    cnt = Counter()
    for b in bs:
        pr = date_precision(b); b.setdefault('v2', {})['datePrecision'] = pr; cnt[pr] += 1
        try: fr = abs(float(b['year']) - round(float(b['year']))) > 1e-9
        except Exception: fr = False
        b['v2']['dateOffsetDerived'] = bool(fr and pr in ('year', 'approximate'))
    return cnt
PREC = Counter()

# Editor patches are a final overlay. The host, split, corrections and
# owner defaults must exist before a cleared flag can be replayed.
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from editor.chronology import initialize, apply_field, RETIRED, SOURCES
from editor.app import load_beats, resolve, project, FIELDS
DESK = {}
CORR = {}
for r in csv.DictReader(open(D + 'beat_corrections_v1.csv', encoding='utf-8-sig')):
    if r['reason'].startswith('[Desk '):
        if r['field'] not in FIELDS:
            raise ValueError('Unsupported editor field '+r['field'])
        DESK.setdefault(r['beat id'], {})[r['field']] = json.loads(r['new value (JSON)'])
        continue
    CORR.setdefault(r['beat id'], []).append((r['field'], json.loads(r['new value (JSON)'])))
applied_corr = set()
for fn in out:
    for key, b in out[fn]:
        for field, val in CORR.get(b['id'], []):
            if field.startswith('v2.'): b.setdefault('v2', {})[field[3:]] = val   # nested v2 field, e.g. v2.dateSource
            else: b[field] = val
            applied_corr.add(b['id'])
        if b['id'] in CORR: b.setdefault('v2', {})['corrected'] = [f for f, _ in CORR[b['id']]]
# (the assert moved to the write loop: split beats are created later and get their corrections there)
added_slot = Counter()   # (host id, side) -> beats already placed there, so several added beats on one host keep the order of the file
for ab in json.load(open(D + 'added_beats_v1.json', encoding='utf-8')):
    # optional keys (removed before the beat is written): hostBeat = id of the beat it is placed beside (default PDA-37), after = true to sit after the host (default before)
    host_id = ab.pop('hostBeat', 'PDA-37'); after = ab.pop('after', False)
    hosts = [(fn, key) for fn in out for key, b in out[fn] if b['id'] == host_id]
    assert len(hosts) == 1, 'added beat %s: host beat %s not found (or found %d times)' % (ab['id'], host_id, len(hosts))
    host = hosts[0]
    hb = next(b for key, b in out[host[0]] if b['id'] == host_id)
    assert hb['v2'].get('masterRow') == ab['v2']['masterRow'], 'added beat %s: masterRow %r does not match host %s (%r)' % (ab['id'], ab['v2']['masterRow'], host_id, hb['v2'].get('masterRow'))
    n = added_slot[(host_id, bool(after))]; added_slot[(host_id, bool(after))] += 1
    out[host[0]].append(((0, host[1][1], (1 if after else -1) + 0.001 * n), ab)); stats['beats added from PR 12' if host_id == 'PDA-37' else 'beats added beside a host beat'] += 1
# pass 2 cast (build guide 7.54, "Cast in pass 2"): fills friends/foes only where a beat has neither; legacy companions untouched
P2C = D + 'pass2_cast_v1.csv'
if os.path.exists(P2C):
    allb = {b['id']: b for fn in out for _, b in out[fn]}
    seenc = set()
    for r in csv.DictReader(open(P2C, encoding='utf-8-sig')):
        if r['beat id'] in GONE: continue
        b = allb.get(r['beat id']); assert b is not None, 'pass 2 cast for an unknown beat ' + r['beat id']
        assert r['beat id'] not in seenc; seenc.add(r['beat id'])
        assert not b.get('friends') and not b.get('foes'), 'pass 2 cast would overwrite existing friends/foes on ' + r['beat id']
        if r['friends']: b['friends'] = r['friends']
        if r['foes']: b['foes'] = r['foes']
        b['v2']['pass2Cast'] = '%s | listing: %s | level %s | %s' % (r['source'], r['listing'], r['level'], r['locator'])
        p2_applied['cast'] += 1
# AHistory dates (The Dude, 15 Dec 2026: go with AHistory's dates; Power of the Daleks keeps 2120): ahistory_dates_applied_v1.csv, one row per beat
AHD = D + 'ahistory_dates_applied_v1.csv'
if os.path.exists(AHD):
    allb2 = {}
    for fn in out:
        for _, b in out[fn]: allb2.setdefault(b['id'], []).append(b)
    for r in csv.DictReader(open(AHD, encoding='utf-8')):
        if r['beat id'] in GONE: continue
        bl = allb2.get(r['beat id']); assert bl and len(bl) == 1, 'AHistory date for an unknown or duplicated beat ' + r['beat id']
        b = bl[0]; old = b.get('year')
        b['year'] = (float(r['year']) if '.' in r['year'] else int(r['year'])); b['yearLabel'] = '%s (AHistory dating%s)' % (r['ahistory_date_label'], ', arbitrary year' if r['arbitrary'] else '')
        b['dateConfidence'] = 'AHistory'
        b['v2']['dateStatus'] = 'sourced'; b['v2']['dateSource'] = 'AHistory (Parkin and Pearson 2007), %s; basis: %s; The Dude 15 Dec 2026' % (r['footnote_reasoning_kind'], r['basis'])
        b['v2']['dateBeforeAHistory'] = old
        stats['AHistory dates applied'] += 1
P6 = {'m': None}; p6_stats = Counter()
def normalize_multi_doctor_stories(beats):
    """Mark all beats of an identified story, without inferring scene participation."""
    legacy = 'multi-doctor'
    marked = set()
    for beat in beats:
        meta = beat.get('v2') or {}
        flags = beat.get('flags') or []
        if legacy in flags:
            beat['flags'] = [flag for flag in flags if flag != legacy]
            meta = beat.setdefault('v2', {})
            meta['multiDoctorStory'] = True
        if meta.get('multiDoctorStory') is True and meta.get('masterRow'):
            marked.add(meta['masterRow'])
    for beat in beats:
        meta = beat.get('v2') or {}
        if meta.get('masterRow') in marked:
            meta['multiDoctorStory'] = True


doctor_docs = {}
_moves_path = D + 'beat_moves_v1.csv'
_moves_rows = list(csv.DictReader(open(_moves_path, encoding='utf-8-sig'))) if os.path.exists(_moves_path) else []
# Hardening (reviewer, PR 128): reject self-hosted rows and duplicate moved beats; every row must be consumed exactly once (checked after the Doctor files are built)
assert all(r['beat id'] != r['host beat id'] for r in _moves_rows), 'beat_moves_v1.csv: a beat cannot be its own host'
assert len({r['beat id'] for r in _moves_rows}) == len(_moves_rows), 'beat_moves_v1.csv: a beat appears in more than one row'
_moves_done = Counter()
# A beat whose Doctor was corrected goes to that Doctor's file before the move, so it can sit beside its host there (The Dude, 25 Dec 2026, 10:24: Salvation to the Thirteenth Doctor)
_file_of_beat = {b['id']: fn for fn in out for _, b in out[fn]}
_ids_before = sorted(b['id'] for fn in out for _, b in out[fn])
for r in _moves_rows:
    src_f, dst_f = _file_of_beat.get(r['beat id']), _file_of_beat.get(r['host beat id'])
    if not src_f or not dst_f or src_f == dst_f: continue
    hit = next(x for x in out[src_f] if x[1]['id'] == r['beat id'])
    if FILE_OF.get(hit[1].get('doctor')) is None or 'doctor_%02d.json' % FILE_OF[hit[1]['doctor']] != dst_f: continue   # left alone: the move check below reports it
    out[src_f].remove(hit); out[dst_f].append(hit); _file_of_beat[r['beat id']] = dst_f; stats['beats refiled under a corrected Doctor'] += 1   # map kept current, so a refiled beat can host a later row
assert sorted(b['id'] for fn in out for _, b in out[fn]) == _ids_before, 'refiling lost or duplicated a beat'
for fname in sorted(out):
    beats = [b for _, b in sorted(out[fname], key=lambda t: t[0][1:])]
    if fname == 'doctor_01.json' and os.path.exists(D + 'first_doctor_interlude_moves_v1.csv'):
        # The Dude, 14 Dec 2026: John and Gillian stories and solo (blank-cast) First Doctor stories move to the Massacre interlude, after The Massacre.
        mv = {r['beat id']: r['class'] for r in csv.DictReader(open(D + 'first_doctor_interlude_moves_v1.csv', encoding='utf-8-sig'))}
        anchor_id = 'V2-FIRSTD-0397'
        mvorder = {k: i for i, k in enumerate(mv)}
        moved = sorted([x for x in beats if x['id'] in mv], key=lambda x: mvorder[x['id']]); rest = [x for x in beats if x['id'] not in mv]
        pos = next(i for i, x in enumerate(rest) if x['id'] == anchor_id) + 1
        beats = rest[:pos] + moved + rest[pos:]
        for x in moved:
            x['v2']['masterOrderBeforeMove'] = x['v2'].get('masterOrder'); x['v2']['interludeMove'] = mv[x['id']]
            if 'massacre-interlude' not in x['flags']: x['flags'] = list(x['flags']) + ['massacre-interlude']
        k = 0
        for x in beats:
            if x['v2'].get('masterOrder') is not None: k += 1; x['v2']['masterOrder'] = k
        stats['moved to the Massacre interlude'] = len(moved)
    if os.path.exists(D + 'beat_moves_v1.csv'):
        # Owner-directed placement inside a Doctor's file: beat_moves_v1.csv (beat id, host beat id, side before or after, reason). Moves apply in file order; the beat and its host must be in the same file.
        for r in _moves_rows:
            ids_ = [x['id'] for x in beats]
            if r['beat id'] not in ids_: continue
            _moves_done[r['beat id']] += 1
            assert r['host beat id'] in ids_, 'beat move %s: host %s is not in %s' % (r['beat id'], r['host beat id'], fname)
            assert r['side'] in ('before', 'after'), 'beat move %s: side must be before or after' % r['beat id']
            mv_b = beats.pop(ids_.index(r['beat id']))
            hi_ = [x['id'] for x in beats].index(r['host beat id']) + (1 if r['side'] == 'after' else 0)
            mv_b['v2']['masterOrderBeforeMove'] = mv_b['v2'].get('masterOrder'); mv_b['v2']['placedBeside'] = '%s %s (%s)' % (r['side'], r['host beat id'], r['reason'])
            beats.insert(hi_, mv_b); stats['beats moved beside a host (beat_moves_v1.csv)'] += 1
    if fname == 'doctor_08.json' and os.path.exists(D + 'eighth_timeline_v1.csv'):
        # The Dude, 14 Dec 2026: Eighth Doctor chronology follows build guide 7.8 (two timelines): shared opening, then Timeline A, then Timeline B (the trunk).
        tlr = {r['beat id']: r for r in csv.DictReader(open(D + 'eighth_timeline_v1.csv', encoding='utf-8-sig'))}
        rank = {'shared': 0, 'A': 1, 'B': 2}
        assert all(x['id'] in tlr for x in beats), 'Eighth Doctor beat missing from eighth_timeline_v1.csv'
        endA = lambda x: 1 if tlr[x['id']]['timeline'] == 'A' and re.search(r'Gallifrey Chronicles|Curse of Fatal Death|Scream of the Shalka', x['title']) else 0   # Timeline A ends with The Gallifrey Chronicles and its two endings
        beats = sorted(beats, key=lambda x: (rank[tlr[x['id']]['timeline']], endA(x)))   # stable: keeps the old relative order inside each block
        for x in beats:
            r = tlr[x['id']]; x['v2']['masterOrderBeforeTimelineSplit'] = x['v2'].get('masterOrder')
            x['v2']['eighthTimeline'] = r['timeline']; x['v2']['eighthTimelineRule'] = r['rule'] + ('; ' + r['note'] if r['note'] else '')
            fl = 'eighth-timeline-' + r['timeline']
            if fl not in x['flags']: x['flags'] = list(x['flags']) + [fl]
        k = 0
        for x in beats:
            if x['v2'].get('masterOrder') is not None: k += 1; x['v2']['masterOrder'] = k
        # Timeline A is a divergent branch for the viewer and for Zoom (The Dude, 14 Dec 2026 16:20): branchId eighth-A (replaces the legacy 8th-eda), branching from the last beat of the shared opening
        last_shared = [x for x in beats if tlr[x['id']]['timeline'] == 'shared'][-1]
        first_a = True
        for x in beats:
            if tlr[x['id']]['timeline'] == 'A':
                if x.get('branchId') and x['branchId'] != '8th-eda': continue
                x['v2']['legacyBranchId'] = x.get('branchId'); x['branchId'] = 'eighth-A'
                if first_a: x['branchFromId'] = last_shared['id']; first_a = False
                else: x.pop('branchFromId', None)
            elif x.get('branchId') == '8th-eda':
                x['v2']['legacyBranchId'] = x.pop('branchId'); x.pop('branchFromId', None)
        stats['Eighth Doctor timeline blocks'] = dict(Counter(tlr[x["id"]]["timeline"] for x in beats))
    if os.path.exists(D + 'split_beats_v1.json'):
        # Pass 5 (The Dude, 14 Dec 2026): strong split candidates become extra beats from the wiki setting segments; cast, era, flags and branch are copied from the host beat
        import copy
        EDITOR_SPLITS = globals().setdefault('EDITOR_SPLITS', {})
        EDITOR_V2 = ('doctorsPresent', 'mainDoctor', 'variantDoctor', 'multiDoctorBeat', 'cls_spinoff', 'cls_divergentTimeline', 'cls_companionOnly', 'cls_apocryphal')
        for sp in json.load(open(D + 'split_beats_v1.json', encoding='utf-8')):
            hi = next((i for i, x in enumerate(beats) if x['id'] == sp['host']), None)
            if hi is None: continue
            h0 = beats[hi]; nb = {k: copy.deepcopy(v) for k, v in h0.items() if k not in ('v2',)}
            nb.update(id='SPL-%s-%d' % (sp['host'], sp['n']), title=sp['title'], location=sp['location'], y=sp['y'], year=sp['year'], yearLabel=sp['yearLabel'],
                      locationConfidence=sp.get('locationConfidence', 'pass 5 split (fan wiki)'), dateConfidence=sp.get('dateConfidence', 'pass 5 split (fan wiki)'), transit='unknown')
            nb.pop('branchFromId', None)
            nv = {k: copy.deepcopy(v) for k, v in h0['v2'].items() if k in ('masterRow', 'masterGroup', 'media', 'multiDoctorStory', 'eighthTimeline', 'eighthTimelineRule', 'doctorIndex')}
            nv.update(beatSource='split beat', sourceIds=[sp['host']], dateStatus='pass 5 split: fan wiki', dateSource=sp['page'] + ' (wiki dump) | infobox setting: "' + sp['setting'] + '" | ' + sp['source'] + ' | match: ' + sp['tier'],
                      locationStatus='pass 5 split: fan wiki', locationSource=sp['page'] + ' (wiki dump) | infobox setting segment | ' + sp['source'] + ((' | ' + sp['locationNote']) if sp.get('locationNote') else ''), bandBasis=sp['band basis'], splitFrom=sp['host'], notes=sp['note'], **({'datePrecisionForced': sp['datePrecisionForced']} if sp.get('datePrecisionForced') else {}))
            if sp.get('provenance') == 'editor':   # Editor splits (Dec 2026): not wiki-sourced; keep the host's uncertainty unless the entry says otherwise
                nv.update(dateStatus=sp.get('dateStatus', 'unknown'), locationStatus=sp.get('locationStatus', 'unknown'),
                          dateSource='Editor split of ' + sp['host'] + ' | ' + sp['source'], locationSource='Editor split of ' + sp['host'] + ' | ' + sp['source'])
                nv.pop('datePrecisionForced', None)
                nv.update({k: copy.deepcopy(v) for k, v in h0['v2'].items() if k in EDITOR_V2})
                nv.update(copy.deepcopy(sp.get('v2Extra', {})))   # the host's date details (precision, bounds, offsets) copied with its date
                EDITOR_SPLITS[nb['id']] = sp['host']
                if sp.get('datePrecision'): nv['datePrecision'] = sp['datePrecision']
                if sp.get('datePrecisionForced'): nv['datePrecisionForced'] = sp['datePrecisionForced']
            nb['v2'] = nv
            j = hi + 1
            while j < len(beats) and beats[j]['id'].startswith('SPL-%s-' % sp['host']): j += 1
            beats.insert(j, nb); stats['split beats added (pass 5)'] += 1
    # pass 6 (14 Dec 2026): monsters (data only, never used for splitting) and the new cast names, from scene_analysis_v1.csv / pass6_*.csv
    if P6['m'] is None:
        P6['m'] = {r['beat id']: r for r in csv.DictReader(open(D + 'pass6_monsters_v1.csv', encoding='utf-8'))} if os.path.exists(D + 'pass6_monsters_v1.csv') else {}
        P6['a'] = {r['beat id']: r for r in csv.DictReader(open(D + 'scene_analysis_v1.csv', encoding='utf-8'))} if os.path.exists(D + 'scene_analysis_v1.csv') else {}
        P6['c'] = defaultdict(list)
        if os.path.exists(D + 'pass6_cast_additions_v1.csv'):
            for r in csv.DictReader(open(D + 'pass6_cast_additions_v1.csv', encoding='utf-8')): P6['c'][r['beat id']].append(r)
    chasrow = not (fname.startswith('doctor_0') and fname[7:9] in ('01','02','03','04','05','06','07','08')) 
    for b in beats:
        a = P6['a'].get(b['id'])
        if a is not None:   # scene analysis needs a scene_analysis row; the cast additions below do not (Chas, 21 Dec 2026: split beats were skipped)
            b['v2']['sceneAnalysis'] = a['scope'] if a['analysed'].startswith('yes') else 'not analysed: no wiki plot, biography paragraph or story text for this beat'
        m = P6['m'].get(b['id'])   # monsters no longer need a scene_analysis row either: a missing row skipped four split beats (21 Dec 2026, PR 117 review)
        if m:
            b['monsters'] = m['monsters']; b['v2']['monstersBasis'] = m['basis'] + (' | Chas row, filled by Clive; Chas to double-check' if chasrow else '')
            p6_stats['beats with monsters'] += 1
        for r in P6['c'].get(b['id'], []):
            cur = b.get(r['side']) or ''
            if r['name'] in cur: continue
            b[r['side']] = (cur + '; ' if cur else '') + r['name']
            b['v2']['pass6Cast'] = (b['v2'].get('pass6Cast', '') + '; ' if b['v2'].get('pass6Cast') else '') + '%s added (%s)' % (r['name'], r['basis']) + (' | Chas row, filled by Clive; Chas to double-check' if chasrow else '')
            p6_stats['cast names added'] += 1
    # pass 6 rulings from The Dude (14 Dec 2026): names that do not count in a story (for example only a vision), listed in pass6_exclusions_v1.csv
    if os.path.exists(D + 'pass6_exclusions_v1.csv'):
        EXC = list(csv.DictReader(open(D + 'pass6_exclusions_v1.csv', encoding='utf-8')))
        for b in beats:
            for r in EXC:
                if not b['title'].startswith(r['title starts with']): continue
                nm = r['name']
                ms = [x.strip() for x in (b.get('monsters') or '').split(';') if x.strip()]
                if nm in ms:
                    ms.remove(nm); p6_stats['monster tags removed by ruling'] += 1
                    if ms: b['monsters'] = '; '.join(ms)
                    else: b.pop('monsters', None); b['v2'].pop('monstersBasis', None)
                for side in ('friends', 'foes'):
                    xs = [x.strip() for x in (b.get(side) or '').split(';') if x.strip()]
                    if nm in xs and nm in (b['v2'].get('pass6Cast') or ''):
                        xs.remove(nm); b[side] = '; '.join(xs); p6_stats['cast additions removed by ruling'] += 1
                        parts = [x for x in (b['v2'].get('pass6Cast') or '').split('; ') if not x.startswith(nm + ' added')]
                        if parts: b['v2']['pass6Cast'] = '; '.join(parts)
                        else: b['v2'].pop('pass6Cast', None)
    # cast removals confirmed by The Dude (14 Dec 2026) after the script check: one row per beat id, field and name (cast_removals_v1.csv)
    if os.path.exists(D + 'cast_removals_v1.csv'):
        for r in csv.DictReader(open(D + 'cast_removals_v1.csv', encoding='utf-8')):
            for b in beats:
                if b.get('id') != r['beat id']: continue
                fld = r['field']; val = b.get(fld) or ''
                sep = ';' if ';' in val else ','
                xs = [x.strip() for x in val.split(sep) if x.strip()]
                assert r['name'] in xs, 'cast_removals_v1.csv: %s not in %s of beat %s' % (r['name'], fld, r['beat id'])
                xs.remove(r['name'])
                if xs: b[fld] = ('; ' if sep == ';' else ', ').join(xs)
                else: b.pop(fld, None)
                b.setdefault('v2', {}).setdefault('castRemovals', []).append('%s: %s removed (%s)' % (fld, r['name'], r['ruling']))
                p6_stats['cast removals by ruling (cast_removals_v1.csv)'] += 1

    PREC.update(apply_precision(beats))
    old = OLDHDR.get(fname, {})
    h = {k: v for k, v in old.items() if k not in ('datasetType', 'workingFile')}
    h['datasetType'] = 'conformed'
    h['datasetVersion'] = 'v2 working (built from master_story_list_v0.1.0 and master_beats_v0.1.0; weak values are labelled)'
    if fname.startswith('doctor_'):
        n = int(fname[7:9]); h.setdefault('doctorIndex', n); h.setdefault('doctor', hdr_label[n])
    elif fname == 'variants_apocrypha.json': h['doctor'] = 'Variant Doctors and apocrypha'
    cb = h.pop('companionBranches', None)
    beats = [b for b in beats if b['id'] not in DROP_NEW]
    for b in beats:
        if b['id'] not in applied_corr:   # beats created after the main correction pass (split beats, PDA a/b splits)
            for field, val in CORR.get(b['id'], []):
                if field.startswith('v2.'): b.setdefault('v2', {})[field[3:]] = val
                else: b[field] = val
                applied_corr.add(b['id'])
            if b['id'] in CORR: b.setdefault('v2', {})['corrected'] = [f for f, _ in CORR[b['id']]]
        loc0 = b.get('location') or ''
        if ("typical placement" in loc0 or 'inferred: median of all existing beats' in loc0) and not any(f in ('y', 'location') for f, _ in CORR.get(b['id'], [])):
            # unknown location: a display proxy in the Vortex, one fixed point per Doctor key (not a scene set in the Vortex); runs after all corrections
            dn = b.get('doctor') or ''
            if dn not in TYPICAL_Y: TYPICAL_Y[dn] = round(-3.99 + 0.02 * len(TYPICAL_Y), 3); print('NOTE: Doctor key not in TYPICAL_ORDER:', repr(dn))
            b['y'] = TYPICAL_Y[dn]; b['location'] = 'Unknown location (inferred: ' + (dn + "'s typical placement" if dn else 'typical placement') + ', in the Vortex)'
            vv = b.setdefault('v2', {}); vv['locationSource'] = 'typical placement: one Vortex point per Doctor (The Dude, 16 Dec 2026)'; vv['unknownLocationProxy'] = True
        if (b.get('v2') or {}).get('unknownLocationProxy'):
            assert b['y'] == TYPICAL_Y[b.get('doctor') or ''] and 'in the Vortex)' in b['location'], 'Vortex proxy out of line: ' + b['id']
        if b.get('y') is not None:
            pl, why = _placement(b); b.setdefault('v2', {})['placement'] = pl
            PLACEMENT_ROWS.append((round(float(b['y']), 3), pl, b['location'], why))
    normalize_multi_doctor_stories(beats)
    h['beats'] = beats
    if cb is not None: h['companionBranches'] = cb
    if fname.startswith('doctor_'):
        doctor_docs[fname] = h
    else:
        Path(OUT, fname).write_text(json.dumps(h, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
    manifest.append(fname); total += len(beats)
    print(fname, len(beats))
original_ids = {b['id'] for d in doctor_docs.values() for b in d['beats']}
initialize(doctor_docs)
built = {b['id']:b for d in doctor_docs.values() for b in d['beats']}
if set(built) != (original_ids - {RETIRED}) | set(SOURCES):
    raise ValueError('Unexpected migration ID changes')
EDITOR_SPLITS = globals().get('EDITOR_SPLITS', {})
INHERIT_V2 = ('masterRow', 'masterGroup', 'media', 'multiDoctorStory', 'eighthTimeline', 'eighthTimelineRule', 'doctorIndex',
              'doctorsPresent', 'mainDoctor', 'variantDoctor', 'multiDoctorBeat', 'cls_spinoff', 'cls_divergentTimeline', 'cls_companionOnly', 'cls_apocryphal')   # cast and class overrides: editor splits only
OWN = {'id', 'title', 'location', 'y', 'year', 'yearLabel', 'locationConfidence', 'dateConfidence', 'transit', 'branchFromId'}
for k, fields in DESK.items():
    if k == RETIRED or k in DROP_NEW:   # explicitly dropped beats keep their saved notes in history but are not replayed
        continue
    for name,value in fields.items():
        apply_field(built[k],name,value)
    # Editor splits inherit the host's cast, flags, branch and story fields as the builder copies them; saved host edits replay after the copy, so replay them onto the split too
    for sid, host in EDITOR_SPLITS.items():
        if host != k or sid not in built: continue
        for name,value in fields.items():
            if name in DESK.get(sid, {}): continue
            inheritable = name.startswith('flags.') or (name.startswith('v2.') and name[3:] in INHERIT_V2) or (not name.startswith('v2.') and name not in OWN)
            if inheritable: apply_field(built[sid],name,value)
assert all(_moves_done[r['beat id']] == 1 for r in _moves_rows), 'beat_moves_v1.csv: rows not applied exactly once: %s' % [r['beat id'] for r in _moves_rows if _moves_done[r['beat id']] != 1]
flat = load_beats(Path(REPO),doctor_docs)
resolve(flat)
for fname,doc in doctor_docs.items():
    Path(OUT,fname).write_text(project(doc,flat)+'\n',encoding='utf8')
    if fname not in manifest:
        manifest.append(fname)
total += len(built) - len(original_ids)
print('Timeline migration: retired', RETIRED, 'added', sorted(SOURCES), 'editor overrides',len(DESK))
assert applied_corr >= (set(CORR) - GONE), 'beat corrections not applied: %s' % (set(CORR) - GONE - applied_corr)
import collections as _co
_cl = _co.defaultdict(lambda: {'default': 0, 'deliberate': 0, 'locs': _co.Counter()})
for _y, _pl, _loc, _why in PLACEMENT_ROWS:
    _cl[_y][_pl] += 1; _cl[_y]['locs'][_re.sub(r'\s*\(.*', '', _loc)[:40]] += 1
with open(D + 'placement_clusters_v1.csv', 'w', newline='', encoding='utf-8-sig') as _f:
    _w = csv.writer(_f); _w.writerow(['y', 'band', 'beats', 'default', 'deliberate', 'most common locations'])
    for _y, _v in sorted(_cl.items(), key=lambda kv: -(kv[1]['default'] + kv[1]['deliberate'])):
        if _v['default'] + _v['deliberate'] >= 10: _w.writerow([_y, int(_y // 1) if _y >= 0 else -int((-_y) // 1), _v['default'] + _v['deliberate'], _v['default'], _v['deliberate'], '; '.join('%s (%d)' % kv for kv in _v['locs'].most_common(4))])
# Persistent IDs (The Dude, 19 Dec 2026): story ID goes in beat['storyId'] (the field the viewer already reads), the new beat ID in beat['v2']['btId'].
# Looked up by legacy beat ID alone (unique in the registry), so a beat moved to another file keeps its IDs. Read from the committed crosswalk (written by scripts/story_register_v1.py); a beat not in it yet gets no ID until the register has run and this build is repeated.
_xw = {}
_xp = REPO + 'docs/migration/beat_story_crosswalk_v1.csv'
if os.path.exists(_xp):
    for _r in csv.DictReader(open(_xp, encoding='utf-8-sig')): _xw[_r['beat id (legacy)']] = (_r['story id'], _r['beat id (new)'])
_idn = 0; _docs = {}
for _fn in sorted(manifest):
    if _fn == 'manifest.json': continue
    _doc = json.load(open(OUT + _fn, encoding='utf8'))
    for _b in _doc['beats']:
        _ids = _xw.get(str(_b['id']))
        if _ids:
            _b['storyId'] = _ids[0]; _b.setdefault('v2', {})['btId'] = _ids[1]; _idn += 1
    _docs[_fn] = _doc
# Story classifications (scripts/story_classes_v1.py): projected onto v2.classes / v2.classSources, existing flags untouched.
import importlib.util as _iu
_spec = _iu.spec_from_file_location('story_classes_v1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'story_classes_v1.py')); _sc = _iu.module_from_spec(_spec); _spec.loader.exec_module(_sc)
_sc.project([_b for _d in _docs.values() for _b in _d['beats']], _sc.load_overrides(REPO + 'docs/migration/story_classifications_v1.csv'))
# Legacy confidence labels -> v2 date and place ratings (The Dude, 22 Dec 2026; confidence_map_v1.py beside this script, docs/eyespider_combined_list/confidence_map_v1.csv). Explicit v2 ratings are kept; an unmapped label stops the build.
_spec = _iu.spec_from_file_location('confidence_map_v1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'confidence_map_v1.py')); _cm = _iu.module_from_spec(_spec); _spec.loader.exec_module(_cm)
_cc, _um, _kept = _cm.migrate([_b for _d in _docs.values() for _b in _d['beats']])
print('v2 ratings migrated from legacy labels:', {_f: dict(sorted(_c.items())) for _f, _c in _cc.items()}, 'explicit kept', _kept)
assert not _um, 'legacy confidence labels with no row in confidence_map_v1.csv: %r' % (sorted(set((_f, _l, _s) for _i, _f, _l, _s in _um)),)
for _fn, _doc in _docs.items():
    Path(OUT, _fn).write_text(json.dumps(_doc, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
print('persistent IDs written to', _idn, 'beats')
json.dump({'datasets': sorted(manifest)}, open(OUT + 'manifest.json', 'w'), indent=2); open(OUT + 'manifest.json', 'a').write('\n')
print('date precision', dict(PREC))
print('pass 6', dict(p6_stats))
print('total', total, dict(stats))
ids = [b['id'] for fn in out for _, b in out[fn]]
assert len(ids) == len(set(ids)), 'duplicate ids'
old_total = sum(len(v) for v in JB.values())
print('old JSON beats', old_total, 'carried or based on:', len(used_json) + carried)

# ---- audit checks (Chas, 13 Dec 23:37): fail the build instead of relying on a manual check ----
problems = []
# 1. every old beat has a disposition: based on / carried / listed as dropped
dropped_in_old = {i for i in JB if i in DROPPED}
if len(used_json) + carried + len(dropped_in_old) != old_total:
    problems.append('old beats without a disposition: %d based+carried, %d dropped, %d old' % (len(used_json) + carried, len(dropped_in_old), old_total))
# 2. a dropped beat ID must not still be cited as a source, a date source or a location source
for fn in out:
    for _, b in out[fn]:
        v = b.get('v2', {})
        txt = ' '.join([str(v.get('dateSource', '')), str(v.get('locationSource', '')), ' '.join(v.get('sourceIds', [])) if isinstance(v.get('sourceIds'), list) else str(v.get('sourceIds', ''))])
        for d in DROPPED:
            if d in re.split(r'[^A-Za-z0-9_.-]+', txt) and d in JB:
                problems.append('dropped ID %s still cited by %s (%s)' % (d, b['id'], b['title'][:40]))
# 3. an order bearing must name a surviving row
titles = [x['title'] for x in csv.DictReader(open(D + 'master_story_list_v0.1.0.csv', encoding='utf-8-sig'))]
for x in csv.DictReader(open(D + 'master_story_list_v0.1.0.csv', encoding='utf-8-sig')):
    for q in (re.findall(r'same media as "([^"]+)"', x['order_basis']) if x['order_basis'].startswith('relative bearing, ') else []):
        if not any(t == q or t.startswith(q) for t in titles):
            problems.append('order bearing of "%s" names a missing row "%s"' % (x['title'][:40], q))
print('audit problems:', len(problems))
for p in problems[:40]: print('  ', p)
assert not problems, 'audit failed'
