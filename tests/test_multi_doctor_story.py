"""Exercise only the pure normalization function. Importing build_v2 runs a build."""
import ast
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
builder = ROOT / 'exchanges/all_doctors_first_pass/eyespider/scripts/build_v2.py'
tree = ast.parse(builder.read_text(encoding='utf-8'))
node = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
            and n.name == 'normalize_multi_doctor_stories')
scope = {}
exec(compile(ast.Module(body=[node], type_ignores=[]), str(builder), 'exec'), scope)
normalize = scope[node.name]


def check(beats):
    before = copy.deepcopy(beats)
    marked = {b['v2']['masterRow'] for b in before
              if (b.get('v2') or {}).get('masterRow') and
              (b['v2'].get('multiDoctorStory') or 'multi-doctor' in (b.get('flags') or []))}
    normalize(beats)
    expected = copy.deepcopy(before)
    for b in expected:
        old = 'multi-doctor' in (b.get('flags') or [])
        if old:
            while 'multi-doctor' in b['flags']:
                b['flags'].remove('multi-doctor')
        if old or (b.get('v2') or {}).get('masterRow') in marked:
            b.setdefault('v2', {})['multiDoctorStory'] = True
    assert beats == expected
    normalize(beats)
    assert beats == expected


def test_story_flag():
    sample = [
        {'id': 'child', 'v2': {'masterRow': 'A'}},
        {'id': 'base', 'title': 'Same', 'flags': ['tv', 'multi-doctor', 'echo'], 'v2': {'masterRow': 'A'}},
        {'id': 'other', 'title': 'Same', 'v2': {'masterRow': 'B'}},
        {'id': 'legacy', 'flags': ['multi-doctor']},
        {'id': 'unlinked'},
        {'id': 'existing', 'v2': {'masterRow': 'C', 'multiDoctorStory': True}},
        {'id': 'extra', 'v2': {'masterRow': 'C'}},
    ]
    check(sample)
    assert sample[0]['v2']['multiDoctorStory'] and sample[-1]['v2']['multiDoctorStory']
    assert 'v2' not in sample[4] and 'multiDoctorStory' not in sample[2]['v2']
    for path in sorted((ROOT / 'data').glob('*.json')):
        doc = json.loads(path.read_text(encoding='utf-8-sig'))
        if isinstance(doc, dict) and 'beats' in doc:
            check(doc['beats'])


if __name__ == '__main__':
    test_story_flag()
    print('Multi-Doctor story normalization passed')
