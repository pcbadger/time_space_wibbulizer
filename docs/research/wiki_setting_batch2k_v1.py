"""SUPERSEDED on 21 Dec 2026: the three rows were withdrawn by hold_2k_aliases_v1.py (Chas review, PR 125). Research batch 2k (21 Dec 2026): three Fourth Doctor audios from the Hornet's Nest and Demon Quest series whose TARDIS.wiki page gives one setting with a date: Hive of Horror (Nest Cottage, 24 December 2010), The Demon of Paris (Paris, June 1894), Starfall (New York City, 12 July 1976).
Wikis: TARDIS.wiki fetched 21 Dec 2026. The Tardis Wiki (Fandom) dump does not hold these pages and a live Fandom fetch is not permitted, so only ONE wiki was checked: status "researched: one wiki page", medium, and the ledger says Tardis Wiki was not checked.
Held: A Shard of Ice ("The Murgin Pass, 1847": our location says an alien world, so the setting needs checking before the date is used) and the multi-setting episodes of the same series (The Relics of Time, Sepulchre, The Dead Shoes, The Circus of Doom: a frame in 2010 or 2011 plus an embedded story). Run from a repo worktree after a build."""
import importlib.util as u, csv
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
m.B = {
 'row1224': (2010, '24 December 2010 CE', 'day', 'Nest Cottage, 24 December 2010 (TARDIS.wiki)', 2010.98),
 'row1226': (1894, 'June 1894 CE', 'month', 'Paris, June 1894 (TARDIS.wiki)', 1894.45),
 'row1228': (1976, '12 July 1976 CE', 'day', 'New York City, 12 July 1976 (TARDIS.wiki)', 1976.53),
}
m.main()
import json, glob
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
extra = [[beats['row1227']['title'], 'row1227', 'date', '%s %s (interpolated)' % (beats['row1227']['year'], beats['row1227']['yearLabel']), 'TARDIS.wiki "The Murgin Pass, 1847"; our location says an alien world; Tardis Wiki not checked (not in the dump)', 'TARDIS.wiki only', 'held: the setting needs checking before the date is used']]
for bid in ('row1224', 'row1226', 'row1228'):
    for r in old:
        if len(r) > 6 and r[1] == bid and r[2] == 'date' and r[6].startswith('applied'): r[5] = 'TARDIS.wiki only: the Tardis Wiki (Fandom) page is not in the dump and could not be fetched, so one wiki was checked'; r[6] = 'applied in research batch 2k'
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + extra)
