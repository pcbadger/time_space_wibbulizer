"""Research batch 2c (21 Dec 2026): the four Jago & Litefoot and Paternoster beats whose wiki year breaks the series-order bearing. The Dude, 21 Dec 2026 08:48: "If the wiki years break
series order tests, adjust the series order tests." The wiki year replaces the interpolated bearing; tests/test_spinoff_placement.py now checks series order only among beats still interpolated. Run from a worktree."""
import importlib.util as u
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
m.B = {
 'row1683': (1893, '1893 CE', 'year', 'London, 1893', None),
 'row1684': (1893, '1893 CE', 'year', 'London and Kempston-Hardwick, Bedfordshire, 1893', None),
 'row1749': (1890, '1890 CE', 'year', 'London, 1890', None),
 'row1750': (1889, '1889 CE', 'year', 'Warminster Priory, Cumbria, 1889', None),
}
m.main()
