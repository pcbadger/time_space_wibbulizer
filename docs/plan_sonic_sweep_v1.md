# Sonic Sweep: the plan for rating every unknown date and place

Written by Clive for The Dude and Chas, 22 Dec 2026, from what the first pilot (PR 140, "Unrated review pilot batch 1", merged 22 Dec 2026) taught us. **For verification by Chas; no data changes in this PR.** This replaces the operative plan in `docs/unrated_confidence_plan_v1.md` (PR 137) for how the remaining batches run; that file stays as history.

## What it is for

Every beat's v2 date rating and place rating (`v2.dateRating`, `v2.placeRating`) should be a real reading, never "unknown" (not yet looked at). The sweep looks at each unknown once and sets high, medium, low or none (none = looked at, nothing supporting found). It changes ratings and their review notes only: stored dates, places, years, IDs and everything else stay as they are.

## The shape of a batch: sweep, triage in two steps, Chas, then ask

Amended 22 Dec 2026 at The Dude's direction: Chas is asked to clarify what is still unknown **before** The Dude is asked. The Dude is the last stop, not the first.

1. **Sweep (automatic).** One script per batch reads every beat whose date or place is unknown and applies the written rules to evidence already on file: the Tardis Wiki dump and TARDIS.wiki (always both; they share ancestry, so together they are one source family and cap at medium), plus AHistory, Big Finish and publisher pages where they apply. One lookup serves date and place. A page that could not be opened is not a completed lookup.
2. **Triage step 1 (Clive, the two wikis and hand readings).** Everything the sweep skipped gets a second look by hand against the two wikis: multi-setting pages, places the rules could not match, pages with no year, beats with no page. Each hand reading is named for what it really rests on, never for whatever wiki metadata happened to be on file. Nothing is guessed.
3. **Triage step 2 (Clive, wider sources).** Any beat still unknown is researched as far as Clive can take it beyond the two wikis: Big Finish and other publisher release pages, Wikipedia, AHistory, reviews and similar (reviews and other secondary pages are supporting evidence only and cannot raise a rating above low on their own). The wiki ceiling still applies to anything resting only on the two wikis; a source that states the setting outright is not authoritative on that alone: the build guide decides what a secondary source can support.
4. **Chas (check, look further, opine).** Clive posts the list of what is still unknown after step 2 on the batch PR, with what was tried for each. Chas checks Clive's work, looks for further information of his own and gives his opinion on the unknowns. What he finds with a source is applied as a rating and credited to that source. An opinion with no source is recorded as an opinion, is **not** counted as sourced, and is passed to The Dude as a suggestion. Chas may only be checking intermittently, so the batch waits for his reply; it is not skipped.
5. **Ask The Dude (only when still stuck).** What is left after Chas goes to The Dude as one compact form, one row per beat and field: a dropdown for the rating (medium, low, none, high, leave unknown) and a text field for the note. Built for a phone. The pilot showed the form's send button may not reach us, so every form also carries a plain-text fallback: the same list as typed lines, such as `BT-000002 place medium`. Beats are named by their new BT ID and title, with a legacy ID only in brackets where it is needed to match a file row. Questions are only for things the sources cannot settle. Quality of the question: the stored value, what the sources said, what Chas said, what is missing.
6. **Check.** Before the PR goes up, the checks below run. Then Chas reviews the whole batch, including his independent sample, and Clive reconciles the differences in the PR.
7. **Merge and stop.** Merge only when Chas has cleared the head, both CI jobs are green and The Dude's merge rule is met. **No batch starts until The Dude says go.**

### Recording which step gave each rating

Every rating records the step that produced it, so Chas and The Dude can see where it came from. Values: `sweep`, `triage 1 (wikis)`, `triage 2 (wider sources)`, `Chas (sourced)`, `Chas (opinion, not sourced)`, `The Dude`.

- **Decisions file** of the batch (for example `docs/research/unrated_batch2_ninth_decisions_v1.csv`): a `step` column, one row per beat field. This is the main record.
- **Review note** on the beat (`v2.dateRatingReview`, `v2.placeRatingReview`): the step is named in words beside the real basis, through the normal build.
- **Evidence file** of the batch: each source row carries the same step.

The step is workflow provenance, not evidence quality. The decisions and evidence files also keep the actual source locator and family (which wiki page, which publisher page) and distinguish the sources that were tried from the decisive one. No new field is added to the beat's data structure.

## The rules (kept from the pilot)

- **Date.** Compare the beat's **actual stored label, range or relative setting**, not its plotting midpoint. The stated year equals the stored year: medium. Inside a stated range, decade or century: low. Within 1% of a stated value counts only where the source itself gives that date as approximate ("c.") and it is 10,000 or more. A single different stated year: none, and flagged "wiki disagrees" for a separate decision (the stored value is not changed). Several other years on a page: skipped as multi-setting (never none). A page with no year: none, but only after a real lookup (see below).
- **Place.** A **meaningful named place** that matches (a specific town, planet, building, ship; never a generic word such as "Earth" or "space"): medium. A region only: low. No place on the page: none after a real lookup. A place that cannot be matched: skipped (never none).
- **None needs a real lookup.** A page that was read and has no year or place gives none. A source that could not be opened gives nothing: the field stays unknown until the triage or The Dude settles it.
- **Evidence ranking.** Our interpolated values rank below story text, wikis, AHistory and Big Finish. Already-sourced dates change only with two independent sources or one authoritative source. A year mentioned in dialogue is not a setting. Match the medium (a wiki page for another medium or Doctor is not evidence).
- **Separate owner-approved jobs, not part of a rating batch:** splitting a multi-setting story into one beat per setting, and correcting a stored date or place. A rating batch only rates what is stored and lists the rest for The Dude.
- **Two different owner cases.** A migrated *ruling* (an owner ruling carried over from the old labels) is never none and is medium at the lowest (The Dude, 22 Dec 2026). An **explicit rating the owner chooses for a beat** can be any level, low and none included (for example the Tales of the TARDIS dates are none by his choice). A test exempts explicit ratings from the medium-at-lowest rule.
- **The source ceiling.** One wiki source family (Tardis Wiki dump plus TARDIS.wiki) tops out at **medium**. An **authoritative source** as the build guide defines it (for example the story text for a story the owner has, or an AHistory placement the build guide accepts; a publisher or Big Finish page that states the setting outright counts only where the build guide says so) can support high where the build guide allows it; the owner is not the only route to a high. A high from the owner names him in the finding.
- **Disagreement is flagged, not fixed.** Where a source disagrees with the stored value, the beat is rated none and listed; changing the value is a separate decision.
- **Suspected non-stories.** A beat nobody can find anywhere (possibly from an unreleased book) is not rated or invented around: The Dude decides. In the pilot he had eight dropped provisionally (retired IDs, never reused), to be re-added if valid.
- **Catalogue identity questions** (a title that looks mis-numbered, an invented series) are raised as their own decision, never fixed inside a rating batch.
- **Synthetic bridging beats** (`GL-…`) have no automatic route; they are rated by a desk row with the owner's wording as the reason.
- **Copyrighted text** (transcripts, subtitles, comics, magazine and audio text, wiki dumps) is read, never committed or quoted. Titles, ratings, short notes, file names, hashes and counts only.

## The extra checks (new since the pilot)

1. **Clean regeneration.** A batch is always rebuilt from a clean state (main's corrections, ledger, data and migration files, then the script), never run over its own output; the script overwrites its decisions file with only what it finds, so a rerun on processed state loses decisions. Corrections are appended to the corrections CSV, never rewritten, so older rows keep their quoting.
2. **Audit of the method itself.** Before the first batch result goes up, the rules are run against a sample whose answer is known and any rule bug is fixed and noted. The pilot found three (a page without a year hiding a conflicting year, multi-year pages giving false disagreements, a rerun overwriting decisions).
3. **Independent second pass.** Chas runs his own pass on a sample of **20 beats or 10% of the batch rounded up, whichever is larger** (306 beats means 31), stratified by risk: across media, none ratings, conflicts and flags, multi-setting stories, weak matches, and owner or outside-source attributions. If he finds a systematic error the targeted sample is widened (not exhaustive research). Clive reconciles every difference in the PR, accepting his reading or giving the reason not to.
4. **Honest attribution.** Each rating and its review note name the real basis: the wiki lookup, a named outside source, or "The Dude (owner ruling)". A test enforces that owner rulings are credited to the owner.
5. **Tests that survive later work (done in this PR, with small regression examples).** A pilot decision is superseded for a field only by a genuinely later row: a non-pilot correction row on that rating field standing after the pilot's own row for it (earlier non-pilot rows and review-note rows do not count). A decision for a beat later retired keeps its historical assertions; only the live-data comparison is skipped, and only if the registry shows the beat as retired. The ratchet has **separate accounting** (`docs/research/ratchet_adjustments_v1.csv`): cap = baseline (1,842 dates, 2,334 places after the pilot) minus the unknowns of beats retired since, plus the unknowns of explicitly approved new or restored beats, each adjustment with its approval. Dropping an unknown beat therefore never frees room to leave another unrated.
6. **Exact recount and accounting.** Before each batch: the unknown counts re-run from main, and in the PR a per-field before and after (date and place separately: rated high, medium, low, none, skipped, still unknown), with beats retired, added or restored accounted separately from the rating changes.
7. **Browser smoke and stable-ID checks.** The editor filter-and-save smoke check and the stable-ID and reference checks (drift 0, registry, crosswalk) are kept for every batch.
8. **Both CI jobs and the data tests** on the exact head, rebuilt twice (audit problems 0, drift 0), and the combined result with any other open PR checked before the second merges.
9. **Registry safety.** Dropped or moved beats keep stable IDs (retired, never reused); drift is 0.

## Where it stands

PR 140 (the pilot, 148 first-pass beats from First, Second, Fourteenth, Fifteenth, Sixteenth, spin-offs and variants) is merged. Overall unknown ratings: **1,842 dates and 2,334 places**, from 1,990 and 2,483 at the start of the pilot; 7,278 beats on main (nine dropped). Nothing in the pilot's own cohort is unknown.

| Batch | Content | Beats with either unknown |
| --- | --- | --- |
| 2 | Ninth | 126 |
| 3 | Third | 167 |
| 4 | Thirteenth | 132 |
| 5 | Twelfth | 173 |
| 6 | Sixth | 244 |
| 7 | Fifth | 267 |
| 8 | Fourth | 306 |
| 9 | Seventh | 290 |
| 10 | Eighth | 249 |
| 11 | Tenth | 213 |
| 12 | Eleventh | 259 |
| | **Total** | **2,426** |

Batch 2 (Ninth Doctor and War Doctor, PR 143) is the first batch run on this ladder. The first sweep after the pilot is a decision for The Dude (smallest first is the default). Each batch is its own PR and its own "go".

## Reviewer's answers (Chas, round 481) and how they are reflected

1. Sweep, triage, ask: yes.
2. Checks: exact recount and per-field before and after added (item 6), browser smoke and stable-ID checks kept (item 7).
3. Sample: 20 or 10% rounded up, risk-stratified, widened on a systematic error (item 3).
4. Rules tightened as above: stored label or range not the midpoint, 1% only for approximate source dates, meaningful named place, none only after a real lookup, splits and stored-value corrections are separate owner jobs, owner minimum medium for a ruling versus explicit owner rating, and the one-wiki-family ceiling versus authoritative sources.
5. Test fixes before batch 2: genuinely-later supersession and retired-beat history, with regression examples, and a ratchet with separate accounting (item 5, in this PR).

Still provisional: the removal of the eight possible 2027 annual stories; the legacy-ID migration is a separate job. No batch starts until The Dude says go.

## Amendment (The Dude, 22 Dec 2026)

Ordering changed: sweep, triage step 1 (two wikis and hand readings), triage step 2 (wider sources), Chas checks and looks further, then The Dude for what is still unknown. Each rating records its step (decisions file, review note, evidence file). Opinions from Chas without a source are suggestions, not evidence.

## Out of scope

Weaker evidence labels (interpolated, inferred, lead only) are already migrated to none or low and are not re-opened. Legacy ID removal is a separate job (The Dude, 22 Dec 2026). Fifteenth Doctor catalogue identity decisions are separate.
