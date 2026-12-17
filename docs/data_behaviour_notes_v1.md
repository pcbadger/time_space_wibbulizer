# How the data actually behaves: working notes (Clive, 16 Dec 2026)

Things that are true of the build and the data but are easy to learn the hard way. Each item says how I know it. "Checked 16 Dec" means I re-read the code or the file while writing this note; "observed" means I saw it while working and did not re-test it just now.

## 1. Two orders and one date, and they disagree

* `year` is the story's in-universe calendar date. `v2.masterGroup` / `v2.masterOrder` is the position in the master list. `mainlineOrder` is the order the Doctor lived the stories (observed: only 395 beats carry it, 37 of them TV).
* They are not interchangeable. 13 consecutive TV pairs by `mainlineOrder` run backwards in calendar date (The Rescue 2493 then The Romans 64; The Keys of Marinus 2900 then The Aztecs 1460; The Chase 3450 then The Time Meddler 1066; and ten more). So "interpolate a weak beat between its TV neighbours" only works where the neighbours' dates run forwards: this is why the present-day interpolation reached 59 of 320 candidate beats (78 had anchors running backwards).
* `afterTV` is the Eyespider anchor (the TV story a beat is placed after). It is order information, not a date.

## 2. What "weak" and "default" mean (checked 16 Dec, `build_v2.py` `_placement`)

* `v2.placement` is `default` when the location contains "inferred: ", or is a generic place name after stripping brackets and parentheses (the `_GENERIC` set: London, Cardiff and similar), or starts "unnamed", "unspecified" or "unknown". Otherwise `deliberate`.
* So a place The Dude chose on purpose, if it is just "London", still counts as `default`. K9 London 2050 shows as weak for this reason. Counts of "weak" or "unplaced" beats therefore overstate what is really unplaced.
* "Weak population" (3,131 on main; 3,047 after PR 74) is `default` placement or `unknownLocationProxy`. It is a location measure, not a date measure.
* A "good date" for spin-off purposes is a stored `v2.dateStatus` whose first word is not inferred, interpolated, placeholder, matched or "pass 2 fuzzy". Some labels also contain "midpoint", "PLACED" or "placeholder" and are weak whatever the status says.
* Many beats flagged `interpolated` already existed before this week (for example Shadow of the Past, 1970.0, "interpolated between Silurians and Ambassadors of Death in the master order"). Re-interpolating them is a second guess on a first guess, not a new source.

## 3. Order of operations in `build_v2.py` (checked 16 Dec)

1. Beats are assembled from the two master CSVs plus JSON and first-pass rows.
2. `beat_corrections_v1.csv` is applied next, row by row, in file order; for the same beat and field the later row wins. A field starting `v2.` is written into the nested `v2` object.
3. AHistory dates (`ahistory_dates_applied_v1.csv`) are applied after corrections and overwrite year, yearLabel, dateConfidence, dateStatus and dateSource for that beat; the previous year is kept in `v2.dateBeforeAHistory`. Consequence: a correction to the date of an AHistory-dated beat is silently overridden. The 59 present-day interpolation beats were not AHistory beats (checked: all 59 changed in the data).
4. Later passes (the monster and cast pass, splits, id maps) run after that.
5. `build_v2.py` has a hard row guard: `assert len(M) == len(S) == 7064`. Adding or removing master rows without changing that number stops the build. Adding Miracle Day (10 rows) is why it moved from 7054 to 7064.
6. The build is deterministic. Every script of mine that writes corrections is meant to be idempotent: re-running it gives a byte-identical file. Check this with `cmp`.

## 4. File format traps (checked 16 Dec)

* `master_story_list_v0.1.0.csv`, `master_beats_v0.1.0.csv` and `dropped_new_beats_v1.csv` have a UTF-8 BOM and CRLF line endings. Rows of the two master files are zipped by index, so inserting a row in one and not the other shifts everything after it. Beat ids are `V2-<GROUP>-<order_position:04d>`, so an insertion renumbers ids after it unless the position is chosen with care; Miracle Day went in after Torchwood #68 for that reason.
* `beat_corrections_v1.csv` and `ahistory_dates_applied_v1.csv` have no BOM. The corrections file mixes line endings. The loader reads with `utf-8-sig`, so either works, but rewriting the whole file with Python's `csv` writer changes the BOM and every line ending and produces a diff of about 1,500 lines. Append only (my `present_day_interp_v1.py` reads and writes bytes and drops only its own marked rows).
* Correction values are JSON in the column `new value (JSON)`: strings need their own quotes (`"""Earth, London"""` in the CSV). Numbers are bare.
* Gate for writing: `data/*.json` is read-only; corrections, `split_beats_v1.json`, `dropped_new_beats_v1.csv`, and new rows in the master CSVs (freeze override) are the only data-write routes.

## 5. Placement quirks

* The y axis is bands: Earth sub-bands (Greater London 1.44 as the series value, Cardiff 4.166, England 3.5, Coal Hill 1.05, Bannerman Road 1.339, United States 6.247, Vienna 5.43), human worlds 11, alien worlds 12 plus a hash fraction of the place name (`frac_hash`, 0.10 to 0.84, in `gazetteer.py`) so named planets spread but never move between runs, Gallifrey 13.15, Vortex and Remembered TARDIS −3.0 (the default Vortex point for "inferred typical placement" is −3.65).
* Gallifrey time follows the Doctor's age: year = 1563 + age (age 800 = 2363; Fourth Doctor 2263; the Time War is 3363 to 4063).
* The Children of Earth base data still says 3778; the corrected date is 2009.6. My spin-off script overrides it (`COE = coe`). Anything that reads Children of Earth from `origin/main` gets the wrong date.
* `year` has absurd values at the extremes (Terror Moon 33333333334441, Hell Bent 99999999999990). They are pointers for a theory timeline, not dates, and break any arithmetic over `year`. Always exclude values beyond a sane limit before computing gaps or means.
* Spin-off rule (The Dude): the bearing wins unless a specific date (wiki infobox, a single wiki year tag, AHistory, or an owner entry) is at least ten years outside the bearing's range. Weak dates never count as specific.
* The Memory Tardis rule ("10 years after the companion's last sourced single-point date") gives extreme far-future dates for companions who last appear in far-future stories (Tegan and Turlough 10,000,010; Martha 5,000,000,067). Literal reading, flagged in tech debt.

## 6. Matching traps

* Same title is not the same story. Title-only matching produced wrong beats: the two "The End of Time (scene in another story)" footnote rows matched a 3850 novel; I fixed them by hand (scenes 215b3 and 215b2). Statuses saying `matched: title` are unverified and some are probably wrong.
* Footnote rows ("scene in another story") must take their date from their own scene, not from the main story by title (AHistory ruling 4, 15 Dec).
* The wiki and AHistory carry adaptation and novelisation noise: a novelisation takes the date and place of its TV story (build guide, 14 Dec 12:15 ruling).
* "Early", "mid" and "late" in a source mean hold, not a date.
* Cast: the wiki often lists a character that is only mentioned. Tosh and Owen appear in infoboxes for only three Torchwood audios (Another Life, Slow Decay, Something in the Water), so the rule "Tosh or Owen in the cast means before Exit Wounds" wrongly moved Almost Perfect and Into the Silence (Chas, 16 Dec, still open).

## 7. Tooling quirks

* `GL_REPO=$PWD python3 -I exchanges/all_doctors_first_pass/eyespider/scripts/build_v2.py`, then `id_maps.py`, then `for t in tests/test_*.py; do python3 -I $t; done`. `node tests/test_zoom.js` fails on main too.
* `build_v2.py` prints "audit problems: N" near the end. N must be 0.
* The sandbox has no package installs and no general network. Blocked hosts (cdn.tailwindcss.com, fonts.googleapis.com) make the browser tests noisy but harmless. Playwright and Chromium work.
* A draft PR cannot be merged through the REST API. To merge one, with The Dude's explicit authorisation, close the draft, open a new non-draft PR from the same branch, wait about five seconds, then squash-merge.
* GraphQL is blocked; use `gh api` REST calls. Comments are posted with `-F body=@file`.
* The scripts that read `origin/main` (spin-off placement) use `GL_BASE`; Chas asked that it be pinned to SHA 92a39879ab5ec7de7b98dc3d1214170d0f67d7a4 (tech debt, open).
