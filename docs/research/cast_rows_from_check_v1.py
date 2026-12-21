"""Turns /tmp/cast_check.json (docs/research/cast_wiki_check_v1.py) into rows for pass6_cast_additions_v1.csv, the held list, and a per-row decision log.
Rules (The Dude, 21 Dec 2026; Chas's reviews, rounds 380 and 381): heard 5 or more times and the wiki infobox lists the name or its Plot section names it; or heard fewer times and the infobox lists it.
Roles are supported only by the wiki: infobox companions -> friends and companions; infobox enemy or any other match -> a side only when the built data already uses the name on exactly one of foes, monsters or friends;
otherwise the role stays pending and the row is held. Ties never default to friends. Run from a repo worktree, once before and once after a build (the log's built values come from data/).
Writes docs/eyespider_combined_list/pass6_cast_additions_v1.csv (appended to origin/main's), docs/research/cast_candidates_held_v1.csv and docs/research/cast_decisions_114_v1.csv."""
import csv, json, glob, re, collections, subprocess, io
D = 'docs/eyespider_combined_list/'
FILES = sorted(glob.glob('data/doctor_*.json')) + ['data/spinoffs.json', 'data/variants_apocrypha.json']
SIDES = ('friends', 'companions', 'monsters', 'foes')
REVIEW_HOLDS = {('row328', None): 'scene evidence needed for this Doctor and site (Chas, round 380)', ('row329', None): 'scene evidence needed for Destrana (Chas, round 380)',
                ('row665', 'Adric'): 'Nyssa recalls Adric; an enacted appearance is needed (Chas, round 380)', ('row67', 'Zygons'): 'only a UNIT message refers to them; direct action is needed (Chas, round 380)'}
res = json.load(open('/tmp/cast_check.json'))
def beats(ref=None):
    out = {}
    for f in FILES:
        d = json.loads(subprocess.check_output(['git', 'show', ref + ':' + f])) if ref else json.load(open(f))
        for b in d['beats']: out[b['id']] = b
    return out
now, base = beats(), beats('origin/main')
voc = {k: collections.Counter() for k in ('foes', 'monsters', 'friends')}
for b in base.values():
    for k in voc:
        for n in re.split(r'[;,]', b.get(k) or ''):
            if n.strip(): voc[k][n.strip()] += 1
def has(b, side, nm): return nm in [x.strip() for x in re.split(r'[;,]', (b or {}).get(side) or '')]
keep, held, log, seen = [], [], [], set()
HDR = ['beat_id', 'story_id', 'bt_id', 'name', 'decision', 'side(s)', 'page', 'revision', 'section_or_field', 'alias_or_miss', 'mentions', 'hold_reason', 'previous_value', 'built_value', 'presence_confidence', 'friends_role_confidence', 'companions_role_confidence', 'monsters_role_confidence', 'foes_role_confidence', 'what_would_resolve', 'input_rows', 'occurrences', 'built_value_changed']
def row(i, nm, cnt, level, title, rev, sec, alias, decision, sides, reason, pres, role, resolve):
    rc = role if isinstance(role, dict) else {}
    if not isinstance(role, dict): rc = {x: role for x in ('friends', 'companions', 'monsters', 'foes')} if not sides else {}
    b = now.get(i, {}); o = base.get(i, {})
    fld = sides[0] if sides else ('monsters' if has(o, 'monsters', nm) else 'friends' if has(o, 'friends', nm) else '')
    log.append([i, b.get('storyId', ''), b.get('v2', {}).get('btId', ''), nm, decision, '+'.join(sides), title, rev, sec, alias or 'miss', cnt, reason,
                '; '.join('%s=%s' % (s, o.get(s, '')) for s in (sides or ([fld] if fld else []))), '; '.join('%s=%s' % (s, b.get(s, '')) for s in (sides or ([fld] if fld else []))), pres, rc.get('friends', ''), rc.get('companions', ''), rc.get('monsters', ''), rc.get('foes', ''), resolve, SRC, 1, ('yes' if sides and any(o.get(s_, '') != b.get(s_, '') for s_ in sides) else 'no' if sides else '')])
for i, nm, cnt, story, level, iside, title, rev, alias, SRC in res:
    sec = {'infobox': 'infobox:' + iside, 'plot': 'Plot'}.get(level, level)
    legacy = any(has(base.get(i), s, nm) for s in SIDES)
    hold = REVIEW_HOLDS.get((i, nm)) or REVIEW_HOLDS.get((i, None))
    if hold:
        why = hold + ('; ALREADY ON BASE: separate legacy review item' if legacy else '')
        held.append([i, nm, why]); row(i, nm, cnt, level, title, rev, sec, alias, 'held (legacy on base)' if legacy else 'held', [], why, 'unknown', 'unknown', 'a scene with this Doctor and the named character or group acting'); continue
    ok = (cnt >= 5 and level in ('infobox', 'plot')) or (cnt < 5 and level == 'infobox')
    if not ok:
        why = ('below the 5 mention threshold; wiki: %s' % level) if cnt < 5 else ('wiki page does not name them in the infobox or Plot section' if level in ('none', 'plot') else 'no wiki page found to confirm')
        held.append([i, nm, 'heard %d times; %s' % (cnt, why)]); row(i, nm, cnt, level, title, rev, sec, alias, 'held', [], why, 'unknown', 'unknown', 'qualifying mentions plus an infobox or Plot match'); continue
    vs = [k for k in ('foes', 'monsters', 'friends') if voc[k][nm]]
    if level == 'infobox' and iside == 'companions': sides, rrole = ['friends', 'companions'], {'friends': 'low (friendship inferred from the companion credit; not separately audited)', 'companions': 'medium (wiki infobox companion credit; story-level)'}
    elif len(vs) == 1: sides, rrole = [vs[0]], {vs[0]: 'provisional low (inherited from built data, not from the wiki)'}
    else:
        why = 'role pending: wiki gives no role and built data %s' % ('has no use of the name' if not vs else 'uses it on several sides (%s)' % '/'.join(vs))
        held.append([i, nm, 'heard %d times; %s' % (cnt, why)]); row(i, nm, cnt, level, title, rev, sec, alias, 'held (role pending)', [], why, 'high' if level == 'infobox' else 'medium', 'unknown', 'a role statement on the wiki or a direct scene'); continue
    for sd in sides:
        if (i, nm, sd) in seen: continue
        seen.add((i, nm, sd))
        keep.append({'beat id': i, 'name': nm, 'side': sd, 'basis': 'audio transcript cast list (The Dude, 20 Dec 2026) plus the Tardis Wiki, checked 21 Dec 2026: heard %d times; %s (%s, revision %s, alias %s); private transcript, not committed' % (cnt, 'infobox ' + iside if level == 'infobox' else 'Plot section', title, rev, alias),
                     'evidence': 'transcript and wiki page agree; story-level presence, scene presence unknown'})
    row(i, nm, cnt, level, title, rev, sec, alias, 'added', sides, '', 'high' if level == 'infobox' else 'medium', rrole, 'a timecoded scene for presence and role')
basecsv = subprocess.check_output(['git', 'show', 'origin/main:' + D + 'pass6_cast_additions_v1.csv']).decode('utf-8')
have = {(r['beat id'], r['name'], r['side']) for r in csv.DictReader(io.StringIO(basecsv))}
keep = [k for k in keep if (k['beat id'], k['name'], k['side']) not in have]
buf = io.StringIO(); csv.DictWriter(buf, ['beat id', 'name', 'side', 'basis', 'evidence'], lineterminator='\n').writerows(keep)
open(D + 'pass6_cast_additions_v1.csv', 'w', encoding='utf-8', newline='').write(basecsv + buf.getvalue())
def dedupe(rows, keycols, srccol=None):
    out, idx = [], {}
    for r in rows:
        k = tuple(r[:-3]) + (r[-1],)
        if k in idx:
            o = out[idx[k]]; o[-3] = '%s;%s' % (o[-3], r[-3]) if str(r[-3]) not in str(o[-3]).split(';') else o[-3]; o[-2] += 1
        else:
            idx[k] = len(out); out.append(list(r))
    return out
log = dedupe(log, None)
IH = {c: HDR.index(c) for c in ('presence_confidence', 'friends_role_confidence', 'companions_role_confidence', 'monsters_role_confidence', 'foes_role_confidence')}
for r in log:   # Chas, round 384: an already-built value matched only by a name check keeps its value but its individual presence and role are unknown until the target and scene are inspected
    if r[0] == 'row646' and r[3] == 'The Dalek Emperor':
        r[IH['presence_confidence']] = 'unknown (matcher found the full alias; wiki target and scene not inspected)'
        for c in ('friends', 'companions', 'monsters', 'foes'):
            if r[IH[c + '_role_confidence']]: r[IH[c + '_role_confidence']] = 'unknown'
conf = collections.defaultdict(set)
for r in log: conf[(r[0], r[3])].add((r[4].split(' ')[0], r[5]))
CONFLICTS = sorted(k for k, v in conf.items() if len(v) > 1)
seenh, held2 = set(), []
for h in held:
    if tuple(h) not in seenh: seenh.add(tuple(h)); held2.append(h)
held = held2
for fn, hdr, rows in (('docs/research/cast_candidates_held_v1.csv', ['beat id', 'name', 'reason held'], held), ('docs/research/cast_decisions_114_v1.csv', HDR, log)):
    with open(fn, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
print('conflicting decisions (same beat and name, different outcome):', CONFLICTS)
print(len(keep), collections.Counter(k['side'] for k in keep), len(held), len(log))
