"""Turns /tmp/cast_check.json (docs/research/cast_wiki_check_v1.py) into rows for pass6_cast_additions_v1.csv and the held list.
Rules (The Dude, 21 Dec 2026; Chas's review, round 380): heard 5 or more times and the wiki infobox lists the name or its Plot section names it; or heard fewer times and the infobox
lists it. Companion rows only where the infobox lists a companion. Holds from Chas's scene review are in REVIEW_HOLDS. Run from a repo worktree."""
import csv, json, glob, re, collections, subprocess, io
D = 'docs/eyespider_combined_list/'
REVIEW_HOLDS = {('row328', None): 'held per Chas review (round 380): no scene evidence for this Doctor or site', ('row329', None): 'held per Chas review (round 380): no scene evidence for Destrana',
                ('row665', 'Adric'): 'held per Chas review (round 380): Nyssa recalls Adric, no enacted appearance', ('row67', 'Zygons'): 'held per Chas review (round 380): only a UNIT message refers to them'}
res = json.load(open('/tmp/cast_check.json'))
voc = {k: collections.Counter() for k in ('foes', 'monsters', 'friends')}
for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
    for b in json.load(open(f))['beats']:
        for k in voc:
            for n in re.split(r'[;,]', b.get(k) or ''):
                if n.strip(): voc[k][n.strip()] += 1
keep, held, seen = [], [], set()
for i, nm, cnt, story, level, iside, title in res:
    hold = REVIEW_HOLDS.get((i, nm)) or REVIEW_HOLDS.get((i, None))
    if hold: held.append([i, nm, hold]); continue
    if cnt >= 5 and level in ('infobox', 'plot'):
        why = 'heard %d times in the transcript; the wiki page %s' % (cnt, 'lists them in its infobox' if level == 'infobox' else 'names them in its Plot section (%s)' % title)
    elif cnt < 5 and level == 'infobox':
        why = 'heard %d times in the transcript; the wiki infobox lists them' % cnt
    else:
        held.append([i, nm, ('heard %d times, below the 5 mention threshold; wiki: %s' % (cnt, level)) if cnt < 5 else ('heard %d times but the wiki page does not name them in the infobox or Plot section' % cnt if level in ('none', 'plot') else 'heard %d times; no wiki page found to confirm' % cnt)]); continue
    t = 'monsters' if voc['monsters'][nm] > max(voc['foes'][nm], voc['friends'][nm]) else ('foes' if voc['foes'][nm] > voc['friends'][nm] else 'friends')
    if level == 'infobox' and iside == 'enemy' and t == 'friends': t = 'foes'
    sides = [t] + (['companions'] if level == 'infobox' and iside == 'companions' and t == 'friends' else [])
    for sd in sides:
        if (i, nm, sd) in seen: continue
        seen.add((i, nm, sd))
        keep.append({'beat id': i, 'name': nm, 'side': sd, 'basis': 'audio transcript cast list (The Dude, 20 Dec 2026) plus the Tardis Wiki, checked 21 Dec 2026: ' + why + ('; wiki infobox lists them as a companion' if sd == 'companions' else '') + '; private transcript, not committed',
                     'evidence': 'transcript and wiki page agree; story-level, not scene-checked'})
base = subprocess.check_output(['git', 'show', 'origin/main:' + D + 'pass6_cast_additions_v1.csv']).decode('utf-8')
have = {(r['beat id'], r['name']) for r in csv.DictReader(io.StringIO(base))}
keep = [k for k in keep if (k['beat id'], k['name']) not in have or k['side'] == 'companions']
buf = io.StringIO(); csv.DictWriter(buf, ['beat id', 'name', 'side', 'basis', 'evidence'], lineterminator='\n').writerows(keep)
open(D + 'pass6_cast_additions_v1.csv', 'w', encoding='utf-8', newline='').write(base + buf.getvalue())
with open('docs/research/cast_candidates_held_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'name', 'reason held']); w.writerows(held)
print(len(keep), collections.Counter(k['side'] for k in keep), len(held))
