# First Doctor: conformance to the merged build guide (research only, no merge)

Branch `first-doctor-guide-conformance`. It is the single consolidated First Doctor branch. It contains `first-doctor-exchange-30`, `first-doctor-ex29-archive-import`, `first-doctor-reconciled-candidate` (including the readiness checkpoint commit 52beaea), `first-doctor-clive-review-ex32`, `first-doctor-exchange-31`, and main 254836c (the merged build guide). The earlier branches are left in place and unmodified.

## What this branch changes (scope)
- **Research files:** everything under `exchanges/first_doctor/guide_conformance/`. The accepted `reconciled_candidate.csv` is unchanged.
- **Documentation:** `docs/build_guide.md` 3.5 section 4 (who counts as a friend, existing registered allies and foes still tracked where physically present).
- **Cast list:** `docs/cast_list.csv` has two rows added on this branch, Bret Vyon and Oliver Harper, authorised by The Dude on 11 Dec 2026. The location column reads "Proposed (no dataset branch yet)", so this claims no existing production branch.
- **Not changed:** production JSON, schema, app, transit values, archived `afterTV`, the accepted candidate. No merge to main is requested.

## What was checked and what changed

| Guide rule | Result |
| --- | --- |
| Flag names | 76 rows used the legacy `placeholder` flag and were renamed `year-placeholder` in `conformed_candidate.csv`. 24 of them already had `year-placeholder`, and the repeated token was removed (order and other flags kept). `flag_changes_log.csv` records the 76 before and after values. No other field differs from the accepted candidate. No `year-chained` rows exist. |
| Friends and foes | The split is carried from the legacy `companions` column and has not been independently verified story by story. Status counts: 331 carried from the legacy column; 33 inherited `Solo` (withheld, not evidence-verified); 6 qualified `Solo` (withheld, review); 7 blank (unknown, not confirmed absence); 5 with a non-travelling character not tracked; 1 proposed from publisher sources (Kraken). `Solo` is used only with positive beat-level evidence, and none is currently asserted. |
| Twice Upon a Time | Another Doctor being physically present does not make him a crew member. His participation is recorded separately, and the Doctor is not inferred alone (`solo_review.csv`). |
| Side by character | `cast_side_proposal.csv`: Master foe (owner-confirmed) and Brigadier friend (registry key). K9 is a guide ruling (always a friend), not a row in this First Doctor proposal. |
| Bret Vyon and Oliver Harper | Added as authorised. Bret travelled with the Doctor (not necessarily in the TARDIS) in *The Daleks' Master Plan*. Oliver's trilogy is the Companion Chronicles (*The Perpetual Bond*, *The Cold Equations*, *The First Wave*), not the First Doctor Adventures range. |
| Sida and Robert | Not tracked (The Dude). Sida did not travel. Robert is a framing and guest character in *Home Truths* and *The Drowned World*. Both remain in the legacy cast and the story notes with the exclusion reason. |
| Kraken of Hagwell (AUD-1-113) | The publisher confirms the First Doctor encounters the Brigadier and the Master in the confrontation. Proposed: Brigadier (friend), The Master (foe), single Hagwell beat, no `Solo`, scene-level duration not verified, no claim of cast completeness. The 1972 date remains the UNIT proxy. Archived `afterTV` and transport are not overwritten. Other encounter patterns and the 12 multi-Doctor rows still need a separate audit. |
| `short` and `mini` | 88 `short` rows and no `mini` rows: format triage only, not verified story by story. |
| Scope difference | `nonphysical review` is now review-only, not part of the physical timeline (guide 8.1 and 8.5). |
| Transit | Not changed. The legacy values remain. |

## Files
`conformed_candidate.csv`, `flag_changes_log.csv`, `friends_foes_proposal.csv`, `cast_side_proposal.csv`, `solo_review.csv`, `encounter_cast_followup.csv`.

## Still outstanding
The 90 percent research checkpoint is attained and retained. Outstanding: the remaining gate and evidence work, the missing `integration_metrics_exchange29.csv`, the y-range ruling, the transit review, production migration, a bounded audit of the 12 multi-Doctor rows and other encounter-cast evidence (with source and field log and stable IDs), and sides for any new characters. Legacy casts are not claimed as verified.
