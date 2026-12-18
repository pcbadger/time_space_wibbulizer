# Graph Lord — Canonical Story Migration Proposal and Fifth Doctor Pilot

**Version:** 1.0 · **Status:** design + read-only pilot; no approved migrations · **Date:** 2026-12-18

## Human-readable summary

**Recommendation: keep the enriched Graph Lord timeline, rebuild its story identities against Eyespider, and migrate the existing beats onto verified canonical stories.** Do not discard the current data or treat an Eyespider omission as proof that an adventure is fictitious. The present records conflate adventures, adaptations, alternate editions, footnotes, Doctor appearances, and individual timeline events; that is a schema problem as well as a data-quality problem.

The migration should preserve every old record and every original ID in an immutable crosswalk. First establish which *works* exist, then identify alternate titles, editions, adaptations and actual duplicate records; only after human approval assign stable opaque IDs to canonical stories and link timeline beats to them. Publications are research metadata and disambiguators, **not normally timeline display fields**. Location, time, scene, uncertainty and other enriched timeline evidence must survive intact.

**Pilot:** Fifth Doctor `data/doctor_05.json` on `chas/doctor-timeline-editor` has **520 beats**. The uploaded Eyespider CSV has **5,218 rows**, of which **362** belong to the Fifth Doctor and **326** have eligible nonblank primary titles. A first reproducible *same-Doctor, normalised-title* comparison produced **140 unmatched (Queue A)**, **25 matched with mechanical warnings (Queue B)**, and **355 apparently matched without those warnings (ledger)**. These are **triage buckets, not verified identities**. No files in the repository were changed. A more complete cross-Doctor/alias/publication/episode reconciliation is still required.

**Pilot conclusion:** migration is feasible, but title equality is not identity equality, and one beat is not necessarily one adventure. At least **63 normalised-title groups** contain multiple Fifth Doctor records (**149 records** in those groups). These are candidate relationships, not 63 duplicate adventures. In particular, a TV serial plus its novelisation and a TV serial with multiple geographically distinct beats must not be collapsed in the same way.

## A. Authority, scope and non-negotiables

- **Decision authority:** The Dude. No automatic deletion, merge, split, retitle, re-ID, deploy, or catalogue change.
- **Reference authority:** Eyespider is a very reliable but non-exhaustive *identity seed*, not an absolute whitelist. Retain the original reference row and source anchor; do not convert contextual linked-story names into standalone catalogue entries.
- **Data authority:** Graph Lord's dates, locations, cast, events, chronology, source notes and confidence annotations are valuable research, but may be uncertain. Do not silently replace, infer or copy them across stories.
- **Publication role:** research, provenance, source attribution, original-medium determination, and same-title disambiguation; ordinarily excluded from timeline display.
- **Identity:** the existence of a publication or anthology does not prove a particular individual story exists in it.
- **Identity boundaries:** story ≠ manifestation/source ≠ timeline beat ≠ appearance/footnote. Different same-title stories can coexist; multi-Doctor stories may share one story identity across Doctor timelines.
- **No data loss:** every old record has an outcome and immutable provenance. Suspect records go into review/quarantine, never silent deletion.

## B. Target entities

### `story` — narrative work
`story_id` (opaque immutable), `canonical_title`, `title_variants[]`, `work_kind` (original_adventure / derivative_adaptation / edition_or_cut / uncertain), `identity_status` (verified / provisional / quarantined), `verification_evidence[]`, `created_from_reference[]`.

**Canonical-story policy:** Original adventure is the default timeline story. Novelisations, readings, adaptations and editions point to their source work, but remain identifiable manifestations. Where an adaptation adds a materially different story event, preserve it as a version-specific claim/beat pending review; don't automatically conflate divergent continuity.

### `source_manifestation` — publication, release or edition
`source_id` (opaque immutable), `story_id`, `publication_title`, `individual_title_as_published`, `publisher_or_series`, `release_date`, `medium`, `adaptation_of_source_id`, `edition_of_source_id`, `citation`, `verification_status`. Anthology and box-set containers are related entities, not adventures.

### `timeline_beat` — situated narrative event
`beat_id` (opaque immutable), `story_id` (nullable while quarantined), `doctor_ids[]`, `source_specificity`, `event`, `location`, `time`, `order`, `confidence`, `evidence`, `parent_beat_id` (optional). Multiple beats per story are normal. Preserve different meaningful locations, times and scene perspectives.

### `appearance` / `context_note`
`appearance_id`, `story_id` (nullable), `doctor_id`, `reference_context`, `timeline_beat_id` (nullable), `role` (appearance / flashback / unseen / cross-story note), `evidence`. A footnote may be meaningful without being an independent adventure.

### `legacy_record_map` — immutable crosswalk
`legacy_dataset`, `legacy_id`, `legacy_row_ordinal`, `raw_title`, `raw_category`, `legacy_payload_checksum`, `new_story_id` (nullable), `new_beat_id` (nullable), `new_source_id` (nullable), `mapping_type`, `decision_status`, `reviewer`, `evidence`, `migration_version`. **Composite identity must include dataset and row ordinal**, because legacy IDs are not guaranteed globally unique or semantically trustworthy.

### `review_case`
`case_id`, `legacy_record_refs[]`, `issue_codes[]`, `candidate_story_ids[]`, `candidate_reference_rows[]`, `identity_result`, `doctor_result`, `source_result`, `medium_result`, `beat_result`, `priority`, `decision`, `evidence`, `reviewer`, `timestamp`.

## C. Stable IDs and aliases

- New IDs are **opaque and permanent**: `ST-000001`, `BT-000001`, `SRC-000001`, `AP-000001` (examples only, not allocated IDs).
- Never encode Doctor, publisher, medium, year or title into canonical IDs; all are revisable attributes.
- Prefer deterministic allocation from an **approved, frozen identity manifest** (sorted stable source keys + reviewed collision resolution), not from the order of a changing CSV or the sequence of an AI run.
- Store legacy IDs and Eyespider anchors as aliases/provenance, never as proof of identity.
- Do not assign permanent IDs to unverified phantom candidates; use temporary review-case keys.
- Make migrations reversible by keeping original snapshot + full old-to-new mapping and explicit transformation records.

## D. Matching pipeline (read-only first)

1. **Snapshot and validate:** pin Git commit SHA, CSV checksum, parser version and rules version. Count and checksum every input record.
2. **Reference extraction:** accept nonblank `title` from actual story rows; keep `doctor`, `source`, `Publication`, `seq`, `title_parts`, `anchor_id`, notes. Exclude footnote-only/blank-title rows from the *primary title index*. Preserve their linked-story text as contextual evidence only.
3. **Title parsing:** preserve raw title; detect instalment markers before stripping annotations; protect genuine title parentheses (*The Man from DOCT(OR)*, *The Man Who (Nearly) Killed Christmas*); remove opening `Doctor Who and`; normalise punctuation, case, whitespace; retain removed parentheses/brackets and their source-attribution warnings. `Special Edition`, `Junior`, alternate cuts and anthology prefixes require specific checks.
4. **Candidate search:** same-Doctor exact → same-Doctor normalised → verified alias → verified component/serial episode → cross-Doctor diagnostic → fuzzy *suggestions only*. Slash titles are never blindly split; use `title_parts` and independent source evidence. Multi-Doctor titles are indexed across participating Doctors only when evidence supports participation.
5. **Independent validation axes:** (a) individual work exists, (b) Doctor appears, (c) original medium, (d) claimed publication contains that work, (e) adaptation/edition relationship, (f) beat is independent/meaningfully situated. A title match must **not** clear a false anthology attribution.
6. **Candidate grouping:** group records by *verified story identity*, not just normalised title. Detect same-title distinct works, serial/episode relationships, original/adaptation pairs, multi-Doctor appearances, redundant aggregates, genuine split beats and footnotes.
7. **Queue routing:** **A** unmatched/uncertain identity; **B** matched but suspicious metadata/relationships; **ledger** apparently matched without substantive warnings. Keep separate `identity_confidence` and `metadata_warnings`; even ledger records are not independently source-verified.
8. **Human review:** capture evidence, reason and disposition. Approved decisions feed a versioned mapping manifest; unresolved items remain quarantined.
9. **Dry-run migration:** create canonical story/source/beat/appearance tables and complete crosswalk in an isolated staging area. Compare source and destination counts/relationships and render old vs proposed timeline.
10. **Approved migration:** only after explicit authorization; use transaction/versioned snapshot, rollback plan, frozen mapping, post-migration assertions and sign-off.

## E. Review taxonomy

`UNMATCHED_REFERENCE`, `REFERENCE_OMISSION`, `WRONG_DOCTOR`, `VALID_STORY_WRONG_SOURCE`, `WRONG_ORIGINAL_MEDIUM`, `NON_STORY_PUBLICATION`, `CONTAINER_AS_STORY`, `ALTERNATE_TITLE`, `EDITION_OR_CUT`, `NOVELISATION`, `AUDIO_ADAPTATION`, `READING`, `MULTI_DOCTOR_APPEARANCE`, `FOOTNOTE_NOT_STORY`, `REDUNDANT_AGGREGATE`, `COMBINED_UNRELATED`, `GENUINE_SPLIT_BEAT`, `POSSIBLE_DUPLICATE_BEAT`, `SAME_TITLE_DISTINCT_WORKS`, `SOURCE_ANNOTATION`, `UNRESOLVED_SLASH`, `UNVERIFIED`.

Review outcomes: `VALID_AS_IS`, `VALID_STORY_WRONG_SOURCE`, `VALID_REFERENCE_OMISSION`, `CORRECT_DOCTOR_OR_MEDIUM`, `LINK_AS_ADAPTATION`, `LINK_AS_ALTERNATE_TITLE`, `LINK_AS_EDITION`, `LINK_AS_APPEARANCE`, `RETAIN_SPLIT_BEAT`, `PROPOSE_CONSOLIDATION`, `NON_STORY`, `COMBINED_WORKS`, `QUARANTINE`, `UNRESOLVED`. No outcome implies immediate deletion.

## F. Fifth Doctor pilot: actual observed data

**Source:** `pcbadger/time_space_wibbulizer`, `chas/doctor-timeline-editor`, `data/doctor_05.json`, fetched read-only on 2026-12-18. Eyespider source: user-supplied `eyespider_complete_adventures.csv`.

| Metric | Observed |
|---|---:|
| Graph Lord records | 520 |
| Reference rows (all Doctors) | 5,218 |
| Fifth Doctor reference rows | 362 |
| Fifth Doctor primary titled rows | 326 |
| Fifth Doctor Graph Lord unique normalised titles | 434 |
| Repeated-title groups | 63 |
| Records in repeated-title groups | 149 |
| Records with `v2.media` footnote/scene-in-another-story | 30 |
| Graph Lord `category: novel` | 115 |
| Graph Lord `category: audio` | 223 |
| Graph Lord `category: short` | 80 |
| Graph Lord `category: tv` | 45 |
| Graph Lord `category: comic` | 38 |
| Graph Lord `category: untelevised` | 12 |
| Graph Lord `category: game` | 6 |
| Graph Lord `category: mini` | 1 |
| Queue A — direct normalised-title unmatched | 140 |
| Queue B — direct matched, mechanical warnings | 25 |
| Ledger — direct matched, no mechanical warnings | 355 |

**Important limitation:** this pass matched primary titled Eyespider Fifth Doctor rows against Graph Lord Fifth Doctor titles. It has **not** fully reconciled aliases, all Doctor appearances, source contents, slash components or adaptations. The queues are preliminary; the numbers supersede the earlier rough figure of 26 Queue B / 354 ledger, which was corrected by the explicit recomputation.

### Concrete pilot test cases

| Graph Lord record(s) | Observed pattern | Required treatment |
|---|---|---|
| `118` TV + `V2-FIFTHD-0002` prose, *Castrovalva* | same title, TV + novelisation | one underlying adventure; retain source manifestation, do not duplicate timeline story |
| `121`, `SPL-121-2`, `V2-FIFTHD-0092`, *The Visitation* | Oxfordshire / London split beats + novelisation | retain distinct scene beats, link novelisation as derivative |
| `123a`, `123b`, `V2-FIFTHD-0062`, *Earthshock* | freighter vs 65m BCE impact + prose | retain meaningful event split |
| `VMA-29` + `V2-FIFTHD-0006`, *Cold Fusion* | original novel + audio | research audio adaptation, preserve original |
| `YB-95-3TH`, *The Immortals (1995 Yearbook)* | Eyespider identifies Fifth Doctor short story, `ST: Past Tense` | valid story; source wrong; category `novel` misleading; ID suffix untrustworthy |
| `YB-95-5TH`, *Blood Invocation (1995 Yearbook)* | Graph Lord media `Comic`, category `novel`; Eyespider title exists | medium conflict; check source, do not infer phantom |
| `SS-5-DEEP`, *The Deep (Short Trips: Zodiac)* | Graph Lord media `Audio`, category `novel`; Eyespider Fifth Doctor story | investigate medium/source; keep identity and medium checks separate |
| `MD-5-STDP` and `MD-2/3/4/6/7-STDP`, *The Constant Doctor* | one multi-incarnation work represented in Fifth dataset six times | research participation and beat differences; avoid creating six canonical stories |
| `row785`, `SPL-row785-2`, *Castle of Fear* | distinct Stockbridge beats | retain if meaningful |
| `row786`, `SPL-row786-2`, `SPL-row786-3`, *The Eternal Summer* | three dates / scene beats | retain if meaningful |
| `ANN-84-05` + `COM-5-ANN84B`, *The Invasion of the Space-Pirates* | prose/comic with same title, different year labels | **do not assume adaptation or duplicate**; source-check distinct works |
| `ANN-83-04` + `COM-5-ANN85B`, *The Eye of Time* | prose/comic with same title, different year labels | source-check; title collision alone is insufficient |
| `V2-FIFTHD-0398`, *The Five Doctors: Special Edition* | absent under that exact reference title | probable edition/cut candidate; don't create a new adventure automatically |
| `V2-FIFTHD-0423`, *Whotopia: The Ultimate Guide to the Whoniverse* | unmatched; classified Other | investigate as reference publication rather than adventure |
| `row1517` + `row1517/r128Fift`, *Collision Course* | footnote + audio record | retain Doctor appearance context; review whether any beats are genuinely redundant |
| `P31-0793`, *The Comet's Tail* | unmatched Fifth Doctor primary title | research identity; do not assume fictitious |

**User-verified correction:** *The Immortals* is a legitimate Fifth Doctor short story from *Short Trips*, not the 1995 Yearbook. The uploaded Eyespider CSV specifies `ST: Past Tense`.

### Pilot observations and implications

1. **No bulk ID assignment yet.** The identity manifest is not approved, and several records require source verification.
2. **No blanket duplicate collapse.** Repeated title groups include adaptations, multiple timeline beats, footnotes and potentially unrelated works.
3. **No blanket `novel` purge.** The category has been used for short prose, comics and adaptations; repair original-medium metadata only after source checking.
4. **Don't treat all parentheses as source labels.** `(2. Stockbridge — 1899)` is a beat marker; `(Decalog 3)` is a publication annotation; genuine title parentheses also exist.
5. **Graph Lord-only material must survive.** Games, obscure stories and multi-Doctor appearances can legitimately be absent from a chronological primary-story list.
6. **Source-level correction is not timeline change.** *The Immortals* should retain its timeline placement unless independent evidence warrants a change.

## G. Migration gates and invariants

**Gate 0 — input completeness:** all 520 records present; immutable snapshot and checksum; no duplicate crosswalk composite keys.

**Gate 1 — candidate coverage:** every legacy record in exactly one queue/ledger; each unmatched record has a research question; no silently dropped footnotes.

**Gate 2 — identity review:** every proposed canonical story supported by at least one source; ambiguous titles not auto-merged; publication checked independently.

**Gate 3 — beat preservation:** every nonredundant legacy event has a proposed destination beat; time/location/event text and confidence survive; distinct scene beats remain separate.

**Gate 4 — referential integrity:** every destination beat points to verified/provisional story or explicit quarantine case; all sources/appearances/crosswalk entries resolve; multi-Doctor links don't create redundant story IDs.

**Gate 5 — rollback:** restore source snapshot and original display; no irreversible ID reuse or deleted source payload.

**Gate 6 — sign-off:** The Dude explicitly approves reviewed mapping and specific proposed changes before any repository modification.

## H. Recommended next engineering iteration

1. Export a pinned Fifth Doctor JSON snapshot into the same local working directory as the Eyespider CSV (read-only retrieval). Record commit SHA and SHA-256 of both inputs.
2. Run `fifth_doctor_migration_pilot.py` (bundled) to produce complete A/B/ledger JSONL and summary from the two source files. It deliberately does **not** assign canonical IDs or edit source files.
3. Expand candidate generation with all-Doctor reference titles, verified aliases, serial components and explicit adaptation edges. Compare to baseline to measure false positives.
4. Review ~20 high-risk cases across: false publications, adaptations, annual comic/prose title collisions, multi-Doctor footnotes, same-title distinct stories and real split beats.
5. Produce an approved *identity manifest* and only then test deterministic new-ID allocation and crosswalk generation in staging.

## I. Explicit out-of-scope work

No changes to GitHub, no source cleanup, no deleting or merging records, no UI change, no definitive statement that all Queue A records are fictitious, and no permanent new IDs. The script and pilot are migration research artifacts only.