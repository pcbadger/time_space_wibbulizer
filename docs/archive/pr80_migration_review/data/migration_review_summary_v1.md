# Migration review lists v1 (read-only, no removal recommended)

Beats in data: 7622. Duplicate IDs found: 0 (see duplicate_ids_v1.csv).

## Adaptation-linked beats

219 candidate links from PR 72 (34 tied, 185 directed; none verified or disputed). Differences detected in checked fields: 218. No difference detected in checked fields (manual identity and beat review required, not removable): 1.

## Footnote beats

353 beats carry the footnote media label. They are appearances in another story and may be genuine chronology beats; the label is not evidence of redundancy. Kept, to be merged into the host story (The Dude, 18 Dec 2026).

## Annual story titles against the Tardis wiki annual dump (18 Dec 2026)

`annual_story_titles_wiki_v1.csv` lists the 358 annual-related pages in the wiki dump the owner supplied (titles only; the dump is not in the repo). `annual_beats_vs_wiki_v1.csv` checks the 181 beats whose id or title says annual against it, by normalised title and annual year. The dump covers one part of the wiki: some years are thin (1972 has one page), so a title missing from the list is a strong hint, not proof.

Checked again against eyespider_complete_adventures.csv (annual rows only, pinned commit a0b50a5 of the migration plan branch, the first stop for titles): 88 annual beats are in both lists, 2 only in the wiki, 1 only in eyespider (Night of the Shreek) and 90 in neither. Of the 36 annual beats in the probable-duplicates list, 12 are in both lists and 24 are in neither. Annual year is not used for the verdict (some annuals carried no year on the cover). `annual_titles_missing_from_wiki_vs_eyespider_v1.csv` shows that where a missing title does appear in eyespider it is a different work (another Doctor or medium), not an annual story.

Reverse check (18 Dec 2026): all 232 eyespider annual rows have a beat with the same title in the data, so no annual story listed by eyespider is missing. Wiki annual contents entries that are not in eyespider (76 titles, mostly puzzles, features and in-universe pieces) are treated as not relevant, per The Dude: eyespider is the first stop for what counts as a story. The annual books whose contents sit under "Text stories", "Comic stories" or "Comic strip stories" headings (1985, 2007, 2008, 2010) were re-read and every story in them is in both eyespider and the data.

## The Dude's rulings on the probable duplicates (18 Dec 2026, 18:48)

Recorded in dude_rulings_probable_duplicates_v1.csv. Merge: The Ambassadors of Death, The Dogs of Doom, The Iron Legion, The Star Beast (comics only), The Time Witch, The Nightmare Game, The Rocks from Venus, The War Games, The TV Movie, Dr Who Travels in Space (novel), Robot (3rd Doctor comics, to confirm). Not duplicates: Return of the Daleks (three unrelated stories), The Adventure Games (five episodes), the Dr Who and the Daleks cards. The rest of the Daleks group is in deal_with_later_daleks_v1.csv. Recorded only: nothing merged or applied.
