# Graph Lord — Reference Catalogue Exception Audit
**AI-optimised execution specification · v1.0 · 18 December 2026**

## 0. Mission and authority
Build a **read-only, reproducible exception-finding audit** comparing every active Graph Lord Doctor dataset beat against the user's near-complete reference list. Produce three mutually exclusive record-level outputs:

- **Queue A — Missing / uncertain reference matches:** no confidently established same-Doctor story or episode identity.
- **Queue B — Matched but suspicious:** a credible match exists, but independent checks reveal a potentially incorrect attribution, source, medium, aggregation, or other anomaly.
- **Matched ledger — Unflagged:** credible match with no substantive warnings.

Each source record must appear **exactly once** in A, B, or the ledger. Supplementary candidate/relationship tables may contain multiple rows per record. **Nothing is automatically deleted, merged, split, retitled, or written back.** The Dude alone approves any proposed changes. A missing reference match is *not* evidence that a story is nonexistent: the reference is exceptionally good, not exhaustive.

## 1. Source inputs and provenance

### 1.1 Reference list
The supplied sample is a Markdown pipe table with columns (preserve both `doctor` and `Doctor`):
`doctor | source | title | Publication | notes | Doctor | seq | title_parts | anchor_id | Linked story | footnote_link`.

Sample input: `Pasted markdown.md` (First Doctor excerpt; **not the complete reference**). Import the eventual full reference in the same format. Treat `source` as the source's *category label* (e.g., `Short stories`, `TV episodes`, `Unseen adventures and other footnotes`), and `Publication` as publication/container context. Retain source row number, raw cell strings, escaped URLs, source file hash, and ingestion warnings. `<br>` or whitespace-only values are blank. Do not infer that an item mentioned in `notes` or `Linked story` is the primary title of that row.

**Eligibility:** only nonblank `title` rows are primary reference-story candidates. Rows whose `source` is `Unseen adventures and other footnotes`, or whose `title_parts` is `0`, are contextual evidence, **not** independently validated adventure titles. Do not drop them: retain in a separate contextual index. `title_parts > 1` suggests multiple titled components, but does not conclusively prove slash semantics; validate against source/episode metadata. `anchor_id` may help identify a publication or episode but is not a globally unique adventure ID.

### 1.2 Graph Lord
Read the designated repository and branch (initial target: `pcbadger/time_space_wibbulizer`, `chas/doctor-timeline-editor`, `data/doctor_*.json`) using read-only operations. Preserve every beat's exact JSON, source file, Doctor attribution, ID, title, category, `v2.media` when present, location, event, dates, `sourceIds`, and all provenance. The stable audit key is `(source_file, record_index, original_id)`; do not assume IDs are globally unique. Preserve a snapshot hash and branch/commit if available. Do not assume `category: novel` means an original novel: it can include novelisations or short prose.

### 1.3 Rule baseline
Apply the established `graph_lord_matching_rules_v4.md` as a baseline where relevant, with the more specific identity-validation rules in this document taking precedence for this **exception audit**. Never use any matching rule as automatic deletion authority.

## 2. Parsing and canonical representations

For each reference or Graph Lord title create, without overwriting the raw value:

- `raw_title`
- `title_without_annotations`
- `canonical_title`
- `title_components[]` (candidate components, not automatically separate adventures)
- `annotations[]` with exact text, bracket type and offsets
- `part_number` / `part_label` where applicable
- `collection_or_series_prefix` where verifiable
- `normalization_trace[]`

Normalization, in order:
1. Protect literal title parentheses in **`The Man from DOCT(OR)`** and **`The Man Who (Nearly) Killed Christmas`**.
2. Capture `Part One` / `Part 1` and equivalent numbered instalments **before** removing parentheses; keep different part numbers distinct.
3. Extract ordinary `(...)` and `[...]` annotations for independent risk assessment; remove from comparison string only. Do **not** discard their evidence (e.g., `(Decalog 5)`, `(Short Trips and Sidesteps)`, `(1. ATMOS Factory)`).
4. Detect `/` and proposed title components, but **do not split records or assume** slash means two stories. A slash can separate aliases, instalments, unrelated works, a series/episode label, or merely be punctuation.
5. Remove an opening `Doctor Who and` (case-insensitive) for search matching.
6. Normalize Unicode typography, case, whitespace and non-semantic punctuation; preserve a reversible trace. Do not strip meaningful words, numerals, part identities or arbitrary articles (`The`) as an exact-match operation.
7. Remove known **collection prefix** from *comparison/display proposal only*, with evidence and retained metadata; e.g., `Dark Eyes 2: The Traitor` → candidate `The Traitor`, series `Dark Eyes`, volume `2`. Never broadly strip a colon prefix without verifying that it is a collection label.

Use fuzzy matching only for **candidate retrieval**, not confirmation. Preserve original titles and historical variants. Same title + Doctor + medium can represent distinct genuine works (known example: two *A New Life* records `P31-0636` and `P31-0636/r145Four`); do not collapse them.

## 3. Reference indexes
Build separately:

1. **Primary-story index:** eligible `title` rows keyed by Doctor and canonical title.
2. **Verified component index:** separately named TV episodes/instalments from grouped titles, preserving parent reference row and component order; only promote components when source type and `title_parts`/publication evidence support it.
3. **Alias index:** evidence-backed historical/alternative titles; never generate aliases solely from title similarity.
4. **Publication/container index:** `Publication`, anthology names, annuals, box sets, series labels; context and warning detection **only**, not story identity.
5. **Context index:** footnote-only rows, `notes`, `Linked story`, links; **supporting leads only**, never proof that a story belongs to that Doctor or is a primary adventure.
6. **Cross-Doctor index:** diagnostic search across all Doctors; never authorize a cross-Doctor merge.

Reference sample cautions: `The Longest Story in the World` occurs in a First Doctor **footnote** and linked-story field; this is **not** the same as a primary `title` row. First Doctor TV entries include multi-episode slash titles with `title_parts` counts. `Seven to One` is a primary First Doctor audio entry with cross-Doctor appearances described in notes: appearances are not automatically separate primary adventures.

## 4. Deterministic candidate generation (ordered)
For each Graph Lord beat, retrieve candidate reference identities using:

1. Same Doctor + exact raw primary title.
2. Same Doctor + normalized primary title.
3. Same Doctor + **verified** alias.
4. Same Doctor + **verified** episode/instalment component.
5. Same Doctor + documented series-prefix removal.
6. Same Doctor + fuzzy candidate (lead only).
7. Other Doctor + exact/normalized primary or verified component (diagnostic only).
8. Contextual reference/linked-story mention (lead only).
9. Publication/container title collision (warning only).
10. Other Graph Lord records with same identity, or individually represented slash components (possible redundant aggregates).

Require the matching *work identity*, not merely a string collision. A strong same-Doctor title match can establish `MATCHED` **for reference coverage**, but must still pass the independent warning scan. A same-title record with a conflicting source publication is **Queue B** if its underlying title identity is credible; otherwise **Queue A**. Cross-Doctor-only and contextual-only hits cannot clear Queue A.

## 5. Independent warning scan — ALWAYS run, even on exact matches

| Code | Trigger / research question |
|---|---|
| `WRONG_DOCTOR` | Strong title evidence belongs to another Doctor, or assigned Doctor contradicts known work. |
| `UNVERIFIED_STORY_IDENTITY` | May be nonexistent, a fabricated anthology item, or a non-story label. |
| `PUBLICATION_MISMATCH` | Bracket/source claims story belongs to an anthology that does not contain it; verification required before asserting mismatch. |
| `BRACKETED_SOURCE` | Parentheses/square brackets identify a collection, edition, source, or unexpected Doctor; **suspect, not automatically wrong**. |
| `CONTAINER_AS_STORY` | Anthology, series, box set or volume label may be mistaken for a constituent adventure. Some Fourth Doctor box-set names are also genuine story names: verify individually. |
| `MEDIA_CONFLICT` | Claimed novel/audio/comic/TV classification contradicts known original format; annuals can contain prose **and** comics. |
| `ADAPTATION_OR_READING` | Novelisation, audio adaptation, audiobook, reading, or revised edition may repeat an original adventure; verify direction. |
| `COMBINED_UNRELATED` | Slash joins unrelated works, potentially different Doctors. |
| `UNRESOLVED_SLASH` | Slash semantics unclear; do not split beats automatically. |
| `REDUNDANT_AGGREGATE` | Combined story record may duplicate individually represented stories. |
| `EPISODE_PARENT_COLLISION` | TV serial title, episode title, and instalment are confused. |
| `AMBIGUOUS_IDENTITY` | Same name refers to different works (e.g., *The Daleks*); require manual resolution. |
| `REFERENCE_OMISSION_POSSIBLE` | Credible real adventure may be absent from the near-complete reference. |
| `SOURCE_METADATA_CONFLICT` | `sourceIds`, dates, Doctor, publication, or original medium disagree. |

**Warnings have states:** `observed` (directly visible), `suspected` (plausible), `verified` (independently evidenced), and `disproven`. Do not label a publication mismatch `verified` without checking contents. An ordinary scene-location parenthesis can be a low-severity annotation rather than an identity concern; bracket presence alone must not flood Queue B with thousands of trivial cases.

## 6. Routing and priority

For each Graph Lord record, after candidate retrieval and independent warning scan:

```text
if no credible same-Doctor primary/verified-component/verified-alias match:
    queue = A
elif substantive unresolved or verified identity/source/Doctor/media/aggregate warning:
    queue = B
else:
    queue = MATCHED_LEDGER
```

A `BRACKETED_SOURCE` observation with only a benign location/beat label does **not** by itself require B. An unverified anthology/source annotation does. Mere low-confidence fuzzy similarity never promotes a record out of A. One source record goes to **one queue only**; record every additional issue in `warnings[]`. `priority` is independent of queue: `CRITICAL` (possible nonexistent work, wrong Doctor, unrelated combined works), `HIGH` (publication/source conflict, collection-as-story), `MEDIUM` (ambiguous slash, adaptation/medium), `LOW` (benign variants). Prioritize verified/observed evidence over speculation.

**No changes to Graph Lord.** A proposed correction is a human-review suggestion, not an executable instruction.

## 7. Required deliverables

1. `investigation_queue.xlsx` — sheets **Queue A**, **Queue B**, **Matched ledger**, **Summary**, **Definitions**; filterable, frozen headers, clickable source links where available, no macros. Include review status and reviewer notes columns (initially blank).
2. `matching_results.jsonl` — one JSON object per Graph Lord record, exact raw source key, queue, priority, original title, Doctor, original media/category, canonical title, annotations, title components, candidates with reference row IDs and match method, warnings with evidence/state, and proposed *research questions*; never invented citations.
3. `audit_summary.md` — input snapshots and counts, coverage per Doctor, queue distributions, most common warnings, key examples, unresolved methodology limits, QA results.
4. Optional `candidate_matches.csv` — one row per candidate when useful for filtering. Keep independent of one-record-per-beat invariant.

Minimum JSONL example (illustrative, not a verified verdict):
```json
{"source_key":{"file":"data/doctor_08.json","index":0,"id":"EDA-72"},"doctor":"Eighth Doctor","raw_title":"The Sleep of Reason / The Longest Story in the World","queue":"A","priority":"CRITICAL","match_status":"NO_CREDIBLE_WHOLE_RECORD_MATCH","components":["The Sleep of Reason","The Longest Story in the World"],"warnings":[{"code":"COMBINED_UNRELATED","state":"suspected","evidence":"Different Doctor/work attribution reported; verify individual source records"}],"candidates":[],"research_question":"Identify both works and determine why one Eighth Doctor record combines them.","automatic_change_allowed":false}
```
Do not assume the example `index` is the actual record index.

## 8. QA invariants and acceptance tests

**Accounting:** `total_graph_beats == count(A) + count(B) + count(MATCHED_LEDGER)`; no missing or duplicated `(file,index,id)` keys; every output record points to its exact input. Re-running unchanged inputs and rule version yields identical routing (ignoring generated timestamps). Reference footnotes cannot satisfy primary match; no automated changes; no source-title loss. Validate parser row counts, malformed Markdown cells, `title_parts` versus proposed component count, and Doctor-name normalization. Audit matched samples for false reassurance and flagged samples for false positives.

**Known regression cases:**
- `The Longest Story in the World` First Doctor **footnote** does not by itself validate an Eighth Doctor novel; combined `EDA-72` is suspect.
- `Time of Your Life` legitimate Sixth Doctor novel; `The Time of Your Life (Decalog 1)` and `(Decalog 5)` require independent anthology-content checks, even if normalized title resembles the novel. Do not assume an article difference proves identity.
- *Short Trips* collections can contain prose stories; readings can be audio; do not treat collection name as a novel or a story.
- `Dark Eyes N: ...` prefixes are series metadata; separate individual story records already exist; combined aggregate records must not spawn duplicates.
- `World of Damnation / Sweet Salvation` are distinct titled instalments but a combined timeline beat must not be blindly cloned.
- `Utopia / The Sound of Drums / Last of the Time Lords` and other TV multipart titles: distinguish episode and parent story without resolving disputed story counts.
- *A New Life* (`P31-0636`, `P31-0636/r145Four`) are genuinely distinct same-titled works: preserve both.
- *The Pescatons* original audio and subsequent prose novelisation: direction of adaptation matters.
- *The Daleks* and First Doctor serial episode collisions: manual disambiguation.
- `The Man from DOCT(OR)` and `The Man Who (Nearly) Killed Christmas`: protect legitimate parentheses.
- Annual same-title prose/comic collisions: verify contents, not just category.
- `Mission to the Unknown` can be an alternative novelisation title in *The Daleks' Master Plan* context; preserve alias/provenance.

## 9. Execution stages / stop conditions

**Stage 0:** obtain full reference and branch snapshot. If only the sample is supplied, **do not report full-catalogue unmatched rates**.
**Stage 1:** parse, profile and index reference; report invalid rows and ambiguous slash groups.
**Stage 2:** extract all Doctor beats; confirm totals and hashes.
**Stage 3:** deterministic normalization, candidate retrieval, independent warning scan, A/B/ledger routing.
**Stage 4:** QA invariants and stratified manual spot checks; fix *matching logic*, not source data, then rerun.
**Stage 5:** emit deliverables, with evidence gaps clearly labelled; research only the exceptions after user approval/selection.

**Stop and ask for clarification** if input Doctor mapping, column semantics, source file scope, or catalogue completeness materially affects output. Never silently treat linked-story notes as a full story list, never invent anthology contents, never infer a work's Doctor from a collection label, and never write to the repo.

## 10. Agent handoff prompt

> Execute the Graph Lord Reference Catalogue Exception Audit using this specification and the supplied **complete** reference table. First confirm input availability, snapshot and row counts. Use deterministic read-only matching to classify **every** Graph Lord beat into Queue A, Queue B, or Matched ledger; retain all original IDs and provenance. Do not assume an exact title match resolves Doctor, source or medium. Treat footnote/linked-story references as contextual only. Independently flag substantive bracket, anthology, slash, collection, media, and adaptation concerns. Generate the XLSX, JSONL, and summary; report QA accounting and uncertainties. Do not modify any repository data or automatically remove, merge, split or rename anything. If only a sample is available, stop after validating parsing/methodology and request the full reference for the complete audit.