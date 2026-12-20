# Graph Lord — Adaptation Matching Rules

## Purpose

This workflow has **three linked goals**:

1. **Resolve story identities consistently for research.** Normalise titles for searching and maintain variant-title/alias relationships without rewriting historical source titles or treating every title collision as the same work.
2. **Remove redundant adaptations from the active adventure dataset.** A novelisation of an existing television story is not a separate adventure and does not need its own active timeline entry. The same principle can apply to verified retellings, abridgements, alternate edits and adaptations of original novels. **Original novels are independent adventures and must remain.**
3. **Identify genuine duplicate records or beats.** Consolidate only records that represent the same event without a meaningful separate scene, location, time or continuity role; preserve legitimate multi-beat stories.

Matching produces **candidates for review**, not automatic deletions. Keep an audit trail of any approved removal or consolidation.

**Terminology:** In this project, **“novelisation” means a prose adaptation of a pre-existing story**, while **“novel” means an original prose adventure**. Other catalogues and contributors may use “novel” generically for both. **Never infer original-versus-adaptation status from `category: novel` or another media label alone.** Verify the underlying work and its publication relationship.

## Scope

- Search the **current, non-archived datasets only**. Ignore archived versions and historical snapshots.
- Compare records assigned to the **same Doctor**. Do not automatically merge stories across different Doctors, even when their titles match.
- Retain each record's original title, story ID, category/media, Doctor, and source file so matches can be traced back to the dataset.
- Do not change or remove repository records without approval.

## 1. Standard title normalisation

Before comparing titles:

1. **Remove an opening `Doctor Who and`** (case-insensitive). For example, `Doctor Who and the Daleks` becomes `the Daleks`.
2. **Remove bracketed annotations in dataset record titles**—parentheses `(...)` and square brackets `[...]`—**for comparison and title searches**, including the slash search. For example, `The Five Doctors (Death Zone)` becomes `The Five Doctors`. These bracketed additions are normally Graph Lord record annotations, **not part of the work's title**. **Two known legitimate title exceptions** are `The Man from DOCT(OR)` and `The Man Who (Nearly) Killed Christmas`: retain their brackets as part of the title when resolving identity and matching. Do not strip them to `The Man from DOCT` or `The Man Who Killed Christmas` as the sole comparison key. An exact/exception-aware title check must happen before generic bracket stripping. If additional legitimate bracketed titles are discovered, add them to an explicit exception list rather than silently stripping them.
3. **Normalise punctuation and spacing** for comparison: ignore case, treat punctuation as separators, collapse repeated spaces, and trim whitespace.
4. Compare the resulting titles **within the same Doctor**.

This helps find matches between a TV story and its novelisation, or between another original story and a later adaptation. Preserve the unmodified titles in the output; normalisation is only for matching. Maintain **canonical story identity** separately from **source title**, **normalised search title**, and **documented aliases**. An alias is a research/search aid, not permission to merge two works.

**Order of operations:** (a) preserve raw title; (b) check the legitimate-bracket exception list and recognise any bracketed `Part 1`/`Part One` instalment label; (c) strip other bracketed annotations; (d) perform slash detection on the cleaned title; (e) apply `Doctor Who and` removal, instalment-number normalisation and punctuation/spacing normalisation to comparison keys. Keep both raw and derived values.

## 2. Cross-media matching

Flag a group when records for the **same Doctor** have the **same normalised title** but **different media categories** (for example, `tv` versus `novel`, or `novel` versus `audio`).

Use the dataset's primary **category** for the initial cross-media test. Record the more detailed `v2.media` value separately, because it can contain descriptions such as `footnote (scene in another story)` rather than a clean medium label.

**Examples:**

- `The Daleks` (TV) ↔ `Doctor Who and the Daleks` (novelisation).
- `Nightshade` (novel) ↔ `Nightshade` (audio adaptation).

**Important:** `novel` as a dataset category does **not** distinguish an original novel from a novelisation. A matching title across media is **not proof** of adaptation. It may be a coincidental title, a classification inconsistency, a recording, or a genuinely separate story. Investigate the works' relationship before recommending exclusion.

## 3. Special Edition matching

When a title contains **`Special Edition`**:

1. Remove `Special Edition`, along with an adjacent optional `The` and its separating colon, hyphen, or extra spaces.
2. Apply the standard title normalisation rules.
3. Search for a corresponding title **for the same Doctor** in **TV or video** records.
4. Flag the special-edition record as a **probable alternate presentation of an existing story**, subject to verification.

**Examples:**

- `Battlefield: Special Edition` ↔ `Battlefield` (TV).
- `The Curse of Fenric - The Special Edition` ↔ `The Curse of Fenric` (TV; the original may be split into multiple setting/scene records).
- `The Five Doctors: Special Edition` ↔ `The Five Doctors` (TV).

A revised edit or effects update is generally **not a new adventure**, but check the record and release history before exclusion.

## 4. Junior matching

When a title contains the word **`Junior`**:

1. Remove `Junior` as a **whole word** (case-insensitive).
2. Apply the standard title normalisation rules, including removal of an opening `Doctor Who and`.
3. Search for a corresponding title **for the same Doctor** in **novel/prose** records.
4. Flag the junior record as a **probable abridged or adapted edition** of the existing novel, subject to verification.

**Examples:**

- `Junior Doctor Who and the Giant Robot` ↔ `Doctor Who and the Giant Robot` (novel).
- `Junior Doctor Who and the Brain of Morbius` ↔ `Doctor Who and the Brain of Morbius` (novel).

The intended target for this rule is the **underlying prose work**; verify whether that work is an original novel or a novelisation. Do not automatically call a novelisation an original novel merely because its record uses the `novel` category. The same title may also appear as a television story.

## 5. Multipart titles and slash-separated titles (candidate searches)

These are **additional candidate-discovery rules**, not evidence that two records are adaptations or that multiple episodes form one agreed story. Run them against the current, non-archived datasets, comparing within the same Doctor as above. Preserve the original title and one row per record.

### 5.1 Multipart titles: `Part One` and `Part 1`

- Identify titles containing **`Part` as a whole word** (case-insensitive). A title such as `Till Death Us Do Part` may be a false positive; do not interpret every occurrence as an instalment.
- For **matching**, treat equivalent written and numeric instalment numbers as the same: `Part One` = `Part 1`, `Part Two` = `Part 2`, `Part Three` = `Part 3`, and so forth where the number can be interpreted reliably. Ignore case and punctuation differences such as `: Part One`, `part 1`, or `(Part 1)` when identifying an instalment.
- **Keep the instalment number in the comparison key.** `Faithful Friends: Part One` can match `Faithful Friends part 1`, but **must not** automatically match `Faithful Friends part 3`. Do not strip `Part 1` or `Part One` as if it were merely a bracketed setting note.
- Apply the normal bracket-removal rule to **scene/setting annotations** (except the two explicitly recognised legitimate bracketed titles), but recognise a bracketed instalment label such as `(Part 1)` **before** removing brackets, so its instalment identity is not lost.
- Record both the normalised **base title** and the **instalment identifier** where one can be identified. A potential adaptation of an individual instalment is a different question from whether its instalments belong to one larger story.

### 5.2 Slash-separated titles: `/`

- **Remove parenthetical and square-bracketed annotations first**, then search the remaining title text for `/`. A slash that occurs only inside an annotation is **not** a slash-separated story title.
- Examples: `The Day of the Doctor (TARDIS / Gallifrey Orbit)` becomes `The Day of the Doctor` and **does not qualify**; `Terminus (Event One / Big Bang)` becomes `Terminus` and **does not qualify**; `The Empty Child / The Doctor Dances` **does qualify**.
- Treat a qualifying slash as a **review lead**, not proof of two stories. It may separate individual episodes, paired works, alternative titles or something else. Retain the full original title and any candidate component titles for review; **do not automatically split, merge, exclude or rename** records.
- Keep the slash-detection step separate from the ordinary punctuation-normalised comparison key: converting punctuation to spaces too early would hide the slash being investigated.

### 5.3 Episodes versus overarching story groupings

Modern Doctor Who may use individual episode titles without an agreed overarching story title or even an agreed number of stories. For example, whether `Utopia`, `The Sound of Drums` and `Last of the Time Lords` are one three-part story or two smaller stories is disputed. **Do not impose a grouping from title formatting alone.**

Record **instalment identity** (the specific part or episode) separately from **story grouping** (a proposed larger narrative and whether that grouping is confirmed, disputed or unknown). A grouping hypothesis must not overwrite episode titles or trigger an automatic adaptation/exclusion decision.

## 6. Known ambiguous titles, episode collisions and alternate novelisation titles

### 6.1 First Doctor episode-title collisions

Many First Doctor television episodes had individual on-screen titles even when the overall serial lacked an on-screen umbrella title. An individual episode title can therefore match a recognised serial title, an adaptation title, or an unrelated work. Use the supplied Seasons 1–3 episode-title reference as an **audit aid**, not an automatic exclusion list. Keep **episode identity** separate from **parent television story identity**. Most of the previously identified First Doctor title collisions appear legitimate or involve multiple beats; inspect duplication rather than assuming a false adaptation.

### 6.2 `The Daleks` / `The Mutants`: mandatory manual disambiguation

**Never automatically merge, exclude or assign a canonical work solely from `The Daleks` or `The Mutants`.** `The Daleks` has been used for the first Dalek television serial, an episode in the second Dalek serial, a non-canon film and multiple other works in different media. The first Dalek serial was also historically called `The Mutants`, a title later used by a Third Doctor story. Resolve each candidate using **Doctor, medium, release/publication, episode/serial context, story content and provenance**, not title alone. Preserve conflicting historical aliases with their specific work identities.

### 6.3 Novelisations under alternate titles

Some television stories were novelised under substantially different titles. Maintain a **small, explicitly verified mapping** from original television story (or relevant portion of a serial) to the novelisation title, rather than relying on fuzzy title similarity. For example, `Mission to the Unknown` also appears within the title of a novelisation covering the first half of *The Daleks' Master Plan*; the exact edition/title and relationship must be checked before acting. Such mappings identify a **derivative adaptation**, not an additional adventure. Preserve the novelisation's bibliographic identity in the audit even if its active timeline beat is removed after approval.

## 7. Handling split stories and duplicate beats

One original story can appear as **several records**, such as scene-, setting-, or continuity-specific entries. Removing bracketed subtitles can therefore produce several matches for one edition.

- Keep **one output row per dataset record**, not one row per title.
- Give related records a shared **match-group ID**.
- Do not assume every matched record is redundant: some entries are intentionally distinct beats within the same adventure.
- Distinguish the **original story**, **adaptation/edition**, and **footnote or scene record** during review.

## 8. Review and cleanup decision

Work in **three stages**: **A. Title resolution** (identify the likely work and documented aliases); **B. Adventure identity** (determine whether two records depict the same underlying adventure, an adaptation or unrelated works); **C. Dataset cleanup** (decide which active beats are useful, redundant or uncertain).

For each candidate group, check:

1. **Identity:** Do the works depict the same underlying adventure, or merely share a title?
2. **Relationship:** Is one a novelisation, audio adaptation, abridgement, special edit, reissue, or other derivative of the other?
3. **Original:** Which work is the original adventure that should remain? An original novel remains even when an audio adaptation of it is excluded; a TV novelisation does not become an original novel because its medium is prose.
4. **Data quality:** Are category/media values accurate, and are apparent duplicates actually split beats?
5. **Evidence:** What publication, broadcast, release, or catalogue information supports the decision?

Distinguish **legitimate multiple beats**, **redundant adaptation records** and **true duplicate beats**. One adventure may need multiple location/time/scene records; it should not gain an additional adventure solely because it was retold in another medium.

Suggested statuses:

- **Confirmed adaptation / alternate edition — remove from active adventure data after approval**, preserving original source, relationship and audit trail (especially TV novelisations).
- **Probable adaptation — verify** before exclusion.
- **Separate story — retain** despite the similar title.
- **Legitimate distinct beat — retain** when it adds a different location, time, scene or continuity role.
- **True duplicate beat — consolidate after approval** with provenance and unique information preserved.
- **Data/metadata issue — investigate** when the match reflects misclassification or split records.
- **Ambiguous title — manual review** where title alone cannot identify the work (especially `The Daleks` / `The Mutants`).

**Never automatically delete all records in a matching group.** The objective is to retain original adventures (including original novels), retain meaningful beats, and remove verified redundant adaptations or true duplicates from **active data only with explicit approval**. Keep an audit/archival copy, stable IDs, alias mapping and relevant metadata; do not silently rewrite source records.

## 9. Recommended audit output

Export a CSV with **one row per record**, including:

| Field | Why it matters |
|---|---|
| `match_group_id` | Connects all records sharing a candidate match. |
| `doctor` | Enforces same-Doctor matching. |
| `title` | Original, unmodified dataset title. |
| `normalized_title` | Comparison key after the applicable rules. |
| `canonical_story_id` | Verified identity of the underlying adventure; blank when unresolved. |
| `title_aliases` | Documented alternative/historical titles tied to a specific work, with sources. |
| `bracket_exception` | Whether the title is one of the legitimate bracketed-title exceptions. |
| `episode_title` / `parent_story_id` | Episode identity and verified parent serial/story where applicable. |
| `adaptation_type` | Original novel, TV novelisation, audio adaptation, special edition, abridgement, etc.; verify independently of category. |
| `original_work_id` | ID of the work being adapted, when verified. |
| `base_title` | Title without a recognised instalment label, when applicable; not a replacement for the original title. |
| `instalment_id` | Normalised part/episode identifier, if established (for example, `part_1`). |
| `candidate_component_titles` | Possible slash-separated titles, if applicable; review leads only. |
| `story_grouping_status` | Confirmed, disputed, unknown or not assessed; do not infer from formatting. |
| `match_rule` | `cross_media`, `special_edition`, `junior`, `multipart_title`, `slash_title`, or multiple rules. |
| `category` | Primary media/category classification used for matching. |
| `v2_media` | More detailed media descriptor, when present. |
| `story_id` | Exact record identifier. |
| `source_file` | Location in the current dataset. |
| `related_story_ids` | Other records in the candidate group. |
| `review_status` | Verified relationship and cleanup decision: retain, remove from active data, consolidate, or investigate. |
| `cleanup_action` | Proposed/approved action; never treat a proposal as authorization. |
| `evidence_or_notes` | Explanation and supporting evidence for the decision. |

## 10. Interpretation of the searches so far

The original cross-category scan identified **359 candidate title groups** spanning **914 individual records**. That is a **candidate count**, not 359 confirmed adaptations. The additional keyword search identified **eight records** containing `Special Edition` or `Junior` that warrant review against their corresponding TV/video or novel records. These are **additional matching methods**, and their results may overlap existing groups; do not add counts together without deduplication.

The multipart and slash-title searches add **candidate-discovery methods**. Their results have not been counted or verified here; do not add them to the earlier totals without deduplication.

**Repository policy:** These rules describe an audit workflow only. No record should be removed, renamed, merged or modified without explicit approval. The existing counts are discovery snapshots, not verified removals.

## 11. Fourth Doctor review refinements (18 December 2026)

### 11.1 Annuals and uncertain media labels

Doctor Who annuals contain **both prose and comic-strip stories**. A `category: novel` or `category: comic` label is not sufficient to determine the original format. When an annual title also appears in a comic/prose record, check the annual's contents, issue or page, creator, plot and source identifiers. The records may represent (a) distinct works with identical titles, (b) an annual story mislabelled as prose or comic, (c) a later republication/adaptation, or (d) duplicated catalogue entries. Do not remove or relabel until verified. Fourth Doctor candidates include *The Sinister Sponge*, *The Sands of Tymus*, *The Space-Hoppers*, *The Time-Lord's Apprentice*, *The Flower-Power Planet* and *The Day of the Dragon*. Check both `category` and `v2.media` and retain conflicting original evidence.

### 11.2 Same-title, same-Doctor, same-medium exception

**A New Life** is two distinct Fourth Doctor short stories with the same title and medium, confirmed by the project owner. Retain both records `P31-0636` and `P31-0636/r145Four`; do not consolidate based on matching titles, media, Doctor, or shared source IDs. More generally, identical metadata is a review trigger, never sufficient proof of identical work. Disambiguate by publication, author, plot, source identifier and original issue.

### 11.3 Direction of adaptation is not fixed by medium

**Retain the original adventure in its original medium**, not whichever medium a matching algorithm prioritises. For *The Pescatons*, the original is the 1976 audio adventure (`AUD-4-PESC`); the subsequent prose *The Pescatons* (`V2-FOURTH-0214`) is a novelisation candidate for exclusion from the active adventure dataset. The publisher independently confirms this direction. Other owner-supplied audio-to-prose leads: *The Paradise of Death*, *The Ghosts of N-Space*, *Slipback*, *Jubilee*, *The Chimes of Midnight*; verify each adaptation relationship before applying a decision. More commonly, original novels may be adapted into audio; investigate those novel/audio pairs with **original novel retained**, **verified adaptation reviewed for exclusion**. Do not confuse an audiobook reading of a novel with an original audio drama.

### 11.4 Fourth Doctor review safeguards

- For a match involving an annual, first resolve **actual source medium**; category differences can be catalogue errors.
- For audio/prose pairs, establish **which production came first and whether the later work retells it**; publication order alone is not proof.
- Check `v2.media`, `v2.beatSource`, `v2.sourceIds`, `event`, `note`, location and plot. Shared `sourceIds` can flag accidental duplication but do not override an owner-confirmed separate-story exception.
- Do not mistake `footnote (scene in another story)` or another non-medium value in `v2.media` for an audio production.
- Keep meaningful location/time beats, and distinguish a different edit or recording from a new adventure.
- Review status labels: **verified original — retain**, **verified adaptation — propose exclude**, **confirmed distinct same-title stories — retain**, **possible catalogue/media issue — investigate**, **possible duplicate beat — investigate**, **legitimate separate beat — retain**.

**No change to the approval rule:** candidate matches and verified classifications do not authorise edits to the live datasets. Preserve all original IDs and provenance, and obtain explicit approval before any removal, merge, relabelling or deployment.