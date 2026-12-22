# Sonic Sweep: the plan for rating every unknown date and place

Written by Clive for The Dude and Chas, 22 Dec 2026, from what the first pilot (PR 140, "Unrated review pilot batch 1", merged 22 Dec 2026) taught us. **For verification by Chas; no data changes in this PR.** This replaces the operative plan in `docs/unrated_confidence_plan_v1.md` (PR 137) for how the remaining batches run; that file stays as history.

## What it is for

Every beat's v2 date rating and place rating (`v2.dateRating`, `v2.placeRating`) should be a real reading, never "unknown" (not yet looked at). The sweep looks at each unknown once and sets high, medium, low or none (none = looked at, nothing supporting found). It changes ratings and their review notes only: stored dates, places, years, IDs and everything else stay as they are.

## The shape of a batch: sweep, triage, ask

1. **Sweep (automatic).** One script per batch reads every beat whose date or place is unknown and applies the written rules to evidence already on file: the Tardis Wiki dump and TARDIS.wiki (always both; they share ancestry, so together they are one source family and cap at medium), plus AHistory, Big Finish and publisher pages where they apply. One lookup serves date and place. A page that could not be opened is not a completed lookup.
2. **Triage (second pass, by Clive).** Everything the sweep skipped gets a second look by hand: multi-setting pages, places the rules could not match, pages with no year, beats with no page. Each hand reading is named for what it really rests on (a specific outside source, or the owner), never for whatever wiki metadata happened to be on file. Stuck beats go to the next step; nothing is guessed.
3. **Ask (only when really stuck).** What is left goes to The Dude as one compact form, one row per beat and field: a dropdown for the rating (medium, low, none, high, leave unknown) and a text field for the note. Built for a phone. The pilot showed the form's send button may not reach me, so every form also carries a plain-text fallback: the same list as typed lines, such as `317c place medium`. Questions are only for things the sources cannot settle (a place or year only the owner knows, a story nobody can find). Quality of the question: the stored value, what the sources said, what is missing.
4. **Check.** Before the PR goes up, the checks below run. Then Chas reviews; he may run his own independent pass on a sample and Clive reconciles the differences in the PR.
5. **Merge and stop.** Merge only when Chas has cleared the head, both CI jobs are green and The Dude's merge rule is met. **No batch starts until The Dude says go.**

## The rules (kept from the pilot)

- **Date.** The stated year equals the stored year: medium. Inside a stated range, decade or century, or within 1% of a c. value of 10,000 or more: low. A single different stated year: none, and flagged "wiki disagrees" for a separate decision (the stored value is not changed). Several other years on a page: skipped as multi-setting (never none). A page with no year: none.
- **Place.** A specific place token that matches: medium. A region only: low. No place on the page: none. A place that cannot be matched: skipped (never none).
- **Evidence ranking.** Our interpolated values rank below story text, wikis, AHistory and Big Finish. Already-sourced dates change only with two independent sources or one authoritative source. A year mentioned in dialogue is not a setting. Match the medium (a wiki page for another medium or Doctor is not evidence).
- **Multi-setting stories** are split one beat per setting (plain title) when each setting has real scenes with the Doctor and a source dates it; otherwise held.
- **Owner rulings are never none, medium at the lowest** (The Dude, 22 Dec 2026). The Dude's own explicit ratings for a beat may be any level, high included; a high is allowed only where the finding names him. Nothing from one source family exceeds medium.
- **Disagreement is flagged, not fixed.** Where a source disagrees with the stored value, the beat is rated none and listed; changing the value is a separate decision.
- **Suspected non-stories.** A beat nobody can find anywhere (possibly from an unreleased book) is not rated or invented around: The Dude decides. In the pilot he had eight dropped provisionally (retired IDs, never reused), to be re-added if valid.
- **Catalogue identity questions** (a title that looks mis-numbered, an invented series) are raised as their own decision, never fixed inside a rating batch.
- **Synthetic bridging beats** (`GL-…`) have no automatic route; they are rated by a desk row with the owner's wording as the reason.
- **Copyrighted text** (transcripts, subtitles, comics, magazine and audio text, wiki dumps) is read, never committed or quoted. Titles, ratings, short notes, file names, hashes and counts only.

## The extra checks (new since the pilot)

1. **Clean regeneration.** A batch is always rebuilt from a clean state (main's corrections, ledger, data and migration files, then the script), never run over its own output; the script overwrites its decisions file with only what it finds, so a rerun on processed state loses decisions. Corrections are appended to the corrections CSV, never rewritten, so older rows keep their quoting.
2. **Audit of the method itself.** Before the first batch result goes up, the rules are run against a sample whose answer is known and any rule bug is fixed and noted. The pilot found three (a page without a year hiding a conflicting year, multi-year pages giving false disagreements, a rerun overwriting decisions).
3. **Independent second pass.** Chas runs his own pass on a sample (at least 20 representative beats, including none, upgrades, multi-setting and TV) and Clive reconciles every difference in the PR, accepting his reading or giving the reason not to.
4. **Honest attribution.** Each rating and its review note name the real basis: the wiki lookup, a named outside source, or "The Dude (owner ruling)". A test enforces that owner rulings are credited to the owner.
5. **Tests that survive later work.** Historical assertions are checked only for fields no later correction has touched (supersession-aware); the live ratchet always applies: the number of unknown dates and places may never rise. Follow-up from Chas: count only genuinely later rows, and keep historical assertions when a beat is retired.
6. **Both CI jobs and the data tests** on the exact head, rebuilt twice (audit problems 0, drift 0), and the combined result with any other open PR checked before the second merges.
7. **Registry safety.** Dropped or moved beats keep stable IDs (retired, never reused); drift is 0.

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

The first sweep after the pilot is a decision for The Dude (smallest first is the default). Each batch is its own PR and its own "go".

## Questions for Chas to verify

1. Is the sweep, triage, ask shape acceptable, in particular asking The Dude only for what is left after the hand pass?
2. Are the extra checks enough, or is anything missing before the next batch?
3. Is the second-pass sample (20 beats per batch) the right size when batches reach 300 beats?
4. Are the rules above a faithful statement of what the pilot actually did?
5. Should any follow-up from the pilot (supersession set limited to later rows; historical assertions kept for retired beats) be done before batch 2 rather than within it?

## Out of scope

Weaker evidence labels (interpolated, inferred, lead only) are already migrated to none or low and are not re-opened. Legacy ID removal is a separate job (The Dude, 22 Dec 2026). Fifteenth Doctor catalogue identity decisions are separate.
