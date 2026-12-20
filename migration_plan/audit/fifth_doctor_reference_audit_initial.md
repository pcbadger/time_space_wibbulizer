# Fifth Doctor — reference-list audit (initial deterministic pass)

**Date:** 18 December 2026  
**Repository:** `pcbadger/time_space_wibbulizer`  
**Branch:** `chas/doctor-timeline-editor`  
**Dataset:** `data/doctor_05.json` (read only)  
**Reference:** `eyespider_complete_adventures.csv` (5,218 rows, 362 Fifth Doctor rows; 326 eligible primary-title rows)

## Results

| Exclusive record-level bucket | Count |
|---|---:|
| Queue A — no exact/normalised same-Doctor primary-title match | 140 |
| Queue B — direct match, independent warnings | 26 |
| Matched ledger — direct match, no warnings from this pass | 354 |
| **Total Fifth Doctor beats** | **520** |

**Caution:** These are preliminary, deterministic title-coverage buckets, **not validated error findings**. This first pass does not yet implement all the full-specification checks: verified aliases, fuzzy candidate suggestions, cross-Doctor reference searches, publication contents verification, source-provenance validation, or complete beat-level QA. No data were changed.

## Selected Queue A cases — investigation leads

| Graph ID | Title | Initial question |
|---|---|---|
| `P31-0793` | The Comet's Tail | Does the reference omit a genuine story? |
| `ANN-84-05` | The Invasion of the Space-Pirates (1984 Annual) | Verify annual contents and Doctor/media. |
| `ANN-83-02` | The Keys of Marinus (1983 Annual) | Is this a separately published annual story, an adaptation or title collision? |
| `ANN-85-03` | The Planet of the Spiders (1985 Annual) | Check Doctor attribution and annual story identity. |
| `SS-5-DMD` | The Dead Men Diaries: Tegan's Tale | Check whether the item is a Doctor adventure or companion-focused prose. |
| `V2-FIFTHD-0031` | The Deadstone Memorial | Verify independent story identity. |
| `V2-FIFTHD-0056` | Doctors Assemble! | Check nature of TV item and Fifth Doctor participation. |
| `QBD-5-03` | The Horned Giants (Quiz Book of Dinosaurs) | Is a quiz-book text a standalone adventure? |
| `QBD-5-04` | The Plated Dinosaurs (Quiz Book of Dinosaurs) | Same issue. |
| `QBD-5-05` | The Sea-Dragons (Quiz Book of Dinosaurs) | Same issue. |
| `QBD-5-02` | The King of the Tyrant Lizards (Quiz Book of Dinosaurs) | Same issue. |
| `QBD-5-06` | The Winged Reptiles (Quiz Book of Dinosaurs) | Same issue. |
| `MD-5-EDA01` | The Eight Doctors (5th Doctor) | Multi-Doctor novel appearance vs independent Fifth Doctor adventure. |
| `V2-FIFTHD-0423` | Whotopia: The Ultimate Guide to the Whoniverse | Reference/guidebook rather than a narrative adventure? |
| `V2-FIFTHD-0398` | The Five Doctors: Special Edition | Alternate edition of existing story? |
| `V2-FIFTHD-0411` | Logopolis (part 4) | Fifth Doctor regeneration scene; may be legitimate beat despite no Fifth Doctor primary-title entry. |
| `V2-FIFTHD-0454` | Dimensions in Time | Genuine special absent from this reference section? |
| `V2-FIFTHD-0491` | The Cyber Files | Verify whether prose title identifies a standalone adventure. |

## Selected Queue B cases — matched titles with independent concerns

| Graph ID | Title | Initial warning |
|---|---|---|
| `YB-95-3TH` | The Immortals (1995 Yearbook) | ID implies Third Doctor; record is in Fifth Doctor file. Verify cross-Doctor identity. |
| `ST-BF-05-8TH` | First Born (Short Trips: Life Science) | ID implies Eighth Doctor; verify Doctor and publication. |
| `MD-2-STDP` through `MD-7-STDP` | The Constant Doctor (individual Doctor annotations) | Six same-title entries with differing Doctor annotations; verify whether legitimate distinct beats of one story. |
| `DEC-3-5TH` | Lonely Days (Decalog 3) | Match exists; confirm anthology contents and short-story medium. |
| `DEC-1-5TH` | Lackaday Express (Decalog 1) | Match exists; confirm anthology contents and short-story medium. |
| `DEC-4-5TH` | The Parliament of Rats (Decalog 4) | Match exists; confirm anthology contents and short-story medium. |
| `SS-5-DEEP` | The Deep (Short Trips: Zodiac) | `category:novel` but `v2.media:Audio`; source/medium verification. |
| `YB-95-5TH` | Blood Invocation (1995 Yearbook) | `category:novel` but `v2.media:Comic`; possible category error. |
| `YB-94-7TH` | Perfect Day (1994 Yearbook) | ID implies Seventh Doctor; verify Fifth Doctor appearance. |
| `SS-4-TCE` | A Town Called Eternity (Short Trips and Sidesteps) | ID implies Fourth Doctor; verify Fifth Doctor attribution. |
| `SS-6-LOS` | Lords of the Storm (Short — The Target Storybook) | ID implies Sixth Doctor; verify identity and medium. |
| `128a` | Terminus (Event One / Big Bang) | Slash occurs inside beat annotation; should not be interpreted as story split. |
| `NOV-5-BAH` | Blood and Hope (Telos Novella #12) | Publication annotation should be verified, but novel is a valid media category. |

## Interpretation cautions

- **A missing reference match does not imply a nonexistent story.** The list is near-complete but not exhaustive, and footnotes/multi-Doctor appearances are deliberately not primary-title matches.
- **A `category:novel` + `v2.media:Short story` mismatch is an indexing inconsistency, not necessarily a false adventure.** The dataset's `novel` bucket can contain short prose.
- **A parenthetical location/scene label is not an anthology warning.** The `Terminus` example demonstrates why slash parsing must follow bracket extraction.
- **Annuals contain prose and comics.** Publication and original medium need evidence, not title similarity alone.
- **The matched ledger is not independently validated.** It means only that title coverage and the warnings implemented in this pass did not reveal a problem.

## Next pass needed for the full specification

1. Retrieve and preserve the complete raw Graph Lord snapshot locally for record-level reproducibility.
2. Perform cross-Doctor diagnostic matching, verified aliases, slash/series-prefix handling and contextual-footnote searches.
3. Distinguish `source` publication claims from beat/location annotations; verify anthology contents before asserting errors.
4. Emit the complete 520-record ledger and both queues in XLSX/JSONL, with candidate references and original provenance.
5. Research suspicious items; submit proposed corrections for The Dude's approval. **No automatic edits.**

**QA:** 140 + 26 + 354 = 520 records accounted for in this initial routing. Full-specification QA and output deliverables remain pending.