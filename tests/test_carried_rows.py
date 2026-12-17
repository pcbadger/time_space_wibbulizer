"""Regression test for carried_beat_rows_v1.csv (The Dude, 15 Dec 2026): the Giggle and Church on Ruby Road scenes that share source id 304b with
Legend of the Sea Devils must sit on their own Doctor's master rows, with their IDs unchanged, and no beat may be lost; the only beats added are the five Giggle beats.
Run from the repository root:  python3 -I tests/test_carried_rows.py"""
import json, sys
def beats(n): return json.load(open('data/doctor_%02d.json' % n, encoding='utf-8'))['beats']
by = {n: {b['id']: b for b in beats(n)} for n in (13, 14, 15)}
errs = []
def check(c, m):
    if not c: errs.append(m)
check('304b/c' in by[14] and by[14]['304b/c']['v2']['masterRow'] == 'Fourteenth Doctor #23', 'The Giggle scene 304b/c is not on Fourteenth Doctor #23 in doctor_14.json')
check('304b/c-2' in by[15] and by[15]['304b/c-2']['v2']['masterRow'] == 'Fifteenth Doctor #10', 'The Church scene 304b/c-2 is not on Fifteenth Doctor #10 in doctor_15.json')
check('304b/c' not in by[13] and '304b/c-2' not in by[13], 'a Giggle or Church beat is still in doctor_13.json')
check(by[14].get('304b/c', {}).get('doctor') == '14th Doctor' and by[15].get('304b/c-2', {}).get('doctor') == '15th Doctor', 'doctor labels were not moved with the beats')
leg = [b for b in beats(13) if b['v2'].get('masterRow') == 'Thirteenth Doctor #173']
check(sorted(b['id'] for b in leg) == ['304a', '304b'], 'Thirteenth Doctor #173 (Legend of the Sea Devils) should hold exactly 304a and 304b, found %s' % [b['id'] for b in leg])
check(all(b['title'].startswith('Legend of the Sea Devils') for b in leg), 'Legend row holds a beat that is not Legend of the Sea Devils')
check(by[14]['304b/c']['year'] == 2023.92 and by[15]['304b/c-2']['year'] == 2023.975, 'a moved beat changed its date')
check(by[14]['304b/c']['v2']['sourceIds'] == ['304b'] and by[15]['304b/c-2']['v2']['sourceIds'] == ['304b'], 'original source lineage 304b was lost')
GIG = {'GIG-02', 'GIG-03', 'GIG-04', 'GIG-05', 'GIG-08'}   # the five Giggle beats added 16 Dec 2026 (giggle_beats_v1.json)
import glob, subprocess
def ids_here():
    out = set()
    for f in glob.glob('data/*.json'):
        if f.endswith('manifest.json'): continue
        d = json.load(open(f, encoding='utf-8')); out |= {str(b['id']) for b in (d['beats'] if isinstance(d, dict) else d)}
    return out
now = ids_here()
check(GIG <= now, 'missing Giggle beats %s' % sorted(GIG - now))
# No beat lost, and nothing added except the five: compare with the base branch when git can see it (no fixed total, so a moving baseline cannot break this).
try:
    base = set()
    for f in subprocess.check_output(['git', 'ls-tree', '--name-only', 'origin/main', 'data/'], text=True, stderr=subprocess.DEVNULL).split():
        if f.endswith('.json') and not f.endswith('manifest.json'):
            d = json.loads(subprocess.check_output(['git', 'show', 'origin/main:' + f], stderr=subprocess.DEVNULL))
            base |= {str(b['id']) for b in (d['beats'] if isinstance(d, dict) else d)}
    check(base <= now, 'beats lost against origin/main: %s' % sorted(base - now)[:5])
    check(now - base <= GIG, 'beats added besides the five Giggle beats: %s' % sorted(now - base - GIG)[:5])
except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
    print('note: origin/main not visible here; the retained-ID comparison was skipped')
print('\n'.join('FAIL ' + e for e in errs) or 'carried-row tests: PASS'); sys.exit(1 if errs else 0)
