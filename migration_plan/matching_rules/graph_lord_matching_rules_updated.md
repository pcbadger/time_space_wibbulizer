# Graph Lord — Adaptation Matching Rules

## Purpose

Identify records that represent **adaptations, retellings, alternate edits, or editions of an existing story**, rather than independent Doctor Who adventures. The matching process produces **candidates for review**, not automatic deletions.

## Scope

- Search the **current, non-archived datasets only**. Ignore archived versions and historical snapshots.
- Compare records assigned to the **same Doctor**. Do not automatically merge stories across different Doctors, even when their titles match.
- Retain each record's original title, story ID, category/media, Doctor, and source file so matches can be traced back to the dataset.
- Do not change or remove repository records without approval.

## 1. Standard title normalisation

Before comparing titles:

1. **Remove an opening `Doctor Who and`** (case-insensitive). For example, `Doctor Who and the Daleks` becomes `the Daleks`.
2. **Remove bracketed material**, including text in parentheses `(...)` or square brackets `[...]`. For example, `The Five Doctors (Death Zone)` becomes `The Five Doctors`.
3. **Normalise punctuation and spacing** for comparison: ignore case, treat punctuation as separators, collapse repeated spaces, and trim whitespace.
4. Compare the resulting titles **within the same Doctor**.

This helps find matches between a TV story and its novelisation, or between another original story and a later adaptation. Preserve the unmodified titles in the output; normalisation is only for matching.

## 2. Cross-media matching

Flag a group when records for the **same Doctor** have the **same normalised title** but **different media categories** (for example, `tv` versus `novel`, or `novel` versus `audio`).

Use the dataset's primary **category** for the initial cross-media test. Record the more detailed `v2.media` value separately, because it can contain descriptions such as `footnote (scene in another story)` rather than a clean medium label.

**Examples:**

- `The Daleks` (TV) ↔ `Doctor Who and the Daleks` (novelisation).
- `Nightshade` (novel) ↔ `Nightshade` (audio adaptation).

**Important:** A matching title across media is **not proof** of adaptation. It may be a coincidental title, a classification inconsistency, a recording, or a genuinely separate story. Investigate the works' relationship before recommending exclusion.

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

The intended target for this rule is the **novel**, even if the same title also appears as a television story.

## 5. Multipart titles and slash-separated titles (candidate searches)

These are **additional candidate-discovery rules**, not evidence that two records are adaptations or that multiple episodes form one agreed story. Run them against the current, non-archived datasets, comparing within the same Doctor as above. Preserve the original title and one row per record.

### 5.1 Multipart titles: `Part One` and `Part 1`

- Identify titles containing **`Part` as a whole word** (case-insensitive). A title such as `Till Death Us Do Part` may be a false positive; do not interpret every occurrence as an instalment.
- For **matching**, treat equivalent written and numeric instalment numbers as the same: `Part One` = `Part 1`, `Part Two` = `Part 2`, `Part Three` = `Part 3`, and so forth where the number can be interpreted reliably. Ignore case and punctuation differences such as `: Part One`, `part 1`, or `(Part 1)` when identifying an instalment.
- **Keep the instalment number in the comparison key.** `Faithful Friends: Part One` can match `Faithful Friends part 1`, but **must not** automatically match `Faithful Friends part 3`. Do not strip `Part 1` or `Part One` as if it were merely a bracketed setting note.
- Apply the normal bracket-removal rule to **scene/setting annotations**, but recognise a bracketed instalment label such as `(Part 1)` **before** removing brackets, so its instalment identity is not lost.
- Record both the normalised **base title** and the **instalment identifier** where one can be identified. A potential adaptation of an individual instalment is a different question from whether its instalments belong to one larger story.

### 5.2 Slash-separated titles: `/`

- **Remove parenthetical and square-bracketed annotations first**, then search the remaining title text for `/`. A slash that occurs only inside an annotation is **not** a slash-separated story title.
- Examples: `The Day of the Doctor (TARDIS / Gallifrey Orbit)` becomes `The Day of the Doctor` and **does not qualify**; `Terminus (Event One / Big Bang)` becomes `Terminus` and **does not qualify**; `The Empty Child / The Doctor Dances` **does qualify**.
- Treat a qualifying slash as a **review lead**, not proof of two stories. It may separate individual episodes, paired works, alternative titles or something else. Retain the full original title and any candidate component titles for review; **do not automatically split, merge, exclude or rename** records.
- Keep the slash-detection step separate from the ordinary punctuation-normalised comparison key: converting punctuation to spaces too early would hide the slash being investigated.

### 5.3 Episodes versus overarching story groupings

Modern Doctor Who may use individual episode titles without an agreed overarching story title or even an agreed number of stories. For example, whether `Utopia`, `The Sound of Drums` and `Last of the Time Lords` are one three-part story or two smaller stories is disputed. **Do not impose a grouping from title formatting alone.**

Record **instalment identity** (the specific part or episode) separately from **story grouping** (a proposed larger narrative and whether that grouping is confirmed, disputed or unknown). A grouping hypothesis must not overwrite episode titles or trigger an automatic adaptation/exclusion decision.

## 6. Handling split stories and duplicate beats

One original story can appear as **several records**, such as scene-, setting-, or continuity-specific entries. Removing bracketed subtitles can therefore produce several matches for one edition.

- Keep **one output row per dataset record**, not one row per title.
- Give related records a shared **match-group ID**.
- Do not assume every matched record is redundant: some entries are intentionally distinct beats within the same adventure.
- Distinguish the **original story**, **adaptation/edition**, and **footnote or scene record** during review.

## 7. Review and exclusion decision

For each candidate group, check:

1. **Identity:** Do the works depict the same underlying adventure, or merely share a title?
2. **Relationship:** Is one a novelisation, audio adaptation, abridgement, special edit, reissue, or other derivative of the other?
3. **Original:** Which record represents the original adventure that should remain?
4. **Data quality:** Are category/media values accurate, and are apparent duplicates actually split beats?
5. **Evidence:** What publication, broadcast, release, or catalogue information supports the decision?

Suggested statuses:

- **Confirmed adaptation / alternate edition — exclude** from the separate-story dataset.
- **Probable adaptation — verify** before exclusion.
- **Separate story — retain** despite the similar title.
- **Data/metadata issue — investigate** when the match reflects misclassification or split records.

**Never automatically delete all records in a matching group.** The objective is to retain the original adventure and identify derivative records that should not count as separate stories.

## 8. Recommended audit output

Export a CSV with **one row per record**, including:

| Field | Why it matters |
|---|---|
| `match_group_id` | Connects all records sharing a candidate match. |
| `doctor` | Enforces same-Doctor matching. |
| `title` | Original, unmodified dataset title. |
| `normalized_title` | Comparison key after the applicable rules. |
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
| `review_status` | Whether adaptation status is verified. |
| `evidence_or_notes` | Explanation and supporting evidence for the decision. |

## 9. Interpretation of the searches so far

The original cross-category scan identified **359 candidate title groups** spanning **914 individual records**. That is a **candidate count**, not 359 confirmed adaptations. The additional keyword search identified **eight records** containing `Special Edition` or `Junior` that warrant review against their corresponding TV/video or novel records. These are **additional matching methods**, and their results may overlap existing groups; do not add counts together without deduplication.

The multipart and slash-title searches add **candidate-discovery methods**. Their results have not been counted or verified here; do not add them to the earlier totals without deduplication.

**Repository policy:** These rules describe an audit workflow only. No record should be removed or modified without explicit approval.