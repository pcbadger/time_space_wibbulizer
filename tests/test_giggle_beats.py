"""Regression test for giggle_beats_v1.json (The Dude, 16 Dec 2026; unconfirmed on screen): the eight Giggle scene beats.
Run from the repository root:  python3 -I tests/test_giggle_beats.py"""
import json, sys
def beats(n): return json.load(open('data/doctor_%02d.json' % n, encoding='utf-8'))['beats']
b14 = beats(14); b15 = beats(15)
ids14 = [b['id'] for b in b14]; by = {b['id']: b for b in b14 + b15}
errs = []
def check(c, m):
    if not c: errs.append(m)
order = ['304a/r23Four', 'GIG-02', 'GIG-03', 'GIG-04', 'GIG-05', '304b/c', 'GIG-08']
check([i for i in ids14 if i in order] == order, 'Fourteenth Doctor Giggle beats are not in the agreed order: %s' % [i for i in ids14 if i in order])
check('303d-15/r2Fift' in {b['id'] for b in b15}, 'the 15th Doctor fight beat is missing')
check('GIG-08' not in {b['id'] for b in b15} and not [b for b in b15 if b['id'].startswith('GIG-')], 'the 15th Doctor must have no party beat')
check(by['304a/r23Four'].get('friends') is None and by['304a/r23Four'].get('foes') == 'The Toymaker', 'beat 1 should have the Toymaker only')
check(int(by['GIG-04']['y']) - (1 if by['GIG-04']['y'] < 0 else 0) == -3 or -3 <= by['GIG-04']['y'] < -2, 'the Toyroom must be in band -03 (y from -3 to -2)')
check(2 <= by['GIG-08']['y'] < 2.2, 'the party must be low in the Home Counties band (y 2.0 to 2.2)')
check('Wilfred Mott' in by['GIG-02']['friends'] and 'Wilfred Mott' in by['GIG-08']['friends'], 'Wilf must be in beats 2 and 8')
for i in ('304b/c', '303d-15/r2Fift'):
    check('Wilfred Mott' not in (by[i].get('friends') or '') and 'Wilfred Mott' not in (by[i].get('companions') or ''), 'Wilf must not be in the helipad fight (%s)' % i)
for i in order[1:5] + ['304b/c']: check(by[i]['v2']['masterRow'] == 'Fourteenth Doctor #23', i + ' is not on Fourteenth Doctor #23')
check(by['303d-15/r2Fift']['v2']['masterRow'] == 'Fifteenth Doctor #2', 'the 15th Doctor fight beat is not on Fifteenth Doctor #2')
print('\n'.join('FAIL ' + e for e in errs) or 'giggle beat tests: PASS'); sys.exit(1 if errs else 0)
