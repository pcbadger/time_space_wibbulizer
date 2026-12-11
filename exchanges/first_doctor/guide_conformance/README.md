# First Doctor: conformance to the merged build guide (research only, no merge)

Branch `first-doctor-guide-conformance`, from `first-doctor-reconciled-candidate` (680bf8b) plus main 254836c (build guide merged). Nothing here edits the production JSON, `cast_list.csv`, the schema, the app, or the accepted reconciled candidate. Transit values are not changed.

## What was checked and what changed

| Guide rule | Result |
| --- | --- |
| Flag names (3.2.2, 5.2): `year-placeholder`, `year-interpolated`, `year-chained`, `year-floored` | 76 rows used the legacy `placeholder` flag. Renamed to `year-placeholder` in `conformed_candidate.csv` only (the original candidate is untouched). No `year-chained` flags exist. |
| Friends and foes (3.5 s4, 5.2) | 383 rows. after The Dude's rulings (11 Dec 2026): Bret Vyon and Oliver Harper are added to `cast_list.csv` as friends; Sida and Robert did not travel with the Doctor and are not tracked (listed in `not_tracked`). 375 rows are clean (5 of them have a non-tracked character) and 8 are blank (unknown). `friends_foes_proposal.csv` has the split. The legacy `companions` column is kept. Two foes appear: The Master (AUD-1-014) and The Monk (AUD-1-094). |
| Side by character, Master foe, K9 friend | `cast_side_proposal.csv` lists the 23 characters used. Sides are proposed from `role_or_group`, plus the rulings. Four are pending because they are not in `cast_list.csv`. |
| `Solo` rules (5.2) | 33 plain `Solo` rows, none with a foe named in the event or note. Six rows have qualified markers (`Solo (with 12th Doctor)`, `Solo (while travelling with Vicki and Steven)`): see `solo_review.csv`. They do not meet the positive-evidence rule as written and need review. |
| Encounter cast not in `companions` | `AUD-1-113` *The Kraken of Hagwell* has a blank legacy `companions`. Its event text names Brigadier (friend) and The Master (foe) as encounter cast. See `encounter_cast_followup.csv`. Proposed only, physical presence to be verified. No other row uses this pattern. |
| `short` and `mini` (5.2.1) | 88 `short` rows (Short Trips, annual and anthology text stories) fit the new `short` meaning. No First Doctor screen mini or animation rows were found, so no `mini` rows are proposed. |
| Transit (5.2) | Not changed. Legacy values remain (`vortex` 294, blank 66, `local` 12, `eddy` 3, `stationary` 3, `space` 3, `scoop` 1, `origin` 1), and the transit review is deferred. |
| Chained years, mentions, multi-Doctor | No chained years in the data. 12 rows carry the `multi-doctor` flag; one beat per Doctor already holds. The beat-level presence of each Doctor has not been re-verified here. |

## Files
- `conformed_candidate.csv`: the reconciled candidate with `placeholder` renamed and three added columns (`friends_proposed`, `foes_proposed`, `cast_side_status`). All other columns are unchanged.
- `friends_foes_proposal.csv`, `cast_side_proposal.csv`, `solo_review.csv`, `encounter_cast_followup.csv`.

## Limits
- The friend/foe split is carried from the legacy column. Beat-level physical presence is not re-verified against story evidence.
- Sides are proposals until The Dude confirms them. Vehicles and characters that are neither need a ruling.
- Not done: First Doctor gate status is unchanged at 90 percent (Chas's rubric). The missing `integration_metrics_exchange29.csv` is still missing.

## Branch note (11 Dec 2026)
All First Doctor work is consolidated on this branch. It now contains `first-doctor-exchange-30`, `first-doctor-ex29-archive-import` and `first-doctor-reconciled-candidate` (already ancestors), and the merged `first-doctor-clive-review-ex32` and `first-doctor-exchange-31`. The older branches are left in place and untouched.

## Guide change on this branch
`docs/build_guide.md` 3.5 section 4 now states who counts as a friend: travelled with the Doctor in the TARDIS over two or more stories, with exceptions case by case (for example Sara Kingdom, Bret Vyon, Liz Shaw). Documentation only, for The Dude to review.
