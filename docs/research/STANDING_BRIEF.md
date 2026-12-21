# Graph Lord research: standing brief (v2, 21 Dec 2026)

Read this and `story_evidence_ledger_v1.csv` before starting any research batch. It is the memory that survives a lost context.

## Goal
Raise confidence in dates, places and cast at story level, for every Doctor in turn, mostly unattended, with Chas reviewing each batch.

## Decision rules (The Dude)
1. Our date is interpolated, placeholder or an unchecked estimate: one good source overrides it. Our interpolated values are lower credibility than the story text, the wikis, AHistory or Big Finish pages (The Dude, 21 Dec 2026 07:55), including values set by his 16 Dec present-day and spin-off bearing interpolation rulings.
2. Our date is already sourced: change it only when two independent sources agree, or one authoritative source states the setting outright. Otherwise hold it.
3. A year merely mentioned in dialogue or text is not a setting. Quotations, jokes, quiz answers, birth years and plans are not settings.
4. Two sites copying one origin are one source.
5. A story with several settings is split into one beat per setting (all titled the story's plain title: brackets are not part of a title), when each setting has real scenes with the Doctor present and a source dates it. Settings with no date are left out and noted.
6. A range from a valid source (a decade or span the source states) raises confidence and is entered as two dates (v2.yearFrom, v2.yearTo; the app plots the midpoint and shows the span). A precise date is preferred: when both exist, the precise date wins (The Dude, 21 Dec 2026 09:30).
7. Held, not guessed: anything outside these rules goes to the ledger as "held" with the reason.

## Sources
**Two wikis: Tardis Wiki (tardis.fandom.com) and TARDIS.wiki (tardis.wiki). Check both every time. Full list and weights in `docs/research/SOURCES.md`.** The Dude has had to tell me twice; do not forget again.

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

## Evidence and confidence standard

Apply this to every field, including old records and previous clean-ups. First establish which work and scene the claim describes. Check title variants, creator, release, medium, Doctor, original credits, stable IDs, other Doctors, adaptations and duplicate story families. Trace inherited values back to their origin. Search for contrary evidence and read independent sources. Record access limits and hold unresolved contradictions. A repository field proves what was stored, not what happened.

Separate scene order from personal order. Distinguish a visit from a cutaway or intended destination. Separate presence, role and allegiance for each character or species. Frequency, era fit and references alone cannot establish any of these. Audit the final built fields against inputs by ID, including skipped rows and unintended additions. Check every split and identity collision. Never sample the sealed evaluation or use private text in reports. Preserve original values, stable IDs and owner rulings.

### Rating every beat

Run `python docs/research/confidence.py > confidence.csv` from the repo root, then `python docs/research/test_confidence.py`. The dated CSV here is a historical baseline from a557c62, not a live replacement for the catalogue. Regenerate a working copy for each new head. The report is separate from production. Each row covers identity, date, location, personal order and four cast fields. Never average these into one score. A disputed identity blocks reliance on downstream claims until resolved.

- **high** — direct, unambiguous evidence for this precise claim.
- **medium** — convergent indirect evidence with a remaining limitation.
- **low** — interpolation, placeholder, estimate, inherited proxy or weak match.
- **unknown** — missing or unassessed evidence. This includes an empty cast field, which does not establish absence.
- **disputed** — unresolved conflicting evidence. Preserve alternatives.

The initial pass carries explicit legacy ratings forward provisionally. Weak source or flag markers cap legacy confidence at low. Unmapped labels including source names and rulings remain unknown unless reviewed. Owner decisions control placement independently of evidence quality. Only rows in `confidence_reviews_v1.csv` are manual assessments. Reference its basis and source alongside the generated report. It supplements the existing story ledger.

For every new claim record beat ID, story ID, field, original and proposed values, rating, evidence locator, source family, contrary evidence, uncertainty, disposition and what would change it. Use separate story ledger rows for individual names and roles. In the review CSV keep one current assessment per beat and field, with the weakest supported rating for a mixed field and disputed for unresolved contradictions. Keep the history in Git. Recheck assessments whenever underlying claims change. Update the corresponding regression fixture when resolving a dispute with evidence. Distinguish proposed, built, verified and merged. Add a failing regression case for each confirmed error before correction. Keep all work on authorised research branches and never change main, transit, master catalogues or production JSON as part of this audit.
