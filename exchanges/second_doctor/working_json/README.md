# Second Doctor working JSON (not production)

`doctor_02_working.json` is a working copy for review, built by `build_working_json_v1.py` (rerun it from the repo root). `data/doctor_02.json` and every other `data/` file are not touched; nothing here is a production beat, a merge or an approval.

## What is in it
- The 155 beats of `data/doctor_02.json`, unchanged and in their stored order.
- 167 candidate beats (the 168 candidate rows; the two source IDs of *Daleks Invade Zaos* are one story and one beat, `sourceIds` keeps both). Each candidate beat uses its source ID as `id` and `storyId`; no production IDs are assigned.
- `companionBranches` copied unchanged.

## How a candidate beat is filled
- `title`, `era`, `event`, `category`: from the source rows. Prose short stories use category `novel` and an era starting `Short Story`, matching the stored Second Doctor file (the app reads a stored `short` as a screen mini-episode).
- `location`, `year`, `yearLabel`, `y`: from the location, date and band files in `exchanges/second_doctor/inventory`. `y` follows the placement rules in the guide (3.2.1) by keyword; where a story names no place it is set mid-band. Years that are only a publication bearing carry the flag `year-placeholder`, one undated story is `year-chained`, and settings not named carry `setting-inferred`.
- `friends`, `companions`: the cast carried across the Doctor's beats in the story (INFERRED, owner-accepted rule); blank where unknown; `Solo` only for the one owner ruling. `foes` is blank (not assessed).
- `transit`: left blank (shows as UNKNOWN in the app); the blank-transit policy is still open.
- Order: each candidate sits after the last stored beat of its cohort window (A to E, Season 6B), in the order source ID within category. Order inside a window is not exact. Candidates with no named companion (`window: unspecific`) and those that name only Jamie (`B-E`) carry the flag `order-window-only`; the unspecific block is at the end of the file, which is an arbitrary position.
- `note`: the story's publication or release (format, collection, publisher) and, where the setting is stated, where it is set. Nothing about how dates or places were checked. Most candidate notes say little about the plot, because the research files hold few plot summaries: 135 notes have a setting sentence and 32 give the publication line only.

## Other files
`checks_v1.csv` (build checks), `placement_v1.csv` (where each candidate sits), `field_sources_v1.csv` (y rule, year kind, band, cast status per candidate), `notes_audit_v1.csv` (every candidate note).

App load: a headless load of a copy of the app with this file in place of data/doctor_02.json raised no JavaScript errors (the Tailwind and font CDNs were blocked in the test environment and two files returned 404); I could not confirm the beat count the app read, so plotting is not checked. Candidate beats are provisional candidates, not verified visits.

## Update (round 127)
- Each candidate beat now carries `"conformedDataset": true` so the current app keeps its y value, shows blank cast as unknown and blank transit as unknown. The 155 production beats are untouched and stay legacy. The file as a whole is still not a conformed dataset.
- `partition_reconciliation_v1.csv`: 296 source keys, 168 candidates all emitted (Zaos alias through `sourceIds`), 128 remainder all not emitted, 0 failures.
- `app_load_check_v1.csv`: app loads 322 beats and plots 322, no page errors.

## Update (The Dude, 12 Dec 05:42): regeneration
The last Second Doctor story before regeneration is The Night Walkers, not The Two Doctors. In this working file only:
- beat `52` is now plain "The Two Doctors" (regeneration wording and `regen` flag removed);
- the stored comic beat `COM-2-TVC15` (title now spelled "The Night Walkers (TV Comic)") moves to the end of the file and carries the regeneration marker.
These are the only two production beats that differ from `data/doctor_02.json`, and that file is still unchanged. Open point: the stored beat says TV Comic #834-837 (1967), while the comics source row CM01-0054 says #934-936; its year and y have not been changed.

## Update (The Dude, 12 Dec 05:45): issue numbers
The Dude asked to trust the newer research: The Night Walkers is TV Comic #934-936 (comics row CM01-0054), so the legacy #834-837 metadata no longer applies. Beat `COM-2-TVC15` now reads era "Comic • TV Comic #934-936", year 1969 (publication year; part three dated 22 November 1969 per the story's wiki page, a publication date and not an in-story date, flagged `year-placeholder`), location "Earth", companions blank (the inherited John and Gillian cast belonged to the old identity and is not shown), transit blank, and a story-and-creation note. The y value is unchanged. `app_load_check_v2.csv` re-runs the app check on this revision.

## Update (The Dude, 12 Dec 05:48)
- The Night Walkers (`COM-2-TVC15`): The Dude has read it; it is set in England, probably the Home Counties. Location is now "England — Home Counties (probable)", y 2.5 (Home Counties band, as other Home Counties beats here), and the note says so. Cast and transit remain unknown.
- The `echo` flag is removed from every beat that had it: `PDA-32` Heart of TARDIS, `PDA-36` Independence Day and `PDA-60` The Colony of Lies. Nothing else about those beats changed.
- `app_load_check_v3.csv` supersedes v2 with corrected counts (unspecific block positions 291-321, 32 touching steps, 57 vs 58 unknown cast, the COM-2-TVC15 exception, and y 2.5 as a display bearing).
