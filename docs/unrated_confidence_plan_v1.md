# Plan: clear every unrated date and location confidence

Written by Clive for The Dude, 22 Dec 2026. A plan for review; no data changes in this PR.

## Goal

No beat should be left “unrated” for date or location confidence. Every one gets looked at once: if quick evidence turns up, the confidence reading is raised to match it; if none does, the reading is set to “none”, so “none” means “looked at, nothing found” and no beat is left unlooked-at.

The rule comes from The Dude (22 Dec 2026, 09:57): “we really should not be having anything that is unrated at this stage in the project”. The stored dates and places do not change in this pass; only the confidence reading, its status and its source note do.

## Scope

2,554 of the 7,287 beats on main (35%), in 2,034 stories, are unrated for date, location or both: 1,967 for date and 2,476 for location. Counts are from `data/*.json` after PR 136 merged (22 Dec 2026, 09:39).

| Doctor or group | Beats | Date unrated | Location unrated | Either |
| --- | --- | --- | --- | --- |
| First | 497 | 7 | 7 | 7 |
| Second | 411 | 3 | 3 | 3 |
| Third | 456 | 163 | 167 | 167 |
| Fourth | 725 | 222 | 296 | 302 |
| Fifth | 476 | 175 | 260 | 265 |
| Sixth | 535 | 171 | 228 | 243 |
| Seventh | 595 | 205 | 281 | 289 |
| Eighth | 600 | 169 | 244 | 249 |
| Ninth | 318 | 69 | 115 | 123 |
| Tenth | 673 | 192 | 198 | 212 |
| Eleventh | 705 | 196 | 247 | 256 |
| Twelfth | 362 | 139 | 169 | 173 |
| Thirteenth | 246 | 126 | 128 | 132 |
| Fourteenth | 29 | 12 | 12 | 12 |
| Fifteenth | 114 | 58 | 61 | 61 |
| Sixteenth | 2 | 0 | 0 | 0 |
| Spin-offs | 427 | 48 | 48 | 48 |
| Variants and apocrypha | 116 | 12 | 12 | 12 |

The unrated beats are not unknown in value: every one already holds a stored date and place (status “existing”), taken from the original JSON beat (1,335), a first-pass row (822) or a carried JSON beat (397). They were never graded. By medium they are mostly audio (671), comics (357), TV (350), novels (337) and short stories (194); 397 have no medium set.

**Two confidence fields.** Every beat has an old one and a new one. The old fields, `dateConfidence` and `locationConfidence`, hold a free-text evidence label ("interpolated", "pass 2 (fan wiki)", "medium", "unrated"); the counts above are for these. The new fields, `v2.dateRating` and `v2.placeRating`, use a plain scale (high, medium, low or unknown) and are blank on all 7,287 beats, so every beat is unrated there; only `v2.orderRating` is filled (715 high, from the catalogue rule). The editor's Date and Place filters read the new fields.

The Fourth Doctor total here is 302 beats in the Doctor’s own file; the 307 quoted earlier counted every beat tagged Fourth Doctor across all files.

## Steps

The work runs in batches by Doctor, smallest first, each batch its own PR for review.

1. **Triage by source.** A script lists every unrated beat with its stored value, its origin (original JSON beat, first-pass row, carried beat), its medium and any evidence already in the repo (ledger rows, wiki dump infobox, AHistory placement). Where the origin itself is evidence (a TV story’s AHistory placement, an owner ruling), the rating follows from that and needs no new search.
2. **One quick lookup per item.** For the rest, one pass through sources already in hand: the Tardis Wiki dump infobox setting, TARDIS.wiki, AHistory, Big Finish and publisher listings, and owned story text (never committed or quoted). One lookup per item, no deep dives; an item that needs more is parked as “none” with a note, not chased.
3. **Record the result.** Evidence found: the confidence is set from the existing scale, and the status and source note say what was found, as in earlier batches. Nothing found: confidence “none”, status “reviewed: no evidence found”, source note “looked at 22 Dec 2026”. A correction row and a ledger row for each beat; the stored value is never changed by this pass.
4. **Rebuild and check.** Two builds, audit problems 0, the unrated count shown before and after, and a spot check of a sample by someone other than the author of the batch.
5. **Close out.** When the count reaches zero, a test fails the build if any beat is unrated again.

## Decision rules

These are the rules already used in earlier batches; the pass adds no new ones except the meaning of “none”.

- **Confidence follows evidence, not position.** Our interpolated values rank below story text, wikis, AHistory and Big Finish. Interpolation never raises a rating.
- **One wiki page is one source.** The Tardis Wiki dump and TARDIS.wiki share ancestry, so together they count once: status “researched: one wiki page”. Two independent source families give “researched: two”.
- **Match the medium and the Doctor.** A wiki page for a different medium or a different Doctor is not evidence for the beat.
- **The stored value stays.** A rating pass does not move a date or a place. If the evidence disagrees with the stored value, the beat is listed for a separate decision, as before: an already-sourced date changes only with two independent sources or one authoritative source.
- **Multi-setting stories** are rated per beat, one beat per setting; a beat whose evidence covers only another setting stays “none” for this one.
- **“None” means looked at, nothing found.** It does not mean the value is wrong or the story is undated. It records that a lookup was made, on which date, and that no usable evidence turned up.
- **Copyrighted text** (transcripts, subtitles, comics, wiki dumps) is read but never committed or quoted; only titles, ratings, short notes, file names and counts go in the repo.

## Tests, review and PR shape

Twelve PRs, each of at most 302 beats, in this order. The first is a pilot to settle the method before the large Doctors.

| Batch | Content | Beats |
| --- | --- | --- |
| 1 (pilot) | First, Second, Fourteenth, Fifteenth, Variants, Spin-offs | 143 |
| 2 | Ninth | 123 |
| 3 | Third | 167 |
| 4 | Thirteenth | 132 |
| 5 | Twelfth | 173 |
| 6 | Sixth | 243 |
| 7 | Fifth | 265 |
| 8 | Fourth | 302 |
| 9 | Seventh | 289 |
| 10 | Eighth | 249 |
| 11 | Tenth | 212 |
| 12 | Eleventh | 256 |

Each PR carries:

- A before and after count of unrated beats in its batch, and how many were raised, how many became “none”, and how many were skipped with a reason.
- Correction rows and ledger rows for every beat touched, from a script kept in `docs/research/`, rerunnable and guarded so it changes nothing outside its batch.
- A ratchet test in the data CI job: the number of unrated beats may never rise, and the batch’s own beats must be zero.
- A rebuild twice with audit problems 0, as for every data PR.

The last PR adds the closing test: zero unrated beats anywhere, so a new unrated beat fails CI.

## Questions for Chas

1. **Which field carries "none"?** This plan counts the 2,554 beats whose old fields say "unrated". The new fields are blank on all 7,287, and their scale has no value that means "looked at, nothing found" (the editor README says unknown means unrated). Should "none" be added to the old strings only, or should the new fields be filled for every beat, with "none" added to their scale? The second is a much larger job: a mapping from each old label to high, medium or low for all 7,287 beats, then this pass for the rest.
2. **Does anything break on a new value?** `tools/earth_region_scores.py` and `scripts/beat_chronology_report_v1.py` read “unrated” by name. I would check every reader before the pilot batch and list what needs changing.
3. **Is one lookup per item the right bar?** The aim is speed: one pass through sources already in hand, then “none”. Is that enough, or should an item be allowed a second source before it is called “none”?
4. **Review sample.** Would you spot-check a fixed sample of each batch (for example 20 beats), or only the counts and the rules?
5. **TV stories (350).** Their stored values come from AHistory placements and owner rulings. May the rating follow that origin without a new search?
6. **Weaker levels stay for later.** After this pass, 2,312 dates are “interpolated”, 2,215 locations “inferred”, 392 “lead only” and “matched, not verified” on 357 dates and 394 locations. Is a second pass on those wanted afterwards, or are they out of scope?

## Reviewer's answers (Chas, 22 Dec 2026 10:05) and the resulting rules

The reviewer supports the plan and the 143-beat pilot, subject to the owner's approval. Answers to the six questions:

1. **Field.** Use the old `dateConfidence` and `locationConfidence` only for now. Leave the empty v2 ratings alone until their schema and editor meaning are settled, so there is no second migration.
2. **Readers.** Check every reader of "unrated" before the pilot (filters, scores, the editor and reports). "None" means reviewed with no supporting evidence, not an unknown stored value.
3. **One lookup is enough.** Reuse existing evidence; one lookup can serve both date and place. Record the actual source checked and the date. A source that could not be opened is not a completed lookup. If the evidence contradicts the stored value, flag that separately and do not raise confidence for that value.
4. **Review sample.** Up to 20 representative beats per batch (including "none", upgrades, multi-setting and TV); counts and automated invariants for the rest.
5. **TV.** May use existing traceable AHistory or owner evidence without a fresh search; keep owner rulings distinct from sources, and date distinct from place.
6. **Weaker levels** (interpolated, inferred, lead only, matched not verified) are out of scope, to be revisited only if the owner wants.

Pilot guardrails: preserve stored dates, places, stable IDs and unrelated fields; count date and location separately; keep "skipped" distinct from "reviewed"; a ratchet test against reintroductions. No exhaustive research.

## Revised sequence: migrate to the v2 ratings first (The Dude, 22 Dec 2026 10:19)

The owner wants the old confidence labels migrated to the v2 ratings before the unrated review: "Let's migrate to v2, before we review the ratings." This reverses the reviewer's earlier advice (10:05) to leave v2 alone, so it needs the reviewer's agreement before anything is built. The v2 scale now includes "none" (PR 138).

**Step 0, the migration.** Every beat gets `v2.dateRating` and `v2.placeRating` from its old label, through one mapping table (`docs/eyespider_combined_list/confidence_map_v1.csv`, proposed) applied at build time. A rating set by hand in the editor or by a correction row overrides the mapping. The old fields are kept unchanged. The table below is a proposal; the counts are what it would produce on main today.

| v2 rating | Date: old labels | Date beats | Place: old labels | Place beats |
| --- | --- | --- | --- | --- |
| high | high, AHistory, confident | 259 | high, sourced, "researched, wiki and transcript agree", "researched, wiki, plot summary and Big Finish release page", ruling where the place is sourced | 106 |
| medium | medium, pass 2 and pass 5 fan wiki, "researched, one wiki page", pass 2 timeline, outside source, story text, the two story-level labels, ruling (an owner ruling on a position) | 1,750 | medium, pass 2 and pass 5 fan wiki, "researched, one wiki page", pass 2 planets list, outside source, ruling where the place is only inferred | 1,443 |
| low | low, low-medium, "matched, not verified", "copied from host beat; not checked", pass 2 fuzzy, unverified plotting proxy | 816 | low, low-medium, "matched, not verified", "lead only", "copied from host beat; not checked" | 1,038 |
| none | interpolated, inferred, placeholder | 2,477 | inferred | 2,217 |
| unknown | unrated, unknown, blank, existing | 1,985 | unrated, unknown, blank, existing | 2,483 |

**Judgement calls for the reviewer:**

1. Our own interpolated, inferred and placeholder values map to "none": they were made without a source, so "no supporting evidence" is accurate. The alternative is "unknown", which would send 2,000 more beats into the review.
2. A "ruling" (134 dates, 58 places that are only inferred) maps to "medium", never to "none". The owner's rulings may not rest on in-story evidence, but they come from decades of experience in the field, so medium is the lowest they can be (The Dude, 22 Dec 10:27). The ruling stays in the source note; a ruling on a sourced place stays "high". This point is decided by the owner, not open.
3. AHistory maps to "high" (131 dates). The alternative is "medium", since it is a reference work and not a primary source.
4. Low-medium maps to "low", the cautious side.

**Step 1 onward, the unrated review** then works on the v2 "unknown" beats (1,985 for date, 2,483 for place): quick lookup, then high, medium or low if evidence is found, otherwise "none". The batches, sample sizes and guardrails stay as agreed. The ratchet test counts v2 "unknown" instead of the old "unrated". The readers of "unrated" and of the v2 ratings are checked before the migration PR.

**What this changes:** the old fields stay as the evidence description; the v2 ratings become the single clean scale the editor filters on. The migration is one mechanical PR (mapping table, build step, tests that every beat has a rating and that the counts match the table), so it can be reviewed on the mapping alone.
