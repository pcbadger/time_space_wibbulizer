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

## Doctor Who and the Cybermen / The Moonbase · 21 December 2026

I checked the [built Second Doctor rows at 35ba0a5](https://github.com/pcbadger/time_space_wibbulizer/blob/35ba0a5dd383feb72e20c377167ccafd81c95d78/data/doctor_02.json). The adaptation title hides a second active whole-story record. Recent PR discussions and reviews showed no work on this pair. [PR 123](https://github.com/pcbadger/time_space_wibbulizer/pull/123) provides the precedent for TV novelisations.

| Built row | Previous values and provenance | Assessment |
|---|---|---|
| 32, DW-00428, BT-000995, Second Doctor #35 | The Moonbase, TV, 2070, Moon Gravitron Base. Date and place inherited from JSON beat 32. | Identity high. Moon base medium and 2070 medium for this TV beat pending a direct episode locator. Exact scene boundaries and cast/monster assignments unassessed. |
| V2-SECOND-0145, DW-00514, BT-001108, Second Doctor #145 | Doctor Who and the Cybermen, prose, approximate 2070, Moon Gravitron Base. The build explicitly copies the TV beat through novelisation wiki revision 3854945. | Identity high. 2070 and Moon base medium from the publisher synopsis, with no chapter locator for exact scene placement. Personal order unknown. The build lists Daleks, but the publisher's audiobook description supplies a comparison to Daleks. An actual appearance remains unknown pending a chapter check. Individual role assignments unassessed. |

BBC Books identifies Gerry Davis's novel as an adaptation of the Second Doctor serial broadcast 11 February–4 March 1967. The independent book listing dates the original publication to 19 July 1975. The 2011 edition and Anneke Wills's unabridged reading are editions of the same adaptation. Count the family once. The publisher's date and place match the legacy fields, whose copied provenance adds no independent evidence. [BBC Books edition](https://www.penguin.co.uk/books/411612/doctor-who-and-the-cybermen-by-gerry-davis/9781849901918), [original edition listing](https://doctorwhoworld.org.uk/moonbook), [BBC Audio credits](https://www.penguin.co.uk/books/422722/doctor-who-and-the-cybermen-by-gerry-davis/9781408409268).

Candidate for the existing TV novelisation rule. Preserve both prior records and stable IDs in the audit trail. A chapter that maps to a genuinely distinct event could change the beat decision. If the owner confirms retirement, add the pair to the dropped-novelisation regression cases and assert that TV beat 32 stays active while the retired prose beat remains traceable. This checkpoint adds evidence only. Before and after, both rows and all production values remain as above. Next batch can screen other still-active prose titles that differ from the TV originals.

## Doctor Who and the Auton Invasion / Spearhead from Space · 21 December 2026

BBC Audio credits Terrance Dicks's 1974 Target novelisation of the Third Doctor television story. Doctor Who Magazine and the New Zealand Doctor Who Fan Club independently describe the prologue as adapting the Second Doctor's regeneration from The War Games. The audiobook is a reading of the novel. Count one adaptation family for the main story and treat the prologue as evidence of a distinct scene within the book. [BBC Audio](https://www.penguin.co.uk/books/422720/doctor-who-and-the-auton-invasion-by-terrance-dicks/9781405609586) · [DWM](https://pocketmags.com/us/doctor-who-magazine/chronicles-1970/articles/the-last-word) · [NZDWFC](https://doctorwho.org.nz/archive/tsv32/novelisations1.html).

| Built record | Prior values | Research assessment |
|---|---|---|
| V2-SECOND-0143 / DW-00513 / BT-001106 | Prose, Second Doctor #143, 1979 interpolated, Vortex display proxy, scene unlocated. Built monster field includes Autons and Nestene. | Work identity high. A Second Doctor prologue is credible, medium for mapping this unlocated row to it. Date and place low as stored. Actual year, location and precise personal slot unknown pending the prologue. Auton/Nestene presence on this beat unknown. The book-level appearance cannot establish presence in the prologue. |
| V2-THIRDD-0395 / DW-00513 / BT-001107 | Prose, Third Doctor, 1970.05, Home Counties — Oxley Woods, scene unlocated. | Work identity high. Main story adaptation high. Exact year and location for this beat unknown pending chapter locators. Exact personal order and individual roles unassessed. |
| 53 / DW-00732 / BT-001396 | TV, Third Doctor, 1970.05, Home Counties — Oxley Woods, whole story. | Work identity high. Existing year and place retained pending episode-level verification. Exact personal order and individual roles unassessed in this pass. |

[Second Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/35ba0a5dd383feb72e20c377167ccafd81c95d78/data/doctor_02.json) · [Third Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/35ba0a5dd383feb72e20c377167ccafd81c95d78/data/doctor_03.json). Checked recent PR discussions and reviews for this pair. Preserve the three stable beat IDs. The Third Doctor prose row is a candidate for the novelisation rule. Hold the Second Doctor row until the prologue can be compared with the corresponding War Games beat. Check any later retirement with a regression case keeping the TV beat active and both prose IDs traceable. Source-text comparison is still pending. Before and after this checkpoint the built values and source records are identical. Next batch can screen other prose titles for adaptations with opening scenes inherited from a different serial.

## Cave-Monsters / Silurians · 21 December 2026

[Third Doctor build at 35ba0a5](https://github.com/pcbadger/time_space_wibbulizer/blob/35ba0a5dd383feb72e20c377167ccafd81c95d78/data/doctor_03.json). Both records cover the whole story. BBC Audio and the 1974 edition’s catalogue record identify Malcolm Hulke’s Target prose as an adaptation of his Third Doctor TV serial. The Caroline John recording is a reading of that edition. Count one work family for placement. [BBC Audio](https://www.penguin.co.uk/books/426083/doctor-who-and-the-cave-monsters-by-malcolm-hulke/9781405608480), [1974 edition](https://catalog.library.tamu.edu/Record/in00000780005/Description).

| Record | Before and after this audit | Assessment |
|---|---|---|
| TV 54 / DW-00742 / BT-001407 | 1970.14, England — Wenley Moor Caves, inherited from JSON beat 54 | Identity high. Exact date unknown. Specific cave placement needs an episode locator. |
| Prose V2-THIRDD-0396 / DW-01037 / BT-001756 | 1970.14, England — Wenley Moor Caves, adaptation relationship from wiki revision 3866769 | Identity high. Exact date unknown. Wenley Moor medium at story scope from publisher synopsis, exact cave placement unknown. |

Both rows have unassessed personal order and individual cast and role claims in this audit. Provisional candidate for the [TV novelisation rule](https://github.com/pcbadger/time_space_wibbulizer/pull/123). A chapter identifying an additional event would change the beat assessment. Preserve both IDs and prior values. If retirement is later approved, test that BT-001407 stays active and BT-001756 stays traceable. No production edits. Next batch can compare The Space War with Frontier in Space.

## Daily summary · 2026-12-21

Research checkpoint records the Hell Planet, Free-Fall Warriors, Taint, Moonbase, Auton Invasion and Cave-Monsters identity checks. Open questions include the Hell Planet alias mapping, precise comic and novel scene locators, the Moonbase prose Dalek tag and the Auton Invasion prologue. The live review threads cover separate work on [#125](https://github.com/pcbadger/time_space_wibbulizer/pull/125#issuecomment-7922036406) and [#127](https://github.com/pcbadger/time_space_wibbulizer/pull/127#issuecomment-7922044953).

## Adaptation retirement readback · 25 December 2026

I checked the live [Third Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_03.json), [drop rules](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/docs/eyespider_combined_list/dropped_new_beats_v1.csv), stable beat register and crosswalk. The owner has already retired both prose rows. I verified that their IDs survive in the register and the TV IDs resolve to active built rows. Before and after this audit, those records have the same values and statuses.

| Retired prose | Active TV | Evidence and limits |
|---|---|---|
| The Space War · V2-THIRDD-0127 / DW-00837 / BT-001516 | Frontier in Space · 69 / DW-00905 / BT-001598 | Identity high. BBC credits Malcolm Hulke’s 1976 Target book as the adaptation and places its main action in 2540. TV row stores 2540 and Deep Space — Draconian Frontier, inherited from JSON 69. Independent episode-level date and precise location remain unknown. |
| The Doomsday Weapon · V2-THIRDD-0418 / DW-01054 / BT-001777 | Colony in Space · 60 / DW-00818 / BT-001491 | Identity high. BBC credits Hulke’s 1974 Target adaptation and gives 2471 for the prose. TV row stores 2472 and Planet Uxarieus, inherited from JSON 60. The exact TV year and beat-level location remain unverified here. The prose reworks Jo’s introduction, so its chronology cannot resolve the TV year. |

The BBC Audio recordings are readings of the books. I count each pair as one adaptation family. Individual cast, role and personal order remain unassessed in this check. A direct TV episode cue would help resolve the 2472 value. No new identity correction is needed. The next batch can screen current active prose rows for unmatched alternate titles. [Space War credits](https://www.penguin.co.uk/books/426084/doctor-who-and-the-space-war-by-malcolm-hulke/9781405666695), [Doomsday Weapon credits](https://www.penguin.co.uk/books/422726/doctor-who-and-the-doomsday-weapon-by-malcolm-hulke/9781405666688), [NZDWFC edition and continuity notes](https://doctorwho.org.nz/archive/tsv32/novelisations1.html).

## Daily summary · 2026-12-25

Verified both Third Doctor adaptation retirements and preserved ID mappings. The main open question from this batch is the TV date for Colony in Space. The earlier scene-level questions remain in the ledger.

## The Horror of Coal Hill · 26 December 2026

[Main build at 814ffad](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_03.json) lists V2-THIRDD-0466 / DW-00021 / BT-000064 as a Third Doctor prose beat with Coal Hill School and 1963. Stored year is 1963.5. Both medium ratings were migrated from the wiki label. Underlying notes already warn that the date and place were inherited from another Doctor. [BBC original, part two, pp. 6–7](https://downloads.bbc.co.uk/tv/isite-static/doctorwho/stories/doctor-who-and-the-horror-of-coal-hill.pdf#page=6) identifies Gavin Collinson's 2017 short story and directly places the Third Doctor and Sarah Jane in the Coal Hill School foyer. He is recounting the earlier incident. The scene alternates between that frame and the wolf incident. Part three separately names the Eleventh Doctor in a laboratory with Sarah. The [independent review](https://tardis.guide/reviews/story-doctor-who-and-the-horror-of-coal-hill/deltaandthebannermen/) identifies the 1963 visit as the First Doctor's and both later incarnations as narrators. One short-story evidence family.

Identity high, Coal Hill foyer high, Third Doctor and Sarah Jane physically present high, individual companion status unassessed. The Third Doctor frame follows the event he recounts, high for that relative relationship. Exact personal slot and calendar year unknown. The inherited 1963 claim is low for this beat. Wolf presence in the Third Doctor frame is unassessed. An explicit frame date or uniquely dated event would change the date assessment.

I recommend retaining the shared work and the Third Doctor beat, citing part two for location and removing the 1963 assignment from consideration until it has a frame-specific locator. Before and after this audit the source, build and IDs are unchanged. A future regression case should preserve BT-000064 and prevent a date from the embedded narrative propagating to the frame. Next batch can check the other Coal Hill frame row separately.

## Eleventh Doctor frame in The Horror of Coal Hill · 26 December 2026

I checked the [Eleventh Doctor build at 814ffad](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_11.json). P31-0448/r386Elev / DW-00021 / BT-000066 carries 1963.5 and Coal Hill School, inherited from the First Doctor infobox, revision 3828111. Both migrated ratings are medium despite the source notes marking the transfer low. Before and after this audit, the record retains those values.

The [BBC original, part three, pp. 12–14](https://downloads.bbc.co.uk/tv/isite-static/doctorwho/stories/doctor-who-and-the-horror-of-coal-hill.pdf#page=12), directly identifies the Eleventh Doctor with Sarah Jane in a laboratory as they discuss the earlier incident. He describes recurring visits, so I cannot select a unique personal slot. The [independent review](https://tardis.guide/reviews/story-doctor-who-and-the-horror-of-coal-hill/deltaandthebannermen/) corroborates the framing distinction. One 2017 Gavin Collinson BBC short story, shared with the earlier beat. No comparable independent timing cases.

| Field | Assessment |
|---|---|
| Identity and cast | High for shared work and physical presence of the Eleventh Doctor and Sarah Jane. Luke and Clyde are mentioned in this scene. Companion status unassessed. |
| Date | Later than the First Doctor incident, high from the dialogue. Exact year unknown. 1963 low for this frame because it was copied from the embedded story. A dated frame cue would resolve the year. |
| Location | Laboratory high. Coal Hill School is plausible, medium pending an explicit frame locator. The later Academy epilogue cannot by itself locate this laboratory. |
| Personal order | After the incident being recounted, high. Order relative to the Third Doctor's retelling and other visits unknown. |

Keep both frame IDs and hold exact dates. A future regression should ensure BT-000064 and BT-000066 can retain their story link without inheriting the First Doctor date. Next batch can check the First Doctor row against the incident itself before proposing a consolidated correction.

## First Doctor incident in The Horror of Coal Hill · 26 December 2026

I checked [NEW-1-020 in the First Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_01.json). DW-00021 / BT-000062 currently stores 1963.5 with the display year 1963, Coal Hill School in Shoreditch, Susan Foreman in friends and a slot before An Unearthly Child. The year, place and ratings were inherited from the existing JSON row. The old placement note refers to the title.

Gavin Collinson's [BBC short story, part one, pp. 3–5](https://downloads.bbc.co.uk/tv/isite-static/doctorwho/stories/doctor-who-and-the-horror-of-coal-hill.pdf#page=3) directly names 1963 and Shoreditch in the encounter at the school. The [TARDIS Guide review](https://tardis.guide/reviews/story-doctor-who-and-the-horror-of-coal-hill/deltaandthebannermen/) independently describes the same First Doctor scene and distinguishes it from the retellings. One story family and no independent comparison set for numerical probabilities.

| Field | Assessment |
|---|---|
| Identity and location | High for the First Doctor encounter, Coal Hill School, Shoreditch. Keep the location and cite part one. |
| Date | 1963 high. Exact day unknown. The fractional stored year is a plotting offset. |
| Personal order | Before An Unearthly Child remains tentative. The cited passage establishes Susan's school connection. A direct link to a specifically dated serial event would resolve the slot. |
| Presence and role | The Doctor and Shivani are physically present, high. Susan is sought and named in the opening. Her physical presence for this beat remains unverified. Companion status is unassessed. |

Proposed regression case for any implementation of the three-row correction. Given DW-00021, BT-000062 retains 1963 and the Shoreditch locator. BT-000064 and BT-000066 retain their shared story link and stable IDs without inheriting the incident year. Confirm the cast field independently of the year change. Before and after this ledger audit all three built rows retain their prior values. No private-source question is needed for the calendar year or the school's identity. Next batch can move to another title and reopen these scenes if new locators emerge.

## Only Connect · 26 December 2026

The [Fourth Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_04.json) has two active story-level rows. [Big Finish's release credits](https://www.bigfinish.com/releases/v/doctor-who-short-trips-only-connect-1920) name Andy Lane and John Banks on the September 2018 audio release and describe James Willaker's London taxi ride. The independent [print and audio comparison](https://bradleysbasement.co.uk/sci-fi/doctor-who/doctor-who-timelines/the-doctors-timelines-index/the-fourth-doctors-timeline/only-connect-staudio/) identifies the Fourth Doctor as the driver in the short story and treats the recording as a reading first issued to subscribers in 2012. The [guide](https://tardis.guide/story/only-connect/) links the audio to Short Trips: Transmissions. Identity of the adaptation high. Same encounter medium until the text and recording can be compared. Count one work family, with zero independently dated comparable encounters.

| Row | Stored values, before and after | Assessment |
|---|---|---|
| P31-1155 / DW-01196 / BT-001960 | London, 1970–79 with midpoint 1974.5. Wiki revision 3814591 replaced a story-order interpolation. | London medium from the adaptation synopsis and wiki. Decade medium as one wiki report. Exact date and personal slot unknown. |
| row1313 / DW-01197 / BT-001961 | London, 2006–10 with editor midpoint 2008. Place from the same prose wiki entry. The notes leave the medium match open. | London high at story scope from publisher. Date unresolved. The editor midpoint supplies no new date evidence. Exact personal slot unknown. |

Willaker and Fourth Doctor presence supported at story level. Companion or other role assignments unassessed. Check the text and audio for a date cue and adaptation differences before reconciling the records. Preserve all IDs and prior ranges. A future regression should flag contradictory dates for the same mapped encounter without forcing editions into one catalogue record. Next batch can check Tweaker for the same cross-medium issue.

## Tweaker · 26 December 2026

[Current Fifth Doctor build](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_05.json). Dan Abnett's Fifth Doctor and Nyssa story was printed in Big Finish's 2008 Short Trips: Transmissions (ISBN 978-1-84435-271-5) and narrated by John Banks as a subscriber release. Bibliographic listings disagree on which subscriber release date to use, which is immaterial to the scene date. I count one work family. [Print bibliography](https://www.timelash.com/tardis/display.php?id=28&range=Short-Trips), [audio credits](https://tardis.guide/story/tweaker/), [cross-medium review](https://bradleysbasement.co.uk/sci-fi/doctor-who/doctor-who-timelines/the-doctors-timelines-index/the-fifth-doctors-timeline/tweaker-staudio/).

| Row | Stored date and place before and after | Assessment |
|---|---|---|
| P31-1160 / DW-01812 / BT-002698 | 2007–09 low, based on publication. Record fair and Alan Collins's home, Earth. | Identity high. Opening puts the fair at the former Royal Hospital on Royal Hospital Street. Collins's home is a separate scene. Town unknown. |
| row1317 / DW-01813 / BT-002699 | 1985–89 medium from Tardis Wiki. Royal Hospital Street, Earth. | Identity high. Same narrated encounter favoured, medium until the track is checked. Street supported for the opening in print. Exact audio scene locator and exact year unknown. |

The print opening refers to roughly a decade since the hospital closed. The [public scan transcription](https://www.scribd.com/document/1042544033/ST028-Transmissions) corrupts the first digit of the closure year, so I did not repair it by assumption. The 1980s are the leading candidate from the wiki and the relative clue if the print year is 1976. The 2007–09 publication proxy is weak. No calibrated odds. An edition page image or the corresponding audio cue would distinguish the candidates. Fifth Doctor, Nyssa and Alan Collins are supported at story scope. Exact personal order and individual scene roles remain unassessed. Preserve both IDs and keep the date reconciliation provisional. A regression should catch disjoint date ranges across mapped readings without discarding scene or edition distinctions. Next batch can check Driftwood.

## Driftwood namesakes · 26 December 2026

The [Seventh Doctor build at 814ffad](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_07.json) already separates the stories and records the 25 December cast correction. I checked a remaining question independently. The audio is filed under the Seventh Doctor and still lists Gregor Ganley as a foe. Big Finish's episode synopsis supports Ace and River on the stricken ship and explicitly describes Ace as separated from the Doctor. It names Ganley in episode 2.4. This is evidence for the series arc. His presence or role within episode 2.2 remains unknown without a track locator. [Big Finish episode and cast credits](https://www.bigfinish.com/releases/v/the-death-and-life-of-river-song-series-02-ace-and-tegan-3081), [independent episode review](https://tardis.guide/reviews/story-driftwood-river-song/MrColdStream/).

| Record | Before and after | Assessment |
|---|---|---|
| P31-1162 / DW-02523 / BT-003539 | Dale Smith prose, 1446–2446, unnamed alien world / space, Mel | Identity high from the 2008 anthology and author-hosted review. Mel appears at story level, medium. In-world date unknown, stored range low under the owner's proxy rule. Place unresolved at beat scope. After Special Weapons low, from Eyespider's editorial order. |
| P31-1162/r195Seve / DW-02958 / BT-004023 | Roland Moore audio, 2738–3038, colony ship bound for Vrexel, Ace and River, Ganley tagged as foe | Identity high from the 2025 release. Stricken ship high, destination medium from the existing wiki locator. Ace and River high for the ship scene. Seventh Doctor's physical presence and Ganley's episode role unverified. Calendar date unknown, stored range low under the owner's proxy rule. Ace's relative era is supported, exact Doctor slot unknown. |

[Print anthology bibliography](https://www.timelash.com/tardis/display.php?id=28&range=Short-Trips), [prose review](https://dalesmithonline.com/get-asked-write/short-trips-transmissions/short-trips-transmissions-reviews/philip-purser-hallards), [Eyespider order](https://eyespider.org.uk/drwho/sm/list.html). Two works, no shared evidence for in-world dates. Hold the audio's specific role claims until the recording can verify them. Preserve both IDs and values. Proposed regression case checks that episode 2.4 cast and the prose namesake cannot supply episode 2.2 roles. Next batch can check Moon Graffiti.

## Moon Graffiti · 26 December 2026

[Sixth Doctor build at 814ffad](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_06.json). Dave Stone's Sixth Doctor and Peri story was released in BBC Audio's Out of the Darkness in 1998 with Colin Baker and Nicola Bryant and published in BBC Books' More Short Trips in 1999. A contemporary release review and two later comparisons support the edition identities. The editions share a main encounter but have different endings, so count one evidence family for shared scenes and retain edition distinctions. [Contemporary audio review](https://pagefillers.com/dwrg/bbcaouto.htm), [release catalogue](https://tardis.guide/story/moon-graffiti-audio/), [edition comparison](https://millenniumeffect.co.uk/old/audio/stories/98novels.php), [Earth and ending comparison](https://bradleysbasement.co.uk/sci-fi/doctor-who/doctor-who-timelines/the-doctors-timelines-index/the-sixth-doctors-timeline/moon-graffiti-staudio/).

| Record | Before and after | Assessment |
|---|---|---|
| P31-0605 / DW-02090 / BT-003047 | Audio, The Moon from first-pass row, no scene locator, 20000–100000 CE with the upper endpoint plotted | Identity high. Far-future Earth leads for the Doctor and Peri encounter, medium from the comparison and catalogue. Moon low as stored, unresolved for any separate scene. Reported TARDIS ending medium. |
| V2-SIXTHD-0019 / DW-02091 / BT-003048 | Prose, Earth from wiki setting field, formerly Vortex proxy, 20000–100000 CE with the upper endpoint plotted | Identity high. Earth medium for the shared encounter. Reported distinct Wibliwee epilogue medium, location and date unknown. |

The stored numerical date bounds are low as scene claims. The owner selected the plotted endpoint. Far future is medium at story level and exact year unknown in either edition. Sixth Doctor and Peri supported at story scope, medium for each individual scene pending direct access. Exact personal slot and other scene roles unassessed. Recommend Earth provisionally for the audio's main encounter after a track locator confirms which scene BT-003047 represents. Preserve both IDs and audit the ending independently. Regression case for an eventual mapping should permit shared main settings and divergent endings, and prevent the title from supporting a Moon placement. Next batch can check Slipback.

## Slipback · 26 December 2026

[Sixth Doctor build at 814ffad](https://github.com/pcbadger/time_space_wibbulizer/blob/814ffad45ad256e0bf6766e46cc252e1f1b65a48/data/doctor_06.json). BBC identifies Eric Saward's 1986 Sixth Doctor and Peri novelisation as an adaptation of his BBC Radio 4 drama. The original radio episode listing dates the first broadcast to 25 July 1985 and credits Colin Baker and Nicola Bryant. Jon Glover's 2 April 2026 narration is a reading of the novelisation. His participation in the original radio cast does not make the recordings the same edition. [Radio edition](https://www.penguin.co.uk/books/425305/doctor-who-slipback-by-eric-saward/9781405696524), [BBC novelisation audiobook credits](https://www.penguin.co.uk/books/476302/doctor-who-slipback-by-saward-eric/9781529975178), [first episode listing](https://guide.doctorwhonews.net/story.php?story=Slipback%2F1).

| Record | Prior and current built values | Evidence |
|---|---|---|
| AUD-6-SLIP / DW-02138 / BT-003099 | About 3635 CE; deep space, survey ship Vipod Mor. Both from existing radio JSON. | Identity high. Publisher names the ship, service ducting and deep space, high for arrival. Calendar date unknown, legacy 3635 low. |
| V2-SIXTHD-0093 / DW-02139 / BT-003100 | Same year and place copied from AUD-6-SLIP. Source says two location candidates and first used. | Identity high. Publisher independently names the ship for the novelisation, high for arrival. The copied date is one claim, low, exact year unknown. |

Both rows are at story scope with the scene unlocated. Main ship encounter shared, high at synopsis scope. Doctor and Peri presence high at story scope. Individual scene assignments, personal order and distinct adaptation scenes unassessed. One evidence family for the inherited date, with zero independently dated comparisons. Require a direct year cue or a documented chronology derivation before using 3635. Keep ship placement for arrival and preserve the edition records and IDs. Regression case for future mapping should distinguish radio recording from narrated novelisation and reject treating the copied date as independent corroboration. Next batch can check Jubilee across media.

### 26 Dec 2026 · 08:26 GMT start · Jubilee across media

Big Finish credits Robert Shearman, Colin Baker and Maggie Stables on audio no. 40, released January 2003. The official BBC franchise article identifies Shearman's 2025 novelisation and identifies the Ninth Doctor TV episode Dalek as a related development. Preserve the separate editions and keep Dalek outside this placement evidence family. [Original audio credits](https://www.bigfinish.com/releases/v/jubilee-206?range=69) · [Official adaptation history](https://www.doctorwho.tv/news-and-features/what-was-the-original-inspiration-behind-dalek).

| Stable IDs | Current built values | Provisional evidence |
|---|---|---|
| BT-003293 / DW-02305 / row671 | Tower of London, alternate timeline. Alternate 2003 with London 1903 opening noted. | Identity high. Both years medium for the audio at story scope. Tower setting medium for the prisoner strand. Episode and scene locators for each beat pending. [Audio review](https://www.denofgeek.com/movies/doctor-who-jubilee-audio-cd-review/) |
| BT-003294 / DW-02306 / V2-SIXTHD-0300 | Same Tower location and circa 2003 copied from row671. | Identity high. 1903 invasion premise medium. Exact scene dates and Tower placement unknown for prose pending chapter evidence. Sixth Doctor and Evelyn medium at work scope from review. [BBC Books edition review](https://scifibulletin.com/doctor-who/reviews/review-doctor-who-books-jubilee/) |

Personal order and individual appearances and roles at scene scope are unassessed. No record edits. Keep mixed audio settings pending segment locators. For prose, check whether the invasion is narrated or referenced and locate the Tower and alternate-era scenes independently. No numerical odds. One related adaptation family and zero independent comparable works. Regression candidate if later implemented should prevent carrying a single audio location or year into the prose edition solely by title match. Next batch should select a separate non-Eighth Doctor identity case from unresolved records after checking live PRs.
