"""Story classifications v1 (design: docs/proposals/branch_table_and_tags_plan_v1.md).
Projects spin-off, divergent-timeline, companion-only and apocryphal onto each beat as
  v2.classes {name: bool}   (a missing name means UNKNOWN, never false)
  v2.classSources {name: how it was decided}
without touching the existing `flags` tokens. Values are as of the last build: editing a flag does not reproject until the next build.
Precedence, highest first: beat-level correction (v2.cls_<name>, from the editor), beat override, story override (docs/migration/story_classifications_v1.csv), then derivation:
  spinoff            existing `spinoff` flag on a beat of the story -> true; else series prefix != DW -> true; else DW -> false (default only)
  divergentTimeline  any beat of the story has a branchId -> true. The source says whether THIS beat is on a branch or only another beat of its story is
                     (inherited), so a story-level class is never mistaken for branch membership
  companionOnly      every beat of the story has v2.doctorsPresent == [] -> true; all known and some non-empty -> false; any unknown -> unknown
  apocryphal         only from the table (nothing is derived; none are applied without review)
Override table rules: a row with value true/false sets the class; a row with value `unknown` is an explicit suppression (the derived value is
dropped and the class stays unknown); a duplicate (id, classification) row is an error, as is a divergent-timeline `false` for a story or beat
that sits on a branch (a branchId cannot contradict the class). A beat with no storyId is classified on its own, never grouped with other unregistered beats.
"""
import csv, os
NAMES = {'spinoff': 'spinoff', 'divergent-timeline': 'divergentTimeline', 'companion-only': 'companionOnly', 'apocryphal': 'apocryphal'}
VALUES = {'true': True, 'false': False, 'unknown': None}


def load_overrides(path):
    out = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8-sig') as fh: table = list(csv.DictReader(fh))
        for n, r in enumerate(table, 2):
            v, c, i = r['value'].strip().lower(), r['classification'].strip(), r['story_id'].strip()
            if v not in VALUES or c not in NAMES or not i:
                raise ValueError('story_classifications_v1.csv line %d: bad row %r' % (n, r))
            if (i, NAMES[c]) in out:
                raise ValueError('story_classifications_v1.csv line %d: duplicate row for %s %s' % (n, i, c))
            out[(i, NAMES[c])] = (VALUES[v], 'override: ' + (r.get('source/evidence') or '').strip() + ' (' + (r.get('decided_by') or '') + ' ' + (r.get('decision_date') or '') + ')')
    return out


def project(beats, overrides):
    """beats: list of beat dicts (with storyId and v2). Mutates v2 in place."""
    stories = {}
    for n, b in enumerate(beats):
        stories.setdefault(b.get('storyId') or ('unregistered', n), []).append(b)
    on_branch = lambda b: b.get('branchId') or (b.get('v2') or {}).get('branchId')
    for sid, bl in stories.items():
        registered = isinstance(sid, str)
        derived = {}
        if registered:
            if any('spinoff' in b.get('flags', []) for b in bl):
                derived['spinoff'] = (True, 'derived: spinoff flag on a beat of the story')
            elif not sid.startswith('DW-'):
                derived['spinoff'] = (True, 'derived: series prefix ' + sid.split('-')[0])
            else:
                derived['spinoff'] = (False, 'derived: DW series prefix (default, overridable)')
        elif any('spinoff' in b.get('flags', []) for b in bl):
            derived['spinoff'] = (True, 'derived: spinoff flag on the beat')
        dp = [(b.get('v2') or {}).get('doctorsPresent') for b in bl]
        if all(x is not None for x in dp):
            derived['companionOnly'] = (all(x == [] for x in dp), 'derived: doctorsPresent')
        story_branch = any(on_branch(b) for b in bl)
        for b in bl:
            res = dict(derived)
            if on_branch(b):
                res['divergentTimeline'] = (True, 'derived: this beat is on branch ' + str(on_branch(b)))
            elif story_branch:
                res['divergentTimeline'] = (True, 'derived (inherited): another beat of the story is on a branch')
            bt = (b.get('v2') or {}).get('btId')
            for name in NAMES.values():
                for key in ((sid if registered else None), bt):          # story override first, beat override wins
                    if key and (key, name) in overrides:
                        val = overrides[(key, name)]
                        if name == 'divergentTimeline' and val[0] is False and (on_branch(b) or story_branch):
                            raise ValueError('divergent-timeline false for %s contradicts a branchId' % key)
                        if val[0] is None: res.pop(name, None)           # explicit unknown: suppress the derived value
                        else: res[name] = val
            v = b.setdefault('v2', {})
            for name in NAMES.values():                                  # beat-level editor corrections: v2.cls_<name> = 'true'/'false'/'unknown'
                ov = v.get('cls_' + name)
                if ov in ('true', 'false', 'unknown'):
                    if name == 'divergentTimeline' and ov == 'false' and (on_branch(b) or story_branch):
                        raise ValueError('divergent-timeline false for %s contradicts a branchId' % bt)
                    if ov == 'unknown': res.pop(name, None)
                    else: res[name] = (ov == 'true', 'override: editor correction on this beat')
            v.pop('classes', None); v.pop('classSources', None)
            if res:
                v['classes'] = {k: x[0] for k, x in sorted(res.items())}
                v['classSources'] = {k: x[1] for k, x in sorted(res.items())}
