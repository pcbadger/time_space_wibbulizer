# First Doctor: check against the new companion pages (research only, nothing applied)

Source: `tardis_pages_6.zip` from The Dude (131 saved pages, 11 Dec 2026; 136 pages cumulative with the five added at 14:18), converted into `input_data/csv` and `input_data/markdown` (36 CSV, 95 markdown; log in `input_data/html_conversion_log_companions_2026-12-11.csv`). No file in `data/`, `docs/` or any frozen First Doctor file was changed.

## What was compared
Appearances pages for the First-era companions that arrived: Susan Foreman, Barbara Wright, Ian Chesterton, Steven Taylor, Katarina, Sara Kingdom, Dodo Chaplet (Vicki, Bret Vyon and Oliver Harper have no Appearances page in the zip). Matching is by normalised title only, so spelling variants show up as misses. Results are leads, not findings.

1. `companion_appearances_vs_first_candidate.csv` (all rows of the seven pages, with a check result). 472 of 621 rows match the title of a First Doctor candidate beat; 67 more are on the First Doctor Appearances page without a candidate beat (novelisations, mentions and the rulings above); 55 are listed for other Doctors only; 25 are on no Doctor page in the repo (mostly companion-only stories); 2 are tagged First Doctor in a master without a candidate beat (Cold Fusion, The Little Things; both already ruled).
2. `first_tagged_master_rows_not_in_candidate.csv`: of 301 prose, comics, audio and games rows tagged First Doctor in the masters, 22 are not in the frozen candidate. 19 already have a ruling (rulings.md or the ex29 disposition). **Three have no disposition anywhere in the First Doctor files:** *The Union* and *The Martian Invasion of Planetoid 50* (Big Finish Once and Future, multi-Doctor), and *Return to Marinus* (First Doctor Unbound).
3. `beat_companion_not_on_appearances_page.csv`: 507 beat and companion pairs in the candidate were checked. 473 are corroborated by the companion's Appearances page. 34 pairs (21 distinct beat IDs) are not, most from title variants, six audios from absent listings.
4. `proposed_updates_not_applied.csv`: seven proposals (CP-001 to CP-007) for Chas and The Dude. None is applied.

## Things to note
- The wiki title for NEW-1-043 is "...in the Matter of the Ram's Skull", not "Case".
- Hartnell-era novelisations and the Prisoners of Time chapter titles are not handled by the candidate; see CP-005.
- No new beat is proposed. The First Doctor figure stays 90% and frozen; this is evidence for review, not a reopening.

## Pages not delivered (21 of 152)
14 `X Doctor/Non-valid sources` pages (all except the Ninth and Fifteenth, which arrived earlier), `Vicki/Appearances`, `Bret Vyon/Appearances`, `Oliver Harper/Appearances`, `Captain Jack Harkness/Appearances`, `Madame Vastra/Appearances`, `Handles/Appearances`, `Lady Serena`. The Dude said some do not exist; the list is in `input_data/html_conversion_README.md` addendum.

## Update after Chas's PR #9 review (14:15)
Fixed the malformed CP-006 row (unquoted commas); both proposal and mismatch CSVs now parse with a constant column count. The distinct beat count is 21 not 19. CP-001 is independently supported; CP-004 is now recommended as variant-only pending The Dude's scope ruling. Six audio cast discrepancies were checked against pages read (not all publisher pages): four are supported, Flywheel Revolution does not name Steven, and The Temple of Light conflicts (Vicki only). See the evidence columns. Nothing was changed.

## Update 14:20: Chas's follow-up and five more pages from The Dude
- AUD-1-045 (The Temple of Light): publisher news page read; recorded as a companion-only encounter candidate with Barbara and Ian held. New proposal CP-008 (before and after, proposal only). White Ship and Stardust and Ashes publisher credits added. Flywheel Revolution stays blank.
- New pages added (`input_data/html_conversion_log_companions_batch2_2026-12-11.csv`): `Vicki Pallister Appearances.csv`, `Vicki Pallister.md`, `Jack Harkness Appearances.csv`, `Vastra Appearances.csv` and `Jack Harkness.csv` (the page titled "Jack Harkness" in quotes, a 16-row table; not checked against `Captain Jack Harkness.csv`). The Vicki Appearances CSV has 68 rows; the comparison file has 68 rows, 57 with a candidate pointer by title and 11 blank (page rows, not beats; title match is not participation). 10 of the 68 candidate beats that list Vicki are not on her page (`vicki_beats_not_on_appearances_page.csv`), mostly title variants; The Three Doctors (Time Eddy) listing Vicki and The Temple of Light (Vicki-only, above) are worth a look. Jack and Vastra are not First Doctor companions, so no comparison was run.
- Still not delivered: Bret Vyon, Oliver Harper, Handles Appearances, Lady Serena and the 14 Doctor Non-valid sources pages.

## Update 14:22
Corrected counts after Chas: Vicki Appearances has 68 rows (not 62), 57 populated candidate pointers and 11 blank. Cumulative import is 136 pages (131 + 5): 40 CSV and 96 markdown. New CP-009 (MD-1-S10, The Three Doctors): proposal to hold the cast as blank/uncertain rather than `Solo (while travelling with Vicki and Steven)`; proposal only, The Dude to rule.
