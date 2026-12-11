# First Doctor reconciled candidate - derived from the unchanged Ex29 archive (research branch, no merge)

Archive untouched: `ex29_archive/` verified with SHA256SUMS.txt at branch creation (all files OK). integration_metrics_exchange29.csv is MISSING from the archive (never received by Clive; not reconstructed).

## Plot rows
Archive plotted rows 377 = 367 ordinary main + 1 visited divergent world (PDA-73a) + 8 variants + 1 nonphysical.
Candidate plotted rows = 377 - 1 (AUD-1-007 to non-plot) - 1 (AUD-1-101 parent to non-plot) + 6 (AUD-1-101a-f) = **381**
= 371 ordinary main + 1 divergent + 8 variants + 1 nonphysical.
Mainline order = 371 + 1 = **372** (archive 368 - 2 + 6). Parent and children are not counted twice: the parent is non-plot.

## Source dispositions (403 archive IDs)
Archive: 377 retained + 20 superseded + 5 previously excluded + 1 auxiliary = 403.
Candidate: 375 retained plot + 1 retained non-plot source (AUD-1-007) + 1 retained story parent non-plot (AUD-1-101) + 20 superseded + 5 previously excluded + 1 auxiliary = **403**; plus 6 derived provisional child rows (not source IDs) = 409 ledger lines.

## Changes (see reconciliation_ledger.csv, 99 lines)
- Content fields taken from the live beat tables (PR #1 head d9836a5): companions blank for NEW-1-085/-153/-155/-008; NEW-1-032 year 1996 (year-placeholder, 16a4 provenance kept); NEW-1-060 live location wording; newer notes, flags, yearLabels and sourceNotes. NEW-1-097 and NEW-1-157 keep archive location wording (Chas r8).
- Revised placement (source_afterTV unchanged): AUD-1-009a/b, AUD-1-006, NEW-1-006, AUD-1-113 (provisional; presence confirmed, slot not). Deathworld and Kraken now adjacent; order renumbered 1..381.
- AUD-1-101 children: transit left BLANK, flagged `transit-ruling-needed`. Excluded part-4 London/Vitros are evidence records, not IDs.
- Baseline comparison: all 92 baseline rows match the live baseline table on every content field.
- NOT applied (still proposals): Collision Course own-TARDIS location/y -2.11.

## Checks run
383 unique IDs; every archive ID present; personal order 1..381 and mainline 1..372 contiguous; 55 TV anchor rows in correct relative order; categories valid; y within -3..13.99; no transit edits to existing rows.

## Round 10 refinements (Chas)
- AUD-1-113 Kraken: travelling companions blank; Brigadier/Master kept in the event as encounter cast. Slot still provisional.
- AUD-1-102: older Dodo, Polly out of order, 2030 proxy and source recorded; year-placeholder added; no date invented.
- Flags: archived uncertainty flags restored conservatively; dropped only (a) cast-estimate where cast is now blank (008, 153, 155), (b) year-interpolated on NEW-1-032 (replaced by the 1996 proxy flag), (c) placeholder on NEW-1-014 (explicit 1994 date). Every decision is in reconciliation_ledger.csv.
- order_mapping.csv gives archive and candidate personal/mainline order for all 383 rows.
- baseline_readback.csv covers all 111 baseline source IDs (92 plotted, 18 superseded, 1 previously excluded). Live baseline: `exchanges/first_doctor/baseline_working_beats.csv` on branch first-doctor-exchange-30, commit f3192db, sha256 7f120fd8e0e8c8071fdf481d082c303d825124d8b4659c9eb709b32a31c304ab; evidence per ID is that table row plus the Ex29 dedup register for the superseded ones.
