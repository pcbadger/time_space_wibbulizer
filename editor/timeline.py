"""Editor-only projections. Never change master positions or existing source claims."""
import json
from .chronology import permissions, validate, apply_field
import re
from collections import defaultdict

RATINGS = ('v2.dateRating', 'v2.placeRating', 'v2.orderRating', 'v2.castRating')
LIMITS = ('v2.yearFrom', 'v2.yearTo')
LINKS = ('v2.afterBeat', 'v2.beforeBeat')
LEVELS = ('high', 'medium', 'low', 'unknown', 'none')


def classify(beat):
    raw = (beat.get('v2', {}).get('media') or '').strip().lower()
    cat = (beat.get('category') or '').strip().lower()
    media = raw or cat
    if media.startswith('footnote') or media == 'untelevised':
        return 'Footnote'
    if media in ('live', 'stage'):
        return 'Stage'
    if media in ('interactive', 'game'):
        return 'Game'
    if media == 'prose':
        return {'short': 'Short story', 'short story': 'Short story',
                'novel': 'Novel'}.get(cat, 'Unclassified prose')
    if media == 'video':
        return 'TV' if cat == 'tv' else 'Mini' if cat == 'mini' else 'Unclassified video'
    if media == 'tv':
        return 'Mini' if cat == 'mini' else 'TV'
    return {'short': 'Short story', 'other': 'Unclassified', '': 'Unclassified'}.get(media, media.capitalize())


def is_anchor(beat):
    # TV also includes DVD extras, minis and newly catalogued related material.
    v = beat.get('v2', {})
    if classify(beat) != 'TV' or str(beat.get('category')).lower() != 'tv':
        return False
    if 'fullLengthTV' in v:
        return v['fullLengthTV'] is True
    source = str(beat['id'])
    if source.startswith('SPL-') and v.get('sourceIds'):
        source = str(v['sourceIds'][0])
    return bool(re.match(r'^\d+(?![\d.])', source) or source in {
        'V2-FIRSTD-0257','V2-FIRSTD-0334','V2-SIXTHD-0237','GL-15-16','GL-11-CALL'
    } or v.get('timelineStory') and v['timelineStory'] not in {
        'screen/Time Crash','screen/Dimensions in Time','screen/The Night of the Doctor'
    })


def resolve(beats):
    """Resolve constraints afresh. Missing personal slots use catalogue positions only as hints."""
    groups = defaultdict(list)
    for b in beats.values():
        permissions(b)
        groups[b['group']].append(b)
        lo, hi = (b.get(k) for k in LIMITS)
        if hi is None:
            lo = None
        elif lo is None:
            lo = b.get('year')
        if hi is not None and (lo is None or lo > hi):
            raise ValueError(b['id'] + ': supply both range ends, earliest first.')
        b['midpoint'] = None if lo is None else lo / 2 + hi / 2
    for group in groups.values():
        personal = any(b.get("gold") and b.get("mainlineOrder") is not None for b in group)
        for b in group:
            b['catalogueHint'] = not personal and b.get("mainlineOrder") is None and b.get("order") is not None
            b['slot'] = b.get("order") if b["catalogueHint"] else b.get("mainlineOrder")
            if b.get('base') is not None:
                b['slot'] = b['mainlineOrder'] if b['mainlineOrder'] is not None else b['base']
                b['catalogueHint'] = False
        # Extra scenes often have no master row. Keep them with their numbered TV story.
        stories = {}
        for b in group:
            if b.get('gold') and re.match(r'\d+', b['id']) and b['slot'] is not None:
                stories.setdefault(re.match(r'\d+', b['id'])[0], b)
        for b in group:
            if b.get('gold') and re.match(r'\d+', b['id']) and b['slot'] is None:
                parent = stories.get(re.match(r'\d+', b['id'])[0])
                if parent:
                    b['slot'] = parent['slot']
                    b['catalogueHint'] = parent['catalogueHint']
    # A seamless connection reserves the open interval between two story slots.
    blocked = defaultdict(list)
    for group in groups.values():
        base = sorted((b for b in group if b['slot'] is not None and
                       (b['gold'] or not any(b.get(k) for k in LINKS))), key=lambda b:b['slot'])
        for b in group:
            b['first'] = base[0]['id'] if base else None
            b['last'] = base[-1]['id'] if base else None
            b['lockedAfter'] = b['id'] == '2' and '1b' in beats and b['group'] == 'First Doctor'
            b['lockedBefore'] = b['id'] == '1b' and '2' in beats and b['group'] == 'First Doctor'
        for b in base:
            for i, flag in enumerate(('v2.seamlessAfter','v2.seamlessBefore')):
                preset = b['lockedAfter' if i == 0 else 'lockedBefore']
                if not (b.get(flag) or preset):
                    continue
                other = ('1b' if i == 0 else '2') if preset else b.get(LINKS[i]) or b['first' if i == 0 else 'last']
                if other not in beats or beats[other]['group'] != b['group']:
                    raise ValueError(b['id'] + ': Choose a valid seamless anchor')
                x,y = beats[other]['slot'], b['slot']
                if x is None or (x >= y if i == 0 else x <= y):
                    raise ValueError(b['id'] + ': Choose seamless anchors in timeline order')
                blocked[b['group']].append((min(x,y), max(x,y)))
    validate(beats)
    done = set()
    def slot(k, seen):
        b = beats[k]
        left, right = (b.get(f) for f in LINKS)
        if k in done or b['gold'] or not (left or right or b.get('v2.seamlessBefore') or b.get('v2.seamlessAfter')):
            return b['slot']
        left = left or b['first']
        right = right or b['last']
        if k in seen:
            raise ValueError('Circular order reference at ' + k)
        if any(x not in beats or beats[x]['group'] != b['group'] for x in (left, right)):
            raise ValueError(k + ': choose both stories in this Doctor’s timeline.')
        a, z = (slot(x, seen | {k}) for x in (left, right))
        if a is None or z is None or a >= z:
            raise ValueError(k + ': choose two ordered stories, earlier first.')
        gaps = [(a,z)]
        for lo, hi in blocked[b['group']]:
            gaps = [(l,r) for x,y in gaps for l,r in ((x,min(y,lo)),(max(x,hi),y)) if l < r]
        if not gaps:
            raise ValueError('Seamless stories leave no gap for ' + k)
        lo,hi = max(gaps,key=lambda g:g[1]-g[0])
        b['slot'] = lo / 2 + hi / 2
        if b.get('v2.seamlessAfter'):
            blocked[b['group']].append((a,b['slot']))
        if b.get('v2.seamlessBefore'):
            blocked[b['group']].append((b['slot'],z))
        if not a < b['slot'] < z:
            raise ValueError('No representable gap at ' + k)
        b['catalogueHint'] = beats[left]['catalogueHint'] or beats[right]['catalogueHint']
        done.add(k)
        return b['slot']
    for k in sorted(beats, key=lambda k: (not (beats[k].get('v2.seamlessAfter') or beats[k].get('v2.seamlessBefore')), k)):
        slot(k, set())
    for b in beats.values():
        b['blocked'] = blocked[b['group']]
    validate(beats)


def range_sourced(v):
    """True when a range date comes from a source (status sourced or researched, with a source named), so it keeps its status, source and confidence."""
    return str(v.get('dateStatus') or '').startswith(('sourced', 'researched')) and bool(str(v.get('dateSource') or '').strip())


def project(document, beats, overlay=False):
    for raw in document['beats']:
        b = beats.get(str(raw['id']))
        if not b:
            continue
        v = raw.setdefault('v2', {}) if b.get('base') is not None else raw.get('v2', {})
        if overlay:
            for k in b.get('original', {}):
                apply_field(raw,k,b[k])
        if b.get('base') is not None:
            raw['mainlineOrder'] = b['slot']
            v['timelineIndex'] = b['rank']
        if b['fullTV']:
            v['orderRating'] = 'high'
        if b['midpoint'] is not None:
            v['yearFrom'] = b['v2.yearFrom'] if b['v2.yearFrom'] is not None else b['year']
            raw['year'] = b['midpoint']
            raw['yearLabel'] = '%s to %s (midpoint)' % (v['yearFrom'], b['v2.yearTo'])
            v['datePrecision'] = 'range'
            if not range_sourced(v):
                v['dateStatus'] = 'interpolated'
                v['dateSource'] = 'Editor range midpoint'
                raw['dateConfidence'] = 'inferred'
            elif raw.get('dateConfidence') not in ('low', 'medium', 'high', 'disputed', 'unknown'):
                raw['dateConfidence'] = 'unknown'   # a sourced range keeps an explicit rating (disputed and unknown included); it is never raised here without one
        if not b['gold'] and any(b.get(f) for f in (*LINKS,'v2.seamlessAfter','v2.seamlessBefore')):
            raw['mainlineOrder'] = b['slot']
            v['orderBasis'] = 'between selected beats'
        if v:
            raw['v2'] = v
    if document.get('timelineRevision'):
        document['beats'].sort(key=lambda r:(r['v2'].get('timelineIndex',999),r.get('mainlineOrder',r['v2']['timelineBase'])))
    return json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
