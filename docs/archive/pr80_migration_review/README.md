# PR 80 archive: migration review lists (read-only)

Archived from draft PR 80 (branch `migration-review-clive`, rebased head 9ba334d). Lists from 17 to 19 December 2026 (7,622 beats then; main now has 7,314). No removal was made on the strength of any list.

## data/
- `migration_review_summary_v1.md`: overview and The Dude's rulings.
- `adaptation_beats_review_v1.csv`: 219 adaptation-linked beats with the differences detected.
- `footnote_beats_review_v1.csv`: 353 footnote-labelled beats, kept to be merged into their host story (not redundant).
- `annual_story_titles_wiki_v1.csv`, `annual_beats_vs_wiki_v1.csv`, `annual_titles_missing_from_wiki_vs_eyespider_v1.csv`: annual story titles checked against the wiki dump (titles only; the dump is not in the repo) and against the Eyespider list.
- `probable_duplicates_v1.csv`, `probable_duplicates_summary_v1.md`: 440 same-title groups needing manual review (generated on the data of draft PR 82).
- `dude_rulings_pr80_review_v1.csv`, `dude_rulings_probable_duplicates_v1.csv`: The Dude's rulings, 38 rows. They are already consolidated in `docs/migration/historical_rulings_v1.csv`; these are the original per-list records.
- `deal_with_later_daleks_v1.csv`: the unresolved Dalek cases, kept on the "deal with later" list until The Dude has seen them.

Left out as already on main or empty: `divergent_adaptation_checks_v1.csv` (identical copy in `docs/migration/`) and `duplicate_ids_v1.csv` (no rows).

## scripts/ and tests/
Reference copies of `migration_candidates_v1.py`, `probable_duplicates_v1.py`, `annual_title_check_v1.py` and `tests/test_migration_candidates.py.txt`.

The test is stored as `.py.txt` (bytes unchanged) so test discovery never collects it: it imports a module that is not on main. Rename it back to run it from a full checkout of the PR 80 branch.

## Decision carried over from PR 80's `docs/tech_debt.md`
Shada: the Curator reading of Tom Baker's VHS narration is a fan theory, left out of the data and the migration. May return with the variant Doctors work. (The Dude, 18 Dec 2026; source: line 47 of `docs/tech_debt.md` at commit [9ba334d](https://github.com/pcbadger/time_space_wibbulizer/blob/9ba334dbf22ffaf0835956d3f202d5718014be6e/docs/tech_debt.md#L47) on the PR 80 branch.)
