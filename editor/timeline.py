"""Editor-only projections. Never change master positions or existing source claims."""
import json
import re
from collections import defaultdict

RATINGS = ('v2.dateRating', 'v2.placeRating', 'v2.orderRating')
LIMITS = ('v2.yearFrom', 'v2.yearTo')
LINKS = ('v2.afterBeat', 'v2.beforeBeat')
LEVELS = ('high', 'medium', 'low', 'none')


def classify(beat):
    raw = (beat.get('v2', {}).get('media') or '').strip().lower()
    cat = (beat.get('category') or '').strip().lower()
    media = raw or cat
    if media.startswith('footnote') or media == 'untelevised':
        return 'Footnote'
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
    return bool(classify(beat) == 'TV' and str(beat.get('category')).lower() == 'tv'
                and re.match(r'^\d+(?![\d.])', str(beat['id'])))


def resolve(beats):
    """Resolve constraints afresh. Missing personal slots use catalogue positions only as hints."""
    groups = defaultdict(list)
    for b in beats.values():
        groups[b['group']].append(b)
        lo, hi = (b.get(k) for k in LIMITS)
        if (lo is None) != (hi is None) or (lo is not None and lo > hi):
            raise ValueError(b['id'] + ': supply both range ends, earliest first.')
        b['midpoint'] = None if lo is None else lo / 2 + hi / 2
    for group in groups.values():
        personal = any(b.get("gold") and b.get("mainlineOrder") is not None for b in group)
        for b in group:
            b['catalogueHint'] = not personal and b.get("mainlineOrder") is None and b.get("order") is not None
            b['slot'] = b.get("order") if b["catalogueHint"] else b.get("mainlineOrder")
        # Extra scenes often have no master row. Keep them with their numbered TV story.
        stories = {}
        for b in group:
            if b.get('gold') and b['slot'] is not None:
                stories.setdefault(re.match(r'\d+', b['id'])[0], b)
        for b in group:
            if b.get('gold') and b['slot'] is None:
                parent = stories.get(re.match(r'\d+', b['id'])[0])
                if parent:
                    b['slot'] = parent['slot']
                    b['catalogueHint'] = parent['catalogueHint']
    done = set()
    def slot(k, seen):
        b = beats[k]
        left, right = (b.get(f) for f in LINKS)
        if k in done or not (left or right):
            return b['slot']
        if k in seen:
            raise ValueError('Circular order reference at ' + k)
        if any(x not in beats or beats[x]['group'] != b['group'] for x in (left, right)):
            raise ValueError(k + ': choose both stories in this Doctor’s timeline.')
        a, z = (slot(x, seen | {k}) for x in (left, right))
        if a is None or z is None or a >= z:
            raise ValueError(k + ': choose two ordered stories, earlier first.')
        b['slot'] = a / 2 + z / 2
        if not a < b['slot'] < z:
            raise ValueError('No representable gap at ' + k)
        b['catalogueHint'] = beats[left]['catalogueHint'] or beats[right]['catalogueHint']
        done.add(k)
        return b['slot']
    for k in beats:
        slot(k, set())


def project(document, beats, overlay=False):
    for raw in document['beats']:
        b = beats.get(str(raw['id']))
        if not b:
            continue
        v = raw.setdefault('v2', {})
        if overlay:
            for k in b.get('original', {}):
                if k.startswith('v2.'):
                    v[k[3:]] = b[k]
                else:
                    raw[k] = b[k]
        if b['gold']:
            v['orderRating'] = 'high'
        if b['midpoint'] is not None:
            raw['year'] = b['midpoint']
            raw['yearLabel'] = '%s to %s (midpoint)' % tuple(b[f] for f in LIMITS)
            v['dateStatus'] = 'interpolated'
            v['dateSource'] = 'Editor range midpoint'
            v['datePrecision'] = 'range'
            raw['dateConfidence'] = 'inferred'
        if b.get(LINKS[0]):
            raw['mainlineOrder'] = b['slot']
            v['orderBasis'] = 'between selected beats'
    return json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
