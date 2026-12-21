# Identity and scene audit · 21 December 2026 · 13:33 GMT

I followed up [the previous checkpoint](identity_hell_planet_checkpoint.md) and [the initial pairs](identity_taint_freefall.md). I used [bc70e8a](https://github.com/pcbadger/time_space_wibbulizer/tree/bc70e8a61a8bdf2cc0088abe6effb9c7024944c4) for all six built rows and the same revision of docs/eyespider_combined_list. Reproduce the joins by looking up master_story_list_v0.1.0.csv and master_beats_v0.1.0.csv by Doctor and row, then scene_analysis_v1.csv and beat_corrections_v1.csv by beat ID. All six analysis records specify whole story. That describes the scope of the extraction. A scene label can still carry extra information.

## DW-01266 · Dr. Who and the Hell Planet

One newspaper work by Terrance Dicks, Daily Mirror 31 December 1976 p.11. The surveyors encounter the Doctor, run back to their ship, and the Doctor briefly retrieves equipment. He returns to the clearing and watches the ship depart. The final reveal places this continuous encounter on Earth. The closing comparison looks forward about 70 million years. The temporary trip to the equipment supplies no separate Vortex setting. [Primary transcription, paragraphs from the first dinosaur attack through the closing reveal](https://www.cuttingsarchive.org/index.php/Dr._Who_and_the_Hell_Planet). Both public wiki URLs failed to load. Fandom revision 3706364 is recorded in the second row, available here as metadata only.

| Source row and IDs | Before | Evidence and proposal |
|---|---|---|
| Fourth #200 V2-FOURTH-0200 BT-002048 | 2751, Vortex proxy | Eyespider Daily Mirror #147. Work identity high. Stored date and location low. Use as an alias candidate, subject to owner review. |
| Fourth #416 V2-FOURTH-0416 BT-002049 | −8420, prehistoric Earth | Biography title. Work identity high. Stored date low, planet high. Prefer this row for display if consolidated because it carries the Earth provenance. |

Both are generated rows with empty source ID arrays. One record for the encounter is favoured over two visits, medium pending owner mapping. For each, proposed Earth high, exact site unknown, relative interval high, approximate prehistoric period medium, exact year unknown. Personal order and individual cast/roles unknown. A distinct primary scene locator would reopen the alias question. [Regression](check_hell_planet.py) failed on both legacy years and the first location proxy in the extracted build. A pass after replacement still requires checking the new values.

## DW-01552 · The Free-Fall Warriors

Fourth #573 COM-4-DWM14 BT-002383 (CM01-0160 and existing JSON, 2978, asteroid armada) and #752 V2-FOURTH-0752 BT-002384 (generated, 2724, Vortex proxy) identify the same Parkhouse/Gibbons comic, high for both. The issue index places the first instalment in Doctor Who Monthly 56 pp.5–12, September 1981, and the second in 57, October. US #12 pp.9–24 is a reprint. Count one work. [NESFA, Parkhouse entry](https://data.nesfa.org/Recursion/recursive_graphics.htm).

The festival opening is medium at story level. Spaceflight follows, but panel assignments and exact locations remain unknown for each row. Date unknown for #573 and low for #752. Existing locations unknown and low respectively. Personal order and individual roles unknown for both. Hold separate scene assignments until the opening, departure and battle panels can be checked. [Review](https://tardis.guide/reviews/story-doctor-who-and-the-free-fall-warriors/MrColdStream/).

## DW-02998 · The Taint

Eighth #65 V2-EIGHTH-0065 BT-004064 is a generated Eyespider BBC novel entry. #115 EDA-20 BT-004065 carries the Fitz joining label from the earlier title and P31-1453. Both identify Michael Collier's February 1999 novel, ISBN 0-563-55568-8, high for the shared work. The series listing places it between The Face-Eater and Demontage, matching the first row's interpolation neighbours. [Bibliography](https://www.timelash.com/tardis/list.php?bbc8doc=).

| Beat | Date | Place | Order and role |
|---|---|---|---|
| BT-004064 | 1974 low interpolation. 1963 medium for main action | Vortex low proxy. London area medium for main action | Exact personal slot unknown. Cast unassessed. |
| BT-004065 | 1963 medium, decimal .6 low | Greater London medium for story, boarding site unknown | Fitz joins during the novel medium. Exact boarding point and other roles unknown. |

One novel family. [Roley setting and nineteenth book](https://doctorwhoworlduk.com/taint), [1963 arrival](https://www.clivebanks.co.uk/Taint.htm), [Fitz profile, PDF pp.212–213](https://www.candy-jar.co.uk/books/files/Companions_Free_Download_Advent.pdf#page=212). Hold consolidation pending chapter check. Publication position differs from the EDA-20 label. Treat stable suffixes as identifiers. The EDA-18 and EDA-19 rows also point to later publications, The Banquo Legacy (June 2000) and The Taking of Planet 5 (October 1999). Check the intended meaning of the era labels before changing any display text.

## Checkpoint

Three work families, six rows. No numeric likelihoods because the paired rows reuse evidence. I checked public sources and repository provenance. Comic panels, full novel and private sources remain uninspected. For the comic and novel I used the linked sources above without consulting either wiki directly. Before and after, all production values and stable IDs are preserved. Only this ledger and the research check were added. Next batch — investigate unresolved work identities elsewhere in the catalogue. Owner guidance on 21 December 2026 limits Eighth Doctor work to light chronology checks given Time War complications. Defer the EDA numbering audit and personal-order reconstruction. Continue identity checks and directly evidenced scene dates and locations. Reopen these pairs on new evidence or owner direction. Daily summary pending.
