# PR 72 archive: broad-class review v1 (read-only)

Archived from draft PR 72 (branch `broad-class-clive`, head f91226c). The review is historical evidence from 16 to 17 December 2026. Counts are from that time (7,618 beats then; main now has 7,314). Nothing was applied to `data/*.json`.

## data/
- `broad_class_summary_v1.md`, `broad_class_review_v1.csv`: first pass over 3,003 weak or default-placed beats (599 fully resolved to a broad class, 20%).
- `broad_class_setting_only_v1.csv`, `broad_class_mixed_v1.csv`, `broad_class_untitled_v1.csv`: stories where only the setting is known, where earth and space votes disagree, and beats with no title.
- `broad_class_stories_v1.csv`, `broad_class_stories_summary_v1.md`: story-level pass for the 2,154 beats the first pass left unknown (1,924 stories).
- `broad_class_rulings_v1.csv`: The Dude's rulings on specific beats (setting, species, era).
- `broad_class_clues_v1.csv`, `dwm_clues_v1.csv`: keyword clues, and issue-level clues from Doctor Who Magazine (titles and issue numbers only).
- `adaptation_links_v1.csv`, `adaptation_inheritance_proposed_v1.csv`: 219 candidate adaptation links (none verified or disputed) and a proposed inheritance rule, not applied.
- `broad_class_input_manifest_v1.csv`: the input files and hashes the run used.
- `broad_class_spot_check_v1.md`: spot check of the results.

## scripts/ and tests/
Reference copies of `broad_class_v1.py`, `story_class_v1.py`, `dwm_clues_v1.py`, `adaptation_links_v1.py`, `input_manifest_v1.py` and `tests/test_broad_class.py.txt`. They read local dumps that are not in the repository.

The chronology report work moved on to `docs/migration/beat_chronology_report_v1.csv` and the class work to `story_classes_v1.py` on main.

The test is stored as `.py.txt` (bytes unchanged) so test discovery never collects it: it changes directory and reads files that are not in this layout. Rename it back to run it from a full checkout of the PR 72 branch.
