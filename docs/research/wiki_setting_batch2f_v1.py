"""Research batch 2f (21 Dec 2026): three more interpolated dates replaced by the wiki setting date, after a Doctor check (the wiki page's Doctor must include the beat's Doctor).
Both wikis checked: Tardis Wiki (local dump) and TARDIS.wiki (WebFetch) give the same setting for each; they share ancestry, so this is one source family (status "researched: one wiki page").
On the Cards (comic, Eleventh Doctor): 24 December 2012, Britain. Regeneration Impossible (audio, Eleventh and Twelfth Doctors): London, 26 November 1892. Observation (short story, Fifth Doctor): Africa, circa 40,000 BC.
Held: the beat is a footnote or second-Doctor appearance inside a story whose wiki setting belongs to another Doctor (see docs/research/doctor_mismatch_2f.csv). Run from a repo worktree."""
import importlib.util as u
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
m.B = {
 'CM07-0155': (2012, '24 December 2012 CE', 'day', 'Britain, 24 December 2012', 2012.98),
 'row1630': (1892, '26 November 1892 CE', 'day', 'London, 26 November 1892', 1892.9),
 'P31-0843': (-40000, 'c. 40,000 BCE', 'approximate', 'Africa, circa 40,000 BC', None),
}
m.main()
