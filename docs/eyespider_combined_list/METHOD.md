# Master story list v0.1.0: eyespider + our data

> **Status: frozen at v0.1.0 (The Dude, 13 Dec 2026, 19:39).** This list is the v0.1.0 master story list. Until v1.0.0 no story is added, removed or retitled. Anything found (a missing story, a wrong title) is logged for v1.0.0 and the list is left unchanged. Filling in beats for stories already on the list is not a change to the list.

File: `master_story_list_v0.1.0.csv` (7,033 rows, one per Doctor, title and media). Built 13 Dec 2026 by Clive under The Dude's rulings. Review requested from Chas.

## What it is

One list holding every story eyespider's Complete Adventures table lists, together with every story in our own data (the appearances list, `data/*.json` beats and the first-pass CSVs). Each row says which side has it.

| status | rows | meaning |
|---|---|---|
| both | 4,439 | both lists have this Doctor + title + media |
| mine only | 1,943 | only our data has it (fine: eyespider can be missing things) |
| eyespider only | 630 | only eyespider has it; `needs_new_beat` = yes (not yet in our JSON or first pass) |

In total 682 rows are marked `needs_new_beat`: the 635 eyespider-only rows plus 47 footnote-scene rows that exist only in the appearances list. The two groups overlap: 87 of the 635 eyespider-only rows are themselves footnote scenes. So of the 352 footnote-scene rows, 134 need a new beat (87 eyespider-only plus the 47 appearances-only), and 218 are already matched to an existing record.
| both (media differs) | 16 | same story, different media label; media follows eyespider unless eyespider says "other" |

A story that exists in only one list is not an error; it only means one list is missing data.

## Method, in order

1. **eyespider table to CSV.** The eyespider HTML was converted to one row per Doctor/story (about 5,100 rows), with source section recorded (TV, Novels, Comic strips, Short stories, Audio, Interactive, Live, Additional video, Oddities).
2. **Footnote rows.** Rows under "Unseen adventures and other footnotes" take the title of the story they link to. 98 duplicates (the Doctor already has a main row) and rows with no link were removed (`eyespider_footnote_rows_removed_v1.csv`); 30 no-link rows listed in `eyespider_footnote_rows_no_link.csv`; rows with several links were ignored. Each remaining footnote row (a scene inside another story, 347 rows) becomes a beat of its own (The Dude, 19:16 on 13 Dec). They keep the media label "footnote (scene in another story)" and the note "scene inside another story".
3. **Matching.** Titles are compared by a normalised key (ASCII, lower case, `&` as "and", brackets removed, punctuation removed, leading the/a/an dropped). Multi-part titles ("A / B / C") match on every part. Media are compared by class (TV, prose, audio, comic, game, live, other), so "Novel", "Short story" and "Prose" count as the same class.
4. **Doctor conflicts.** Where the same title and media sit under different Doctors in the two lists, The Dude's rulings decide (see below). About half were settled by earlier rulings (`ruling_on_file`); the rest by applying the same patterns.
5. **Spin-off and variant labels.** Spin-off sections keep their label in the doctor column (Bernice Summerfield, Torchwood, Sarah Jane Smith, UNIT, Gallifrey, Companions' adventures, Rose Tyler, Memory Tardis). Apocryphal rows are labelled "apocrypha". Variant Doctor labels (Valeyard, Curator, Alt-9th to Alt-13th, Shalka, Unbound and eyespider's variant sections) are left as they are and parked for later.
6. **Untitled rows.** The 21 rows with no title were given one (`untitled_working_titles_v3.csv`, `title_basis` column). The 8 Tales of the TARDIS short stories have official titles from the Tardis wiki page. The 6 Tales of the TARDIS video segments are titled "Tales of the TARDIS: <serial recalled>" from the wiki episode list. The 7 footnote rows with several links get working titles from eyespider's note; every footnote row that links to two stories (War Doctor 59 and six others) is split into one row per linked story (The Dude, 19:23 and 19:24). The two Eighth Doctor poker rows stay one row each, hosted by 100 Days of the Doctor, with Remain in Light and Memory Lane recorded as placement notes (The Dude, 19:27). All working titles are marked as proposed by Clive, not official.
7. **Last 23 rows.** The Dude answered the final 23 conflict rows (19:05, 13 Dec); results are in `applied_ruling`.

## Rulings used

- Story text takes precedence.
- Novel (ours) vs TV (eyespider): TV is correct. Media: go with eyespider unless "other". Blank means the non-blank.
- Both lists filled with different numbers of Doctors: fewest Doctors, unless the story is multi-Doctor by its text.
- Duplicate-title test: search each Doctor's appearances list for title + media, then title alone; one match = valid, both = two stories with the same title.
- TV Comic, TV Action and Countdown: one Doctor only, the earliest (later Doctors are reprints).
- Regeneration stories (Logopolis part 4, Planet of the Spiders episode 6, The Tenth Planet episode 4, The End of Time, Seven Keys to Doomsday and similar): both Doctors valid, separate beats.
- Novelisations and other media versions are adaptations: they are not wrong or duplicate rows and are linked to the source story (`adaptation_of`, 98 rows).
- Imposters, manifestations, retro-regenerations and memory are not multi-Doctor.
- A footnote "Appearance" row counts as eyespider listing that Doctor; a flashback-only one does not.
- Scream of the Shalka and The Feast of the Stone are Shalka Doctor stories, not Eighth Doctor.

## Multi-Doctor stories

Every row has exactly one Doctor (or label). A story that appears under two or more Doctors in the list is labelled `multi_doctor_story` = yes, with `story_doctors` listing every Doctor and `multi_doctor_type` filled where a type was recorded earlier (direct encounters, separate narratives, regeneration and so on). Stories are matched on normalised title and media class, for the Doctors First to Fifteenth, War and Fugitive only. 953 rows carry the label. Where the rows for one title list different publications (67 rows), `multi_doctor_check` warns that they may be separate stories sharing a title. Rows for spin-off and variant labels are not labelled.

## Order (quick pass)

Rows are ordered by group (the Doctors in order, War Doctor after the Eighth, Fugitive Doctor after the Fifteenth; then spin-offs; then variant Doctors, to be revisited; then apocrypha), then by position within the group. The method is in the build guide, section 7.52 "Quick pass ordering". Columns added: `order_group`, `order_position`, `order_basis`, `order_tags`. No row was added, removed or retitled. Result: 5,090 rows take eyespider's own sequence; 493 rows sit beside an eyespider row for the same Doctor and title; 510 are placed by the Doctor's biography page; 386 by release order from the appearances page (933 rows in all carry `placeholder-chronology`); 65 by the same range and 467 by the same media as a placed story; 15 are alphabetical; 5 are placed explicitly. Explicit placements (The Dude): the TV movie is the Seventh Doctor's last story and the Eighth Doctor's first; Twice Upon a Time (TV episode as the very last entry, with its novelisation just before it) is the last story of the First Doctor's run, because his last scene is a reprise of his regeneration. A pinned row is not used as a bearing for other stories in the relative-bearing and release-order steps: a row pinned to the very end drags every story that takes it as a bearing to the end as well. The TV movie's title is such an edge case that failing to match it easily is not a precedent for the method (The Dude, 20:29).

The Cadet sweet cigarette cards are one item under three rows: eyespider's Oddities row "Dr Who and the Daleks" and our rows "Cards 1-25" and "Cards 26-50". The media for all three is Comic (The Dude, 20:41), they are linked by a note, and they sit together in the First Doctor's order.

## Beats, locations and dates (quick pass)

`master_beats_v0.1.0.csv` has one staged beat for each of the 7,033 rows, in master order. It is a staged file: nothing was written to `data/*.json`. 2,068 rows take an existing JSON beat, 3,099 a first-pass row, and 1,866 are new beats. The method is in the build guide, section 7.53.

A beat with no location, or no date, searches existing beats in this order: Doctor + title + media, Doctor + title, title + media, title. Existing beats are the JSON beats and the first-pass rows whose location or date has a real basis; first-pass graphical placeholders and lead-only locations are not used as donors. If nothing matches, the value is interpolated or inferred and labelled as such. The `location_status` and `date_status` columns say which: existing, existing (lead only), matched (with the match level), interpolated, inferred, or placeholder.

- Locations: 2,834 existing, 489 lead only, 695 matched, 3,015 inferred. An inferred location is the graphical placeholder (the Doctor's median y), labelled as such.
- Dates: 2,533 existing, 743 matched, 3,442 interpolated between the nearest dated beats on either side in the master order, 257 inferred from the nearest dated beat on one side, and 58 placeholders.
- The 58 placeholders had no date to interpolate (variant groups with no dated beat), so The Dude set them (20:47). The Infinity Doctors is a Gallifrey-based story far in the future, medium confidence, and takes 5300 (borrowed from the existing far-future Gallifrey beat). The five Peter Cushing stories take their release year (1965, 1966, 1996, 2000, 2022). The ten Rose Tyler audios take 2008. Where a title gives a clue the clue is used (The Dude, 20:50): the four Blood and Steel beats take 1935 (1930s Berlin), Sustainable Energy takes 2040 (Short Trips: 2040), and the three Doctor of War: Genesis beats take 1975 (just after Genesis of the Daleks). The other 34 take 2111. All are labelled `placeholder` and none is a story date.
- Removed JSON beats: 28 staged rows came from first-pass rows whose IDs are beats removed from the JSON (for example NEW-1-082, Divided Loyalties, removed from the First Doctor and kept for the Fifth). The removed ID is not carried as a source of the staged beat; the row is a new staged beat, its `notes` name the removed ID and ruling, and it needs disposition reconciliation and scene evidence before promotion (Chas, round 54).
- Every borrowed or interpolated value names its donor or basis in `location_source` and `date_source`, and an interpolated year says in `yearLabel` that it is not a story date; it cannot support a narrative date.
- 254 rows carry a low-confidence note: the match came from another Doctor's beat of a multi-Doctor story, which often sits at a different place and time (for example Prisoners of Time).
- Interpolated years follow the master order, which is not strictly chronological (933 rows are `placeholder-chronology`), so an interpolated year can be far from the real date.

## Linking old JSON beats to rows (13 Dec 2026, 21:45)

The first link between old JSON beats and rows missed 169 beats (mostly short stories, comics, annuals, Decalog and the Sarah Jane spin-offs), because it needed the Doctor, the title and a media class to agree and the old data uses coarse categories (legacy `short` is a screen mini episode, `novel` is any prose). A second link matched on Doctor group plus title (the bracket text breaks ties), accepting any media the old category allows. 52 beats were linked to their rows (51 rows; `first_pass_ids` and `in_json` updated, no row added, removed or retitled). The other 117 are in `carried_beats_without_master_row_v4.csv` with a reason: 89 whose title is only on rows of other Doctors or groups (possible wrong-Doctor or duplicate-title cases, needing a ruling, for example The Duke of Dominoes, Decalog 1), 21 with the same Doctor and title but a different kind of media, and 7 with no row of that title (for example The Gift (Decalog 1), K9). They stay in the version 2 JSONs as carried beats until ruled on. The old spin-off file (`spinoffs.json`) is now read as well, so spin-off beats link to their rows. The staged beats and the version 2 files were rebuilt.

## Researched overrides (13 Dec 2026, 22:12)

`location_date_overrides_v1.csv` holds location and date values taken from pages The Dude supplied (four Tardis Fandom pages: The Dark Planet, Secret of the Tower, The Sands of Tymus, The Genuine Article). They are applied last in the staged-beat build and labelled `researched: one wiki page`. Where the page gives a UK setting but no coordinates, `y` is the median of existing London beats (1.45) and the row says so.

## Columns

`doctor, title, media, status, conflicts, eyespider_source, eyespider_publication, eyespider_seq, in_appearances_list, in_json, in_first_pass, first_pass_ids, my_titles, my_media, notes, ruling_on_file, applied_ruling, needs_new_beat, adaptation_of`

## What is not settled (please review)

- 30 repeated footnote rows (the same footnote text repeated for several Doctors).
- The 7 working titles for the several-link footnote rows, and the wiki-based titles for the 6 Tales of the TARDIS video segments, need a read by someone else.
- 15 rows with the same Doctor, title and media (mostly First Doctor episodes and annuals).
- Variant and non-standard Doctor labels (about 100 rows) and the apocrypha rows.
- 677 `needs_new_beat` rows have not been added to the JSON or first-pass CSVs.
- "Fewest Doctors" removals in multi-Doctor stories were applied without re-reading the stories (for example The Categorical Imperative, The Constant Doctor).
- Mini-episodes (Night of the Doctor, Death is the Only Answer, Music of the Spheres) sit under JSON category "short".

## Removed JSON beats

`removed_json_beats_provenance_v1.csv` lists the 34 beats deleted from `data/*.json` (commit `cc89a60`). For each: beat id, file, title, the ruling and outcome, the Doctor(s) after the ruling, the eyespider Doctor(s), who ruled and when, a source or link, and the full original beat as JSON so it can be restored.

## Other files here

`combined_removed_v1.csv`, `combined_removed_v2.csv` (rows removed and why), `doctor_appearances_all_v4.csv` and its `_changes.csv` (appearances list copy after the rulings; original untouched). Scripts are in `exchanges/all_doctors_first_pass/eyespider/scripts/`.

## Data changes in this branch

`data/*.json`: 34 beats deleted under The Dude's rulings (29 on 13 Dec 18:08, five at 19:08), no additions. `cast_list.csv` and the frozen First Doctor candidate are untouched.

## Rulings on carried beats (13 Dec, 22:26)

- **K9 and Company.** The show is "K9 and Company" and its single episode is "A Girl's Best Friend", so sources mix the two titles up. The old beat `SPIN-K9CO-01` ("K9 and Company: A Girl's Best Friend") is linked to the Sarah Jane Smith row "A Girl's Best Friend" and is that row's beat. My earlier match only compared the full old title, not the part after the colon.
- **Doctor Who: The Daleks (1985 Board Game).** Dropped from the version 2 files: a Doctorless board game, with no Doctor or companion in it (The Dude). Logged in `dropped_old_beats_v1.csv`; the old file stays in `data/archive_v1/`.
- **Australian K9 series (2009-10, set in 2050).** No row on the master list under any of its 26 episode titles. The four old beats stay carried and are logged for v1.0.0. Two of them are bundles of episodes, not stories.
- **The Mark of Mandragora.** The three Tardis Fandom pages (Darkness, Falling; Distractions; The Mark of Mandragora) show a Seventh Doctor and Ace comic published by Marvel in Doctor Who Magazine 167 to 172, Nov 1990 to Mar 1991. Darkness, Falling and The Mark of Mandragora are set in London in 1999; Distractions is set in the Doctor's TARDIS. They are one master row now and could be counted as three stories (logged for v1.0.0, no split under the freeze). The row's three old beats stay: Darkness, Falling (was Eclipse Colony World, ~3856) and The Mark of Mandragora (was England, 1990) now carry London 1999, labelled researched; Distractions is unchanged. The old Second Doctor beat `COM-2-DH` ("The Mark of Mandragora (Dark Horse)", Renaissance Italy, ~1495) is dropped: it matches no real story and looks mixed up with The Masque of Mandragora. Logged in `dropped_old_beats_v1.csv`.

## Freeze override, 13 Dec 22:41 (The Dude)

The Dude was given executive permission to override the v0.1.0 freeze for these changes only:
- **Fifth Doctor "The Secret of the Tower (1984 Annual)" removed** (row #190). It is not on the 1984 Annual contents page; the story is the Third Doctor comic. Its two old beats (`ANN-84-03`, `COM-5-ANN84A`) are dropped. Logged in `dropped_old_beats_v1.csv`.
- **Australian K9 series: 26 rows added** (new group "K9 (Australian series)", one row and one beat per episode, from the K9 (TV series) Wikipedia page). The four old K9 beats are dropped. Each new beat is London, 2050 (y 1.46 follows the old K9 beats and is not a measured value). The year runs 2050.03 to 2050.78 only so the 26 points do not sit on top of each other; the order within the year is by episode number, not a story date. No other detail yet. The Cambridge Spy also sends Jorjie to 23 November 1963 (noted, not plotted).
- **19 leftover beats folded into their rows** (same Doctor and title, different media; the master row is the accurate one): The Dream-Masters, The Dark Planet, The Sinister Sponge, The Sands of Tymus, The Orb, The Death-Dealer, The Weapon, The Day of the Dragon, The Deep, Blood Invocation, The Real Hereward, The Man Who Wasn't There, The Lodger, The Genuine Article, The Weeping Angels of Mons, The Runaway Train, Claws of the Macra, A Fairytale Life and The Lost Flame.
- **The 89 old beats whose title is on rows of other Doctors (ruled by The Dude, 22:05 "the new info takes precedence", applied 23:02):** 83 are folded into the single matching row on the other Doctor (matched by title, then media and bracket text; footnote rows are ignored when another row exists). The beat moves to that row's file and takes that row's Doctor label; its place and year are kept as they were. `other_doctor_folds_v1.csv` lists each one with its target row. Some may be different stories that share a title (for example The Iceberg, Planet of the Elves, The Constant Doctor, which has five old beats on one row); the ruling was that the master row is accurate. 6 stay carried because no single row matched: The Gift (Decalog 1), Christmas Every Day, Categorical Imperative, The Return of the Daleks (1977 Annual), The Redacted and The Lonely Assassins.
- Master list is now 7,058 rows (7,033 less 1, plus 26). The version 2 files hold 7,596 beats.

## ID maps and audits (13 Dec, for Chas's merge checks)

- `id_map_v1_to_v2.csv`: every one of the 2,534 old beats (2,527 distinct IDs; 7 IDs appear in two old files) mapped to the version 2 beat or beats that use it, saying which output keeps the original ID and which are suffixed copies, or that it was dropped (8). No old ID is unaccounted for.
- `id_map_first_v2_to_current.csv`: every beat ID in the first version 2 build (78b7011, 7,644 beats) mapped to its current status: 7,570 kept under the same ID, 66 replaced by another beat of the same master row or source (folded beats, new links), 8 dropped.
- `carried_beat_changes_v1.csv`: the carried beats (538) that differ from their old beat. Only the listed ones changed in any field other than the added `v2`, `locationConfidence` and `dateConfidence`.
- `v2.newBeat` in a beat records the flag the master row had (`needs_new_beat`); it is the original demand, not the current status. `v2.beatSource` is the current status.
- Rollback baseline: production `main` at `256855d` (its `data/` stays untouched until the merge); `data/archive_v1/` is a snapshot of the already edited branch, not of main.
- Year proxies: where only a decade is sourced (The Dark Planet, Secret of the Tower) the numeric year is the publication year, labelled as a plotting proxy. Distractions keeps 1990.06 from the old beat, labelled an unverified plotting proxy. London y values of 1.45 are a median, not a measurement.

## Foes added (13 Dec 22:51, The Dude)

`foes_additions_v1.csv` lists 20 beats that now carry a `foes` value (the Master in The Deadly Assassin, The King's Demons, The Mark of the Rani (with the Rani), Survival, the TV Movie, Utopia, Deep Water and The Power of the Doctor; Davros in Destination: Skaro; the Rani in The Reality War; the Dalek Emperor in The Parting of the Ways and the Great Intelligence in The Snowmen, 13 Dec 22:55). The prose novelisations of the same story are tagged as well. For stories split across several beats, only the beats where the character is with the Doctor are tagged, judged from plot summaries; the rest are left blank, meaning unknown. `build_v2.py` applies the file, so a rebuild keeps them. The app only showed friends and foes for beats with a `plotScope`; `index.html` now also shows them when a beat has friends or foes.

## Relationship column pilot (13 Dec 22:55, after Chas's proposal)

- The Tomb of the Cybermen (Tales of Terror, `SS-2-TOTC`) is no longer folded into the TV row (Second Doctor #62): a prose story and the TV story are different works, and no adaptation evidence was recorded. It is a carried beat again, with no row of its own, pending a ruling. So 19 beats are folded, not 20.
- `id_map_first_v2_to_current.csv` has a new `relationship (pilot)` column for the 66 replaced IDs: same beat (1, K9 and Company), owner-approved grouping (13), or unresolved (52: linked by Doctor group and title only, scene identity not checked). Only the first two count as safe for references. The Dream-Masters pair (`ANN-68-02` with `COM-2-TVC05`) is under owner-approved grouping because The Dude ruled the story is prose; the old TV Comic label is contradicted, but that is an owner call, not independent evidence.

`docs/cast_list.csv` (The Dude, 13 Dec 22:55 and 23:00): added The Dalek Emperor and The Great Intelligence as recurring adversaries (no dataset branch yet). Species entries (Daleks, Cybermen, Silurians, Sontarans, Weeping Angels) were added and then removed at once: the lines track individuals, so a species does not belong in the cast list. The Dude wants to do something with them later.

**Tales of Terror (The Dude, 23:00).** The Tardis Fandom page lists twelve stories (Murder in the Dark, Something at the Door, The Monster in the Woods, Toil and Trouble, Mark of the Medusa, Trick or Treat, The Living Image, Organism 96, The Patchwork Pierrot, Blood Will Out, The Mist of Sorrow, Baby Sleepy Face). The Tomb of the Cybermen is not one of them; The Dude had confused it. Six old beats carry a "(Tales of Terror)" label that matches none of the twelve: `SS-2-TOTC` (The Tomb of the Cybermen), `SS-3-DVN` (The Day of the Vashta Nerada), `SS-4-TOT` (The Body Snatchers), `SS-5-BOS` (The Black Orchid's Shadow), `SS-6-HOV` (The Haunting of Varos), `SS-7-COFT` (The Curse of Fenric's Tomb). `SS-2-TOTC` has the same place and year as the TV story (Telos, ~2500) and looks like a mislabelled duplicate of it. Four of the others have "mine only" master rows (Third, Fifth, Sixth and Seventh Doctor) that look like ghost rows. Nothing is changed for these yet; logged for The Dude's ruling and for v1.0.0.
- Master list 7,058 rows; the version 2 files now hold 7,548 beats (7,058 rows plus 490 carried). The Tomb of the Cybermen (Tales of Terror) beat `SS-2-TOTC` stays carried pending a ruling (see the Tales of Terror note).

## The five stories called "The Gift" (The Dude, 13 Dec 23:06)

The Tardis Fandom disambiguation page lists five: a Doctor Who Magazine comic (Sixth Doctor row, DWM 123-126, 1987), a Short Trips: The History of Christmas short story (First Doctor row, with Susan and the Brigadier), a Sarah Jane Adventures TV story (2009), the third story of Doom Coalition 2 (Eighth Doctor row) and a Twelve Doctors of Christmas short story (Eleventh Doctor row). All five are on the master list. None is a Second or Seventh Doctor story or in Decalog 1, so the old beat `DEC-1-2ND` ("The Gift (Decalog 1)") is dropped. The First and Eleventh Doctor rows were flagged as one multi-Doctor story; that flag is cleared, because they are separate stories that share a title. The Eighth Doctor beat had borrowed the First Doctor story's place and year (1990, a lake near the Brigadier's home); it is now San Francisco, 1906 (Doom Coalition 2.3). The Eleventh Doctor beat had also borrowed 1990; it now carries 2016 as a labelled plotting proxy (publication year), with its place (Lengos Four) unchanged. `SS-2-TOTC` (Tomb of the Cybermen, Tales of Terror) is dropped as a duplicate of the TV story. Lesson: a date or place matched by title alone across Doctors can come from a different story with the same title; these matches are already marked low confidence, and other same-title pairs should be checked the same way.


## Five remaining leftovers (The Dude, 13 Dec 23:11)

Searched Christmas Every Day, Categorical Imperative, The Return of the Daleks (1977 Annual), The Redacted and The Lonely Assassins.
- Categorical Imperative (Second Doctor, old beat `MD-2-STREP`) dropped: the Second Doctor is not in the story (7th story of Short Trips: Monsters, 2004); rows for the seven Doctors in it already exist.
- The Return of the Daleks (1977 Annual, old beat `ANN-77-01`) dropped: not in the 1977 Annual's 13 contents items (OCR contents list).
- The Redacted (old beat `SPIN-ANTH-12AW-R`) folded into Thirteenth Doctor #174 (Redacted, BBC Sounds audio).
- Still carried, awaiting a ruling: Christmas Every Day (`SS-2-CED`) and The Lonely Assassins (`SPIN-GAME-TLA`; mine-only rows Tenth #454 and Thirteenth #80).
- Logged for v1.0.0: Third Doctor #227 "The Return of the Daleks (TV Comic)" may be a Fourth Doctor story (TV Comic 1215-1222, Fourth Doctor and Sarah Jane).

## Three stories called Return of the Daleks (The Dude, 13 Dec 23:21)

The Dude supplied the three Tardis pages and ruled the 1977 Annual one a ghost.
- TV Comic, Fourth Doctor and Sarah Jane Smith, TVC 1215-1222 (Mar-May 1975): the row that sat on the Third Doctor (#227, "mine only") moved to Fourth Doctor #773, "Return of the Daleks (TV Comic)". Old Third Doctor beat `COM-3-TVC13` (1971, TVC 1012-1015) dropped; base is old beat `COM-4-TVC02` with its old unsourced location and year, labelled unverified. The wrong "also in eyespider under Seventh Doctor" tag is gone with the move.
- Doctor Who Weekly 1-4 (11 Oct-1 Nov 1979), Steve Moore, Fourth Doctor tells a tale of Anhaut: new row Fourth Doctor #774, "The Return of the Daleks (Doctor Who Weekly)" (bracket added so the title does not collide with the TV Comic row under title matching). Year is a plotting proxy (publication date).
- Big Finish audio, Seventh Doctor #498: the beat had taken its date (1971.66) from the old Third Doctor TV Comic beat by a title-only match. Replaced with Zaleria (formerly Spiridon) and a December 2006 plotting proxy.
- Old beat `COM-4-ANN76A` "The Return of the Daleks (1976 Annual Comic)" used to share the Third Doctor row; it matches none of the three pages, so it is now carried on its own, unverified. Logged for v1.0.0.
- Master list now 7,059 rows.

## 1976 Annual leftovers (The Dude, 13 Dec 23:29)

The raw OCR text of the 1976 Annual (64 scanned pages, no contents page) has no Dalek or Ice Warrior text. The OCR does read the comic pages (speech balloons and captions come through, imperfectly). Ruled by The Dude (13 Dec 23:41, 23:52): the book has no contents page, story titles are lettered text, and no story text anywhere names Daleks or Ice Warriors, so a story with either in its title would have shown. Recorded as owner-ruled with that OCR evidence, not as a page-image check. `COM-4-ANN76A` (The Return of the Daleks) and `COM-4-ANN76B` (The Invasion of the Ice-Warriors) dropped as unsupported, like the 1977 beat; the mine-only master row for the second (Fourth Doctor #404) removed with it. Master list 7,058 rows. Working rule: check the raw annual OCR text in the attachments before asking for an annual's contents.

## Tales of Terror ghost entries dropped (The Dude, 13 Dec 23:32)

Tales of Terror (2017) has 12 stories, one per Doctor, First to Twelfth (Murder in the Dark ... Baby Sleepy Face); all 12 already have master rows and beats. Five old "(Tales of Terror)" beats matched none of them and are dropped: `SS-3-DVN`, `SS-4-TOT` (it had been folded into Eighth Doctor #42 The Bodysnatchers; that link is removed), `SS-5-BOS`, `SS-6-HOV`, `SS-7-COFT`. The four mine-only rows that existed only for them (Third #44, Fifth #265, Sixth #127, Seventh #169) are removed. Master list 7,054 rows. Ghost entry = a row or beat matching no identifiable real story (wrong or invented title, no source, or a real story on the wrong Doctor or date).

## Last two carried leftovers dropped (The Dude, 13 Dec 23:36)

Old beats `SS-2-CED` (Christmas Every Day, Second Doctor) and `SPIN-GAME-TLA` (The Lonely Assassins, spin-offs) dropped. The Lonely Assassins keeps its two mine-only rows (Tenth #454, Thirteenth #80), now with their own beats. The Fourth (#344) and Seventh (#142) Christmas Every Day beats both carry year 1884.98 and the Fourth one sits on Gloricious; looks like a title-only date borrow, logged for v1.0.0 (not changed).


## Fixes after Chas's readbacks (13 Dec 23:14-23:37), done 13 Dec 23:4x

- Dropped beats are no longer date or location donors (`master_beats.py` skips every ID in `dropped_old_beats_v1.csv`). Christmas Every Day (Fourth #344, Seventh #142) therefore no longer take a date or location from `SS-2-CED`.
- Four order bearings pointed at removed or moved rows (Third #228, Fifth #191, Sixth #128, Seventh #170). They now say "relative bearing unresolved", with the old basis kept in the text.
- The Redacted (Thirteenth Doctor #174, the 2022 BBC Sounds podcast): the link to the Twelve Angels Weeping prose IDs and the year and location they supply are marked unresolved in the row notes; both IDs are kept.
- Return of the Daleks audio: December 2006 bonus-release date is cited with both release contexts (Hachette guide; Doctor Who News on the 2007 separate sale) and kept distinct from story chronology; the TV Comic row's inherited location and y are labelled as inherited.
- `build_v2.py` now fails if a dropped beat ID is still cited as a source, if an order bearing names a missing row, or if an old beat ID has no disposition.

## Third Doctor inventory PR #12 corrections re-entered (The Dude, 13 Dec 23:57)

PR #12 changed the old `data/doctor_03.json` (owner rulings 12 Dec 2026, text takes precedence) and conflicted with the version 2 file at merge; main's version 2 file was kept. The changes are now re-applied by the build: `beat_corrections_v1.csv` (22 field changes on VMA-08 Dancing the Code, PDA-43b Verdigris 2, VMA-22 Speed of Flight, PDA-66 Amorality Tale, PDA-50 Rags, PDA-37 Suns of Caresh and PDA-62 Island of Death) and `added_beats_v1.json` (PDA-37a, The Suns of Caresh opening in West Sussex, 1972). Corrected beats list the fields in `v2.corrected`. `build_v2.py` fails if a listed correction finds no beat.

## Date and location pass 2, first tranche (The Dude, 14 Dec 2026; build guide 7.54)

Pool at the start: 4,598 beats (a placeholder, interpolated, inferred, donor, lead-only or proxy value in date or location). Fills are read by `build_v2.py` from `pass2_fills_v1.csv` (one row per beat and field: source, listing, level, locator, fuzzy, band basis, note); the build refuses a fill on a field that is not in the pool or two fills for one field.

- Story text (novel, short story and annual text held outside git): 10 date fills with a quotation in the label (The English Way of Death 1930, The Highest Science 2680, Theatre of War 3985, Damaged Goods 1987 on two rows, Nightshade 23 December 1968, The Fall of Yquatine 30th century on two rows, Dreamstone Moon 23rd century, Millennial Rites 2000). Several are audio adaptations or another Doctor's row of the same title; the note on each says so. Stories that jump between periods (Trading Futures, Sands of Time, Players, Casualties of War) and stories whose text gives no year (Catastrophea, Palace of the Red Sun, Coldheart, Frontier Worlds, The Infinity Race, The Crooked World, A Device of Death) were read and left in the pool for the next sources; the multi-period ones need splitting into beats.
- Planets list: 89 locations, only for beats with no place at all ("Unnamed location") where the Doctor and story have exactly one named planet. The planets list names a planet for the story, not the scene. Band 11 for human planets, 12 otherwise; a planet that already has beats reuses their y, a new planet gets a fraction spread by name.
- Timeline file: 18 story-level dates (single unambiguous entry for the title and medium); entries with ranges, several dates or "century" wording, and the multi-Doctor and side-character (Curator, Valeyard) rows, are left for later.
- Not yet done: the fan wiki step (about 4,400 beats still open), and the per-field `unsourced after pass 2` status, which is only given once the wiki has been checked for a beat. Previously sourced values were checked as unchanged.
