"""Research batch 2l (21 Dec 2026): six Torchwood: Miracle Day episodes (spin-off; Doctor Who is exhausted for the wiki route). Both wikis checked (Tardis Wiki dump, TARDIS.wiki fetched 21 Dec 2026); the same setting on both. Our interpolated fractions already fall inside 2011, so they are kept to order the episodes within the year; Held: The New World (both wikis say 18 to 21 March 2011, but the series is placed by The Dude's 16 Dec ruling two years after Children of Earth, over a couple of months, and a March start would move the whole series; a decision for The Dude).
One source family, status "researched: one wiki page", medium. Held: To the Last Man, Fragments and The War Factory (more than one setting year). Run from a repo worktree after a build."""
import importlib.util as u
s = u.spec_from_file_location('m', 'docs/research/wiki_setting_batch2b_v1.py'); m = u.module_from_spec(s); s.loader.exec_module(m)
Y = (2011, '2011 CE', 'year')
m.B = {
 'V2-TORCHW-0071': Y + ('Washington DC, Atlanta and Cardiff, 2011', None),
 'V2-TORCHW-0072': Y + ('Washington DC, Los Angeles and Cardiff, 2011', None),
 'V2-TORCHW-0073': Y + ('Cowbridge and San Pedro Overflow Camps, 2011', None),
 'V2-TORCHW-0074': Y + ('Los Angeles, Cowbridge and San Pedro Overflow Camps, 2011', None),
 'V2-TORCHW-0076': Y + ('Swansea, Colasanto Residence and Langley, 2011', None),
 'V2-TORCHW-0078': Y + ('Shanghai, Buenos Aires, Swansea, Los Angeles and Langley, 2011', None),
}
m.main()
