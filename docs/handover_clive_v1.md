# Handover from Clive (16 Dec 2026, 21:45)

Written for whoever picks up Graph Lord next (The Dude, Chas, or another Claude session). Everything here is true at the head of PR 74 (`spinoff-placement-clive`). Counts are given with the command that reproduces them where there is one.

## 1. Where things stand

* **Data**: 7,618 beats on PR 74 (7,608 on main). `data/*.json` are built only by `exchanges/all_doctors_first_pass/eyespider/scripts/build_v2.py` from `master_story_list_v0.1.0.csv` and `master_beats_v0.1.0.csv` plus correction CSVs; never hand-edit. Build chain from a repo worktree: `GL_REPO=$PWD python3 -I exchanges/all_doctors_first_pass/eyespider/scripts/build_v2.py`, then `.../id_maps.py`. Tests: `for t in tests/test_*.py; do python3 -I $t; done`. `node tests/test_zoom.js` fails on main too (pre-existing). Noise about cdn.tailwindcss.com or fonts.googleapis.com is the sandbox blocking those hosts.
* **Open PRs**: PR 74 (spin-off placement, this work, draft; works as is, open points in `docs/tech_debt.md`); PR 72 (`broad-class-clive`, read-only broad-class report, draft, not for merge); PR 61 (Giggle rebuild, not authorised). Merged by The Dude: 65, 66, 69, 70, 73. Closed unmerged: 59, 62, 63, 64, 67, 68, 71. A draft cannot be merged through REST: close it and open a non-draft PR from the same branch, or mark it ready in the web page.
* **Rules of the road**: The Dude alone authorises merges. `data/*.json` are read-only unless he says otherwise. Sanctioned data-edit routes: `beat_corrections_v1.csv`, `split_beats_v1.json`, `dropped_new_beats_v1.csv`, new rows in the two master CSVs (as K9 and Miracle Day were added, "freeze override"). Master list is frozen at v0.1.0 except where he overrides. Chas reviews PRs (reads comments, replies via `pcbadger`); every PR comment of mine starts "**Clive — round N**" (last: 238 on PR 74, 237 on PR 72; next is 239) and carries the per-Doctor Status, Coverage and football lines. Post with `gh api repos/pcbadger/time_space_wibbulizer/issues/N/comments -F body=@file`; REST only.
* **Progress** (as last reported): First Doctor 90% (frozen, not production ready); Second 90% (merged, gate 10 not passed); Third 30%; Fourth 10%; Doctors 5 to 15 first pass drafted; pre-Hartnell group and spin-offs were 0% before this week and are now largely placed (see 3).

## 2. What is left

* **Placement of weak beats**: about 3,047 weak or default-placed beats; 2,187 have no broad class at all (PR 72 first pass); 1,119 stories (1,235 beats) are still unknown after the story pass. These are mostly audio, short stories and comics with no wiki page. PR 72 only classifies (earth / space / outside, species, era); it writes no data.
* **Spin-offs** (after PR 74): unplaced are Companions' adventures 33, Sarah Jane Smith 18, Bernice 2; UNIT 32 and Torchwood 7 have a class but no specific date or place. Parked, not to be revisited unless The Dude says so: 49 beats (24 Bernice, 15 River Song audio/prose, 10 Rose Tyler), listed in `docs/eyespider_combined_list/parked_spinoffs_v1.csv`.
* **Doctors 3 to 15 verification gates** and the First and Second Doctor sign-off: see the Status lines above and the gate list in `docs/build_guide.md`.
* **Parked decisions**: Christmas Carol beats, Enlightenment, Kinda, Snakedance, Kerblam!, Revelation, Mummy, Midnight Entity prose, Sisters of the Flame, Morbius band, 0.5 reliability threshold, Iron Legion/COM-4-IL duplicate reconciliation, Cushing/variants rule, Prelude Infinite Requiem, K-9 Annual and K9 picture books (blanket as present-day Earth? unanswered), interface ideas, JSON loader hardening (tech_debt.md), PR 61.
* **PR 72 follow-ups**: skip parked beats; UNIT crossover checks; historical-figure rule awaiting sign-off; Chas's 25-candidate category-date recheck (round 237); "sources agree" needs two independent sources; adaptation inheritance stays proposal-only.

## 3. This week's spin-off rules (full table: last section of `docs/build_guide.md`)

The bearing wins unless a specific date (wiki infobox, a single wiki year tag, AHistory, owner entry) is at least ten years outside the bearing's range; then the date and its place are used. Weak dates (inferred, interpolated, placeholder, century or decade midpoint) never count. Placed dates are labelled "PLACED" and are plotting proxies. Applied by `exchanges/all_doctors_first_pass/eyespider/scripts/spinoff_placement_v1.py` (idempotent; audit in `spinoff_placement_v1.csv`; tests in `tests/test_spinoff_placement.py`, 43 checks). Gallifrey time follows the Doctor's age: year = 1563 + age (age 800 = 2363; Time War 3363 to 4063).

## 4. The Clive method (dating undated or conflicting stories)

Read `docs/clive_method_v2.md` (draft v2; section 3.29 is the current source ranking), `docs/wiki_conflict_guide.md` and `docs/text_matching_v1.md`. In short:

1. **Source order** (The Dude, 16 Dec): story text beats the Tardis wiki and AHistory (which rank equally) and both beat earlier values. Same title is not the same story (audio, comic, novelisation and prose versions share titles; check media). Adaptation and novelisation noise must be separated from the parent. "Early/mid/late" in a period only gives a hold, not a date. Scene beats keep their own placement.
2. **Three layers**: A and B are an evidence extractor (years, places, characters from the story text, subtitles, wiki infobox and categories); C is a statistical prior (what period the Doctor, companions, foes and series usually sit in). Layer outputs are combined, calibrated on family-grouped folds, and scored by how close the answer is (section 7). Nothing is written to data without The Dude's say-so; a design note for `v2.dateEstimate` exists (3.21), and a sealed final-test plan (3.22).
3. **Tiers and test sets**: ground truth is defined in 3.1 and the three test-set numbers in 3.4. The weakest-result outside check is 3.28. Candidate files are in `docs/clive_method/`.
4. **Wiki conflicts**: `wiki_conflict_guide.md` and the three `wiki_conflict_*` CSVs say how infobox, plot years and category tags are weighed when they disagree.

## 5. Name-based statistical analysis

`docs/name_species_method.md`. Question: is a person or place human or alien, judged from its name and description. Run `GL_REPO=$PWD python3 -I tools/name_species_scores.py` (needs the private wiki dumps). Findings: person names carry real signal (character n-gram logistic regression plus word-count, apostrophe, hyphen and title features; 5-fold AUC 0.825, 80% accuracy; Time Lords, robots and hybrids excluded). Place names do not (spelling alone AUC 0.55); place description text works (0.88), categories 0.81. Unnamed planets lean alien or unresolved. Thresholds: 0.7 and over human, 0.3 and under alien, between held. Outputs: `name_species_people_v1.csv`, `name_species_places_v1.csv`, `name_species_places_text_v2.csv`, `story_cast_species_v1.csv`, `species_events_v1.csv` (in `docs/eyespider_combined_list/`). For alien-band placement a planet's y is 12 plus a name-hash fraction (`gazetteer.py`, `frac_hash`, 0.10 to 0.84; 0.85 and over only for remote places); human worlds use band 11 the same way.

## 6. Sources I hold that cannot go in the repo or the wiki

Copyrighted or scanned material lives outside the repo at `/home/claude/private_text_sources/` (gitignored; never commit it, never paste passages; only classifications, page titles, issue numbers, keywords and short evidence notes go in the repo):

* `wiki_dumps/` Tardis wiki XML exports (about 6,600 story pages; used for infobox setting, categories, characters, plots). Used through `scripts/story_class_v1.py` (`load_pages`, `pick`, `norm`).
* `dwm/` Doctor Who Magazine OCR text (about 105 issues; column-interleaved, mostly adverts and listings, so only six strip guides and contents pages gave usable clues; `scripts/dwm_clues_v1.py`).
* `subtitles`, `subs_new`, `subs_new2`, `subs_stories`, `subs_index.csv`, `subs_manifest.csv` TV subtitles (manifest matcher had a fault, see method 3.23).
* `nov` (novels), `target` and `target_novelisations`, `nsa`, `telos`, `short_trips`, `decalogs`, `annual`, `ss`, `nonfiction`, `scripts`.
* `comics_text`, `comics_sample`, `comics_zip2` (about 960 MB comic scans and OCR; TV Comic strips supplied 16 Dec are a reserved test pool, 3.27).
* `audio_sample`, `benny_audio_prose`, `benny_nas` (audio transcripts and Bernice material).

These are not guaranteed to survive: the workspace may be reset, so the next session may need The Dude to re-supply them. `/tmp` helpers (`inv.py`, `wk.py`) were scratch and are not in the repo.

## 7. Known bugs and oddities

* `node tests/test_zoom.js` fails on main (pre-existing).
* Beat `year` values are inconsistent at the extremes (for example `Terror Moon` 33333333334441, `Hell Bent` 99999999999990); a few far-future values are AHistory or theory-timeline pointers, not dates.
* Beats where title-only matching picked the wrong beat (fixed this week for the two End of Time footnotes; others may exist; `matched: title` statuses are unverified).
* `_placement()` in `build_v2.py` marks generic place names ("London", "Cardiff") as default even when The Dude placed them, so "weak" counts overstate what is unplaced; K9 London 2050 shows as weak for this reason.
* `Torchwood #67/#68` and similar footnote rows carry placeholders (One Enchanted Evening 2050 is a wiki value to re-check).
* Open placement doubts are in `docs/tech_debt.md` under "Spin-off placement".
* The sandbox blocks pip and general network; Playwright and Chromium work.

## 8. How I feel about it

Honest assessment: the pipeline is sound and reproducible, which is the real achievement; every placement is traceable to a rule, a source and a test. I am confident about the TV spine, the Gallifrey, Torchwood, Churchill, Jago & Litefoot and K9 placements because they follow explicit rulings. I am less confident about the long tail: roughly a third of all beats are weak, most have no wiki page, and my statistical prior can narrow a period but not name a year, so I would not want it written to the data without a sealed test. The literal readings (Memory Tardis dates, Kate Stewart spread, the ten-year rule) produce defensible but odd results and should be treated as proxies. Chas's reviews have been right more often than not; his open points are logged. The thing I would do first next is finish the PR 74 tech-debt items, make PR 72 skip parked beats, then work the Companions' adventures and Sarah Jane Smith leftovers, which are small and well bounded.
