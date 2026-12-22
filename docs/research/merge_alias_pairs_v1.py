#!/usr/bin/env python3
"""Consolidates the fifteen series-prefixed alias pairs (The Dude, 22 Dec 2026 09:02: "Consolidate all of those and keep the titles without the :").
Each arc part (Hornet's Nest, Demon Quest, Serpent Crest) was listed twice: as "Arc: Title" (first-pass row, interpolated placeholders) and as "Title" (owner-list beat, OL-). The OL- beat survives under its plain title;
the row beat is removed through dropped_new_beats_v1.csv and retired in the registry (IDs never reused). Field-by-field reconciliation (see docs/migration/alias_survivors_v1.csv for the ID links):
- Dates: the survivor keeps its own date in every case. No row carries a better-sourced date; the superseded ones are an interpolation or (row1233, 2011) a DiscCon location line that the Tardis Wiki infobox contradicts ("Hexford, August 2012", which is the survivor's value).
- Locations: the survivor keeps its own except where the row has a more specific first-pass (DiscCon) place and the survivor only a generic one: OL-AG-SC1 (Aleppo cache inside the Skishtari egg), OL-AG-SC4 (The Autumn Palace, Robotov Empire), OL-AG-SC5 (Hexford / Rebel Moon). The y positions stay.
- Cast, monsters, media, Doctor: identical or the survivor's is fuller (OL-AG-DQ5 has Time Lords).
Run from a repo worktree before a build (it edits only the sanctioned CSVs)."""
import csv, io
D = 'docs/eyespider_combined_list/'
PAIRS = [('row1220', 'OL-AG-HN1'), ('row1221', 'OL-AG-HN2'), ('row1222', 'OL-AG-HN3'), ('row1223', 'OL-AG-HN4'), ('row1224', 'OL-AG-HN5'),
         ('row1225', 'OL-AG-DQ1'), ('row1226', 'OL-AG-DQ2'), ('row1227', 'OL-AG-DQ3'), ('row1228', 'OL-AG-DQ4'), ('row1229', 'OL-AG-DQ5'),
         ('row1230', 'OL-AG-SC4'), ('row1231', 'OL-AG-SC2'), ('row1232', 'OL-AG-SC1'), ('row1233', 'OL-AG-SC3'), ('row1234', 'OL-AG-SC5')]
TITLES = {}
LOC = {  # survivor: (new location text, source text)
 'OL-AG-SC1': ('An underground cache of treasures below the deserts outside Aleppo, actually within an imagined environment inside the Skishtari egg (DiscCon); Hexford, 1861 (Tardis Wiki infobox)', 'first-pass row1232 (DiscCon location text), merged into OL-AG-SC1 when the alias pair was consolidated (The Dude, 22 Dec 2026)'),
 'OL-AG-SC4': ('The Autumn Palace, the Robotov Empire (DiscCon)', 'first-pass row1230 (DiscCon location text), merged into OL-AG-SC4 when the alias pair was consolidated (The Dude, 22 Dec 2026)'),
 'OL-AG-SC5': ('Hexford / Rebel Moon', 'first-pass row1234 (DiscCon location text); Tardis Wiki infobox setting "Hexford, Rebel Moon"; merged into OL-AG-SC5 when the alias pair was consolidated (The Dude, 22 Dec 2026)'),
}
raw = open(D + 'dropped_new_beats_v1.csv', 'rb').read()
text = raw.decode('utf-8-sig'); have = {r['beat id'] for r in csv.DictReader(io.StringIO(text))}
import json, glob
B = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f, encoding='utf-8'))['beats']: B[b['id']] = b
buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); n = 0
for row, ol in PAIRS:
    if row in have: continue
    t = B[row]['title']
    w.writerow([row, t, 'Alias of %s "%s" (same work, same Doctor, same arc part: the arc part titles are often wrongly quoted by the anthology title); consolidated into the owner-list beat, which keeps the plain title (The Dude, 22 Dec 2026 09:02)' % (ol, B[ol]['title'])]); n += 1
if n:
    if not raw.endswith(b'\n'): raw += b'\n'
    open(D + 'dropped_new_beats_v1.csv', 'wb').write(raw + buf.getvalue().encode())
rows = []
for ol, (loc, src) in LOC.items():
    why = 'Alias pair consolidated (The Dude, 22 Dec 2026 09:02): more specific first-pass place carried from the removed row beat; the y position is unchanged'
    rows += [[ol, 'location', json.dumps(loc), why], [ol, 'v2.locationSource', json.dumps(src), why]]
cp = D + 'beat_corrections_v1.csv'
cur = open(cp, encoding='utf-8', newline='').read()
if '"Alias pair consolidated' not in cur and 'Alias pair consolidated' not in cur:
    b2 = io.StringIO(); csv.writer(b2, lineterminator='\n').writerows(rows)
    open(cp, 'a', encoding='utf-8', newline='').write(('' if cur.endswith('\n') else '\n') + b2.getvalue())
# the ledger: the four "held: possible alias" rows now point at the survivor and say resolved
lp = 'docs/research/story_evidence_ledger_v1.csv'
with open(lp, newline='', encoding='utf-8') as f: led = list(csv.reader(f))
MAP = dict(PAIRS); fixed = 0
for r in led:
    if len(r) > 6 and r[1] in MAP and r[6].startswith('held'):
        sv = B[MAP[r[1]]]; r[0] = sv['title']; r[3] = '%s %s (survivor value, status %s)' % (sv['year'], sv['yearLabel'][:60], sv['v2'].get('dateStatus')); r[6] = 'resolved: alias pair consolidated into %s (22 Dec 2026); the survivor already carries this date and place, so nothing changes' % MAP[r[1]]; r[1] = MAP[r[1]]; fixed += 1
with open(lp, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
print(n, 'dropped rows added,', len(rows), 'correction rows,', fixed, 'ledger rows retargeted')
# the old-to-survivor link (needs the registry after a build; rerun after the build to write it)
import os
bp = 'docs/migration/beat_ids_v1.csv'
if os.path.exists(bp):
    bt = {r['legacy beat id']: r for r in csv.DictReader(open(bp, encoding='utf-8-sig'))}
    if all(a in bt and o in bt for a, o in PAIRS):
        out = [[a, bt[a]['beat id'], bt[a]['story id'], o, bt[o]['beat id'], bt[o]['story id'], 'alias pair consolidated; survivor keeps the plain title'] for a, o in PAIRS]
        with open('docs/migration/alias_survivors_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh, lineterminator='\n'); w.writerow(['retired legacy beat id', 'retired beat id', 'retired story id', 'surviving legacy beat id', 'surviving beat id', 'surviving story id', 'relation']); w.writerows(out)
        print(len(out), 'survivor rows written')
