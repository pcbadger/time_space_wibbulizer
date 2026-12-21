"""Research batch 2g, single date (21 Dec 2026): The Android Invasion (TV, Fourth Doctor): Tardis Wiki and TARDIS.wiki both give "Oseidon and Devesham, circa 1980". Entered as c. 1980, approximate. See wiki_range_batch2g_v1.py for the ranges. Run from a repo worktree."""
import importlib.util as u
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
m.B = {'85': (1980, 'c. 1980 CE', 'approximate', 'Oseidon and Devesham, circa 1980', 1980.0)}
m.main()
