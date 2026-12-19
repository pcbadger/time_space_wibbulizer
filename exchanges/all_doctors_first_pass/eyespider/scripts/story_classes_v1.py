"""Story classifications v1 (design: docs/proposals/branch_table_and_tags_plan_v1.md).
Projects spin-off, divergent-timeline, companion-only and apocryphal onto each beat as
  v2.classes {name: bool}   (a missing name means UNKNOWN, never false)
  v2.classSources {name: how it was decided}
without touching the existing `flags` tokens. Precedence, highest first: beat override, story override
(docs/migration/story_classifications_v1.csv, an explicit false beats any derived true), then derivation:
  spinoff            existing `spinoff` flag on a beat of the story -> true; else series prefix != DW -> true; else DW -> false (default only)
  divergentTimeline  any beat of the story has a branchId -> true
  companionOnly      every beat of the story has v2.doctorsPresent == [] -> true; all known and some non-empty -> false; any unknown -> unknown
  apocryphal         only from the table (nothing is derived; none are applied without review)
"""
import csv, os
NAMES = {'spinoff': 'spinoff', 'divergent-timeline': 'divergentTimeline', 'companion-only': 'companionOnly', 'apocryphal': 'apocryphal'}
VALUES = {'true': True, 'false': False}


def load_overrides(path):
    out = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding='utf-8-sig')):
            v = r['value'].strip().lower()
            if v in VALUES:
                out[(r['story_id'].strip(), NAMES[r['classification'].strip()])] = (VALUES[v], 'override: ' + (r.get('source/evidence') or '').strip() + ' (' + (r.get('decided_by') or '') + ' ' + (r.get('decision_date') or '') + ')')
    return out


def project(beats, overrides):
    """beats: list of beat dicts (with storyId and v2). Mutates v2 in place."""
    stories = {}
    for b in beats:
        stories.setdefault(b.get('storyId'), []).append(b)
    for sid, bl in stories.items():
        derived = {}
        if sid:
            if any('spinoff' in b.get('flags', []) for b in bl):
                derived['spinoff'] = (True, 'derived: spinoff flag on a beat of the story')
            elif not sid.startswith('DW-'):
                derived['spinoff'] = (True, 'derived: series prefix ' + sid.split('-')[0])
            else:
                derived['spinoff'] = (False, 'derived: DW series prefix (default, overridable)')
        if any(b.get('branchId') or (b.get('v2') or {}).get('branchId') for b in bl):
            derived['divergentTimeline'] = (True, 'derived: branchId')
        dp = [(b.get('v2') or {}).get('doctorsPresent') for b in bl]
        if all(x is not None for x in dp):
            derived['companionOnly'] = (all(x == [] for x in dp), 'derived: doctorsPresent')
        for b in bl:
            res = dict(derived)
            for name in NAMES.values():
                if (sid, name) in overrides: res[name] = overrides[(sid, name)]
                bt = (b.get('v2') or {}).get('btId')
                if (bt, name) in overrides: res[name] = overrides[(bt, name)]
            v = b.setdefault('v2', {})
            v.pop('classes', None); v.pop('classSources', None)
            if res:
                v['classes'] = {k: x[0] for k, x in sorted(res.items())}
                v['classSources'] = {k: x[1] for k, x in sorted(res.items())}
