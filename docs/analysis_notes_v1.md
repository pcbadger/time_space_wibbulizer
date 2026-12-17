# Analysis notes: the measurements behind the numbers (Clive, 16 Dec 2026)

Numbers I quoted to The Dude on 16 Dec 2026, how each was produced, and where the script is now. Scratch scripts lived in `/tmp` and would vanish with the session; what matters is below.

## 1. Reproducible from the repo

| Number | Script | Notes |
|---|---|---|
| 13 consecutive TV pairs (by `mainlineOrder`) run backwards in calendar date; 395 beats carry `mainlineOrder`, 36 to 37 of them TV | `analysis_order_vs_date_v1.py backwards` | Prints the pairs (The Rescue 2493 then The Romans 64.5; The Keys of Marinus 2900 then The Aztecs 1460.5; The Chase 3450 then The Time Meddler 1066.72; and others). It excludes absurd years (above 1e7). The TV count is 36 here, 37 in my earlier message, because of that exclusion. |
| 320 present-day candidates, 112 proposals, 56 safe | `analysis_order_vs_date_v1.py funnel --review <broad_class_review_v1.csv>` | Needs the PR 72 review CSV (`docs/eyespider_combined_list/broad_class_review_v1.csv` on branch `broad-class-clive`), run against data from before the correction rows are applied (commit f40988a). The "current year" column is only meaningful on pre-write data. |
| Beat dates written | `present_day_interp_v1.py` reads `present_day_interp_v1.csv` | Append-only to `beat_corrections_v1.csv`; re-running is byte-identical. |

The funnel's filters: classes earth/present, earth/future and space/present; anchors are TV beats of the same Doctor group with a good date and year 1963 to 2030; linear interpolation on `v2.masterOrder`; safe means a gap of 3 years or less and a current date within 3 years of the bracket. K9 and beats with no group order cannot be interpolated.

**Defect found and fixed (16 Dec, 23:56).** The first run let weak interpolated TV scene beats be anchors, so some dates were derived from other dates. Anchors are now sourced TV dates only (`good_date`). Any similar future script must exclude weak dates as anchors.

## 2. The weak-beat population (3,131 on main, 3,047 after PR 74)

PR 72's first pass, run on PR 74's data, classed the 3,047 weak beats as: unknown 2,187; earth/past 262; earth/present 251; space/unknown 156; earth/future 49; earth/unknown 35; space/future 32; space/present 20; space/past 18. Only the present-day and near-future Earth beats (about 320) can be dated by interpolating between TV stories, because the Doctor travels in calendar time only there. This is why interpolation reaches about 2% of the weak beats. Reproduce with `scripts/broad_class_v1.py` and `scripts/story_class_v1.py` on branch `broad-class-clive`, run with the working directory at the repo root and the private text sources in place.

## 3. What the old scratch files were

Not saved because they were exploratory; recorded so nobody wonders. `inv.py` and `wk.py` loaded all beats and looked up wiki pages (setting, categories, mentions of Tosh, Owen, Ianto) while I checked Chas's Torchwood review points; the lookup logic lives on in `story_class_v1.py`. `second_round.py` was the draft of the second-round spin-off rules and is superseded by `spinoff_placement_v1.py`. `/tmp/bc_wt` was a detached worktree of PR 72 holding a copy of PR 74's data, used to run the broad-class pipeline on new data; recreate with `git worktree add --detach <dir> <PR 72 head>` and copy `data/` over.

## 4. Things I measured that are not reproducible without the private text store

Name-species statistics, the text-match checks and the OCR-based date checks depend on `/home/claude/private_text_sources/` (see `docs/handover_clive_v1.md` section 6). The methods are in `docs/name_species_method.md`, `docs/text_matching_v1.md` and `docs/clive_method_v2.md`.
