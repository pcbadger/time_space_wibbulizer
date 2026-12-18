# Tech debt and deferred improvements

Items agreed as "later" so they are not lost. Add the date, who raised it and what would close it.

## Interface

* **JSON loader hardening** (Chas, PR 71 round 230; The Dude: log it, do not build now, 16 Dec 2026).
  * Check IDs before replacing the view: two differently named copies in one batch gave 10 rows with 5 unique IDs. Report conflicting files and keep the current view intact rather than silently picking a winner.
  * Count only files that contribute beats, and report empty, unsupported and unreadable inputs separately (five beats plus `{}` currently says "5 beats from 2 file(s)").
  * Clear the picker in `finally`, so an apply error also allows a retry.
  * `applyLoadedBeatArray` replaces beats but `mergeCompanionBranches` keeps earlier imports that the next file lacks. Test file A with a custom companion then file B without it, and restore the built-in baseline on replacement.
  * Keep Replace as the default; label the picker "Load JSON, replaces current view". Hold off on an Add mode until conflicts have an explicit policy.
* **Debug drawer hit targets**: test all three drawer buttons for real hit targets with the header wrapped at phone width; check grey-theme contrast of the emoji toggles (1963 and 1970 themes especially).
* **Full performance review** (The Dude, 15 Dec 2026): magnify and focus-slider drawing on low-spec machines; "draft mode" while moving is parked until this.

## Spin-off placement (PR 74, 16 Dec 2026; raised by Chas round 238 and Clive; The Dude: log it, merge as is)

The branch builds (7,618 beats, audit problems 0) and all Python tests pass. These points are open and not blocking:

* **Young Winston (row1721)**: the beat pairs date 1895.5 (wiki infobox, Cuba) with place London. The wiki categories also list London and 1899. Make date and place agree (Cuba 1895.5 from the infobox, or London 1899) and keep one beat per scene. Place it from existing data and The Dude's rules only (The Dude, 21:07: no Big Finish checks).
* **Weapon of Choice (V2-GALLIF-0002)**: keeps 3653 (Theory Timeline, first pass). The wiki has infobox 3553 (Sensorian Era in the plot text) and the category "Stories set in 3655". All are over ten years outside the Gallifrey bearing, so the exception applies, but which value is used is not settled.
* **Almost Perfect (V2-TORCHW-0048) and Into the Silence (V2-TORCHW-0050)**: moved into series 1 and 2 by the "stories with Tosh or Owen" rule, but their wiki character lists are Jack, Gwen and Ianto only; Tosh and Owen are mentioned, not present. They belong between Exit Wounds (2009.48) and Children of Earth (2009.6). Only Another Life, Slow Decay and Something in the Water have Tosh and Owen in the infobox cast.
* **Provenance of placed locations**: about 58 of the 63 locations set by the bearings still carry `v2.locationStatus` "inferred" (and Out of Time says "matched: title"). Set them to an owner-bearing status and keep the note that y is a series proxy.
* **Reproducibility**: `spinoff_placement_v1.py` reads beats from `origin/main` by default; pin `GL_BASE` to the base SHA (92a39879ab5ec7de7b98dc3d1214170d0f67d7a4).
* **Ten-year rule tests**: the exception is hand-coded per story. Add one function and tests exactly at, and one hundredth either side of, ten years outside each endpoint, checking date and place.
* **Audit wording**: `spinoff_placement_v1.csv` is one row per action (change or keep), not one per beat.
* **Memory Tardis dates**: "ten years after the companion's last currently known appearance" is applied literally, so some land very far out (Tegan 10,000,010, Jamie and Zoe 309,916, Martha 5,000,000,067). Decide whether to cap or use the last TV appearance. The two Destination: Daleks beats are set on Trion on the wiki and may not belong in the group.
* **Kate Stewart UNIT stories**: spread evenly in series order within the 2010s because of the wiki tag; the order inside the 2010s is not evidence. 32 other UNIT beats have a known class but no specific date or place.
* **Parked beats (49)**: `parked_spinoffs_v1.csv` and `v2.parked`. PR 72's broad-class scripts do not yet skip them, so its counts (683 resolved, 2,188 unknown) still include them. Make `broad_class_v1.py` and `story_class_v1.py` read the parked list once PR 74 is merged.
* **Miracle Day** is ten new beats in the master lists (USA, 2011.60 to 2011.77); `build_v2.py` row guard is now 7,064.
* **End of Time footnotes** (Torchwood and Sarah Jane) were matched to a 3850 novel; now matched to the TV scene beats, not verified.
* **Remaining unplaced spin-offs**: Companions' adventures 33, Sarah Jane Smith 18 (6 K-9 Annual, 3 Smith and Sullivan Reunited, 2 Decalog), Bernice 2. Class-known but weakly placed: UNIT 32, Torchwood 7.

## Present-day Earth interpolation (PR 74, The Dude, 16 Dec 2026 23:25; corrected 23:56)

56 beats were dated by linear interpolation between the sourced TV stories either side in the master order (rule and inputs: `present_day_interp_v1.py`, `present_day_interp_v1.csv`; reproduce the proposals with `analysis_order_vs_date_v1.py funnel`). The first version wrote 59 beats; it let weak, already-interpolated TV scene beats act as anchors (for example Planet of the Dead 213a), so dates chained off dates. It was corrected within the hour: anchors are now sourced TV dates only, which dropped 9 beats, added 6 and moved 11. Of 320 candidate beats: 112 got a proposal, 56 are safe (gap of 3 years or less between anchors, current date within 3 years of the bracket); the rest were dropped as cross-era misfires or anchors too far apart, or had no proposal (44 between anchors running backwards, 103 one-sided, 61 with no usable group or order). Some moves override an older guess: worth a look by Chas. Editor app outline: `docs/editor_app_outline_v1.md`. Analysis notes: `docs/analysis_notes_v1.md`.

## Editor app (PR 76, 17 Dec 2026)

* **Windows launcher runtime validation** (raised during PR 76 validation; The Dude: log as tech debt, Windows is not a priority).
  * Editor round-trip passed with zero unintended file changes. `editor/Start.cmd` was inspected but not executed on Windows; no Windows runtime was available.
  * Low priority, deferred and non-blocking for PR 76. Revisit when Windows support becomes a priority.
  * Close by smoke-testing `editor/Start.cmd` on Windows with Python 3 installed, confirming the editor starts and opens successfully, and recording the result.

- Divergent-adaptation checks: `docs/migration/divergent_adaptation_checks_v1.csv` (34 rows checking the divergent-version cases, from the PR 80 review) is kept for reference. Not acted on yet (The Dude, 19 Dec 2026). Revisit with the variant Doctors work.
- Historical rulings: `docs/migration/historical_rulings_v1.csv` keeps The Dude's rulings from the PR 80 review lists (18 Dec 2026) and the Daleks list (19 Dec 2026) for reference. He may not keep it long term.
- Shada: the Curator reading of Tom Baker's VHS narration is a fan theory, left out of the data and the migration (The Dude, 18 Dec 2026). May return with the variant Doctors work.
