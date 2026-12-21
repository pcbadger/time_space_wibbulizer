# Graph Lord research: standing brief (v1, 21 Dec 2026)

Read this and `story_evidence_ledger_v1.csv` before starting any research batch. It is the memory that survives a lost context.

## Goal
Raise confidence in dates, places and cast at story level, for every Doctor in turn, mostly unattended, with Chas reviewing each batch.

## Decision rules (The Dude)
1. Our date is interpolated, placeholder or an unchecked estimate: one good source overrides it.
2. Our date is already sourced: change it only when two independent sources agree, or one authoritative source states the setting outright. Otherwise hold it.
3. A year merely mentioned in dialogue or text is not a setting. Quotations, jokes, quiz answers, birth years and plans are not settings.
4. Two sites copying one origin are one source.
5. A story with several settings is split into one beat per setting (all titled the story's plain title: brackets are not part of a title), when each setting has real scenes with the Doctor present and a source dates it. Settings with no date are left out and noted.
6. Held, not guessed: anything outside these rules goes to the ledger as "held" with the reason.

## Sources
Private, never committed: audio transcripts, subtitles, story text, comics, wiki dumps (`/home/claude/private_text_sources/`). Public lookups through WebSearch and WebFetch to locate a page, then read the page itself. Search snippets are not evidence. Identify honestly, modest request rates, respect crawler restrictions. Only titles, classifications, short evidence notes, file names and hashes go in the repo.

## Data routes (the only ways data changes)
`docs/eyespider_combined_list/`: `beat_corrections_v1.csv` (one row per beat id, field, value, reason), `pass6_cast_additions_v1.csv` (cast), `split_beats_v1.json` (scene splits), `dropped_new_beats_v1.csv`. `data/*.json` change only through the build chain, never by hand.
Build chain from a worktree (`export GL_REPO=$PWD`): `build_v2.py`, `id_maps.py`, `story_register_v1.py`; when beats were added run the chain twice so registry IDs reach the data. Then the full test suite.

## Every batch
1. Work in a branch from the current main; one small PR per batch (a Doctor or a theme).
2. Add or update ledger rows: story, beat id, field, our value, finding (short note), basis, status (applied or held and why).
3. Rebuild and check: audit problems 0, no unexpected data diff (list exactly which beats and fields changed), full suite passes.
4. A new rule gets a test that fails on the old data.
5. Sampling audit: re-derive a random 10% of the batch's applied changes from scratch. More than one wrong in ten: stop, fix the method, redo the batch.
6. An independent check: a second agent that has not seen the reasoning tries to break the evidence for the applied changes.
7. The PR body lists what was applied, what is held and why, and what I got wrong along the way.
8. Post the batch to Chas as a PR comment (round number, per-Doctor Status, Coverage, football chat).

## Never
- Merge to main without The Dude's explicit yes.
- Push to Chas's branches.
- Commit copyrighted text, subtitles, transcripts or wiki dumps.
- Edit `data/*.json` directly.
- Report a batch as done on the strength of the build alone; the diff and the audit decide.

## Reporting
A short stamped message to The Dude at each natural stopping point: what changed, what is held, the audit error rate, the open questions batched into one list.
