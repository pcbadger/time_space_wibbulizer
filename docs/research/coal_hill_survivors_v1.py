#!/usr/bin/env python3
"""Horror of Coal Hill: one beat per Doctor (The Dude, 22 Dec 2026 08:55). Writes docs/migration/duplicate_beat_survivors_v1.csv (old-to-survivor links, BT and DW columns from the registry)
and records in the evidence ledger that the three later scenes' 1963.5 plotting position is NOT a verified scene date (reviewer, PR 134; the later scenes are framing scenes in later decades).
Run from the repo root after a build. Idempotent."""
import csv, os
PAIRS = [('V2-THIRDD-0465', 'V2-THIRDD-0466', 'Third Doctor scene'), ('P31-0448', 'P31-0448/r386Elev', 'Eleventh Doctor scene'), ('P31-0392', 'P31-0392/r179Twel', 'Twelfth Doctor scene')]
bt = {r['legacy beat id']: r for r in csv.DictReader(open('docs/migration/beat_ids_v1.csv', encoding='utf-8-sig'))}
rows = [[a, bt[a]['beat id'], bt[a]['story id'], o, bt[o]['beat id'], bt[o]['story id'], 'Horror of Coal Hill, %s: duplicate of the wiki-evidenced beat; one beat per Doctor (The Dude, 22 Dec 2026). Its three correction rows (title, media, mergedFootnoteFrom) only recorded the 18 Dec footnote merge, so nothing unique is lost' % what] for a, o, what in PAIRS]
with open('docs/migration/duplicate_beat_survivors_v1.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['retired legacy beat id', 'retired beat id', 'retired story id', 'surviving legacy beat id', 'surviving beat id', 'surviving story id', 'note']); w.writerows(rows)
lp = 'docs/research/story_evidence_ledger_v1.csv'
with open(lp, newline='', encoding='utf-8') as f: led = list(csv.reader(f))
have = {(r[1], r[2]) for r in led if len(r) > 6 and 'scene date unresolved' in r[6]}
for _, o, what in PAIRS:
    if (o, 'date') in have: continue
    led.append(['Doctor Who and the Horror of Coal Hill', o, 'date', '1963.5 (story-level plotting position; Tardis Wiki infobox "Coal Hill School, 1963")', 'The %s is a later framing scene of a 1963 story; 1963 is the story setting, not this scene\'s date. No replacement date is proposed' % what.lower(), 'Tardis Wiki (dump) infobox only', 'held: scene date unresolved (not verified chronology)'])
with open(lp, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
print(len(rows), 'survivor rows')
