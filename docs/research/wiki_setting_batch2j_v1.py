"""Research batch 2j (21 Dec 2026): Old Boys (short story, Sixth Doctor; four beats for the same story): "England, September 1986" on Tardis Wiki and TARDIS.wiki. The beat's media label is Prose, which matches a wiki short story. Entered as September 1986 (month).
Run from a repo worktree after a build. Dr. Third is in wiki_range_batch2j_v1.py."""
import importlib.util as u
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
S = 'England, September 1986'
m.B = {b: (1986, 'September 1986 CE', 'month', S, 1986.7) for b in ('P31-1028', 'P31-1028/r11Sixt', 'P31-1028/r495Sixt', 'P31-1028/r508Sixt')}
m.main()
