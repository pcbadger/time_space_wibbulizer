# Rulings log (Clive, 16 Dec 2026, 23:59)

One place for what The Dude decided, in his words where I have them, with the date, what it changed, and where the detail is. Time stamps are UK time. "Verbatim" means copied from the chat; "paraphrase" means I only hold a summary and the section pointer is the authority. If this log and a source section disagree, the source section (which was written at the time) wins; tell Clive.

## A. Standing rules (apply to everything)

| Rule | Source / date |
|---|---|
| Only The Dude authorises a merge to main. Clive never merges without his explicit say-so. Drafts are marked ready, and merged, by him (Clive merges only on his explicit instruction, via the close-and-reopen route in `docs/data_behaviour_notes_v1.md` section 7). | standing; reaffirmed 16 Dec 21:42 ("I'll merge it") |
| `data/*.json` is read-only. Data changes go through `build_v2.py` from `beat_corrections_v1.csv`, `split_beats_v1.json`, `dropped_new_beats_v1.csv`, or new rows in the two master CSVs. | standing |
| The master list is frozen at v0.1.0 except where The Dude overrides it (he has: Miracle Day, 16 Dec 20:46). | standing |
| Copyrighted text (novels, subtitles, comic and magazine OCR, audio transcripts, wiki dumps) is never committed. Only classifications, titles, issue numbers, keywords and short evidence notes go in the repo. | standing |
| Source ranking: story text first; then Tardis Wiki and AHistory on a par; then earlier stored values. Same title is not the same story. | 14 Dec 09:29 (`build_guide.md` 7.54) and 15 Dec |
| An unknown rating on a value from the original dataset meant unchecked: rate it low. Wiki is better than a placeholder. A century is a valid range. Never assume a planet is alien because the name is unfamiliar. Parallel universe is a valid band. | 23 Dec 17:58, 19:47, 20:28, 20:29 |
| Present-day Earth with no stated year is within a year of the release date (Earth only). | 24 Dec 07:58, 08:09 |
| Tenth Doctor present day is release year plus one, because Rose's timeline jumped forward a year; it returns to the release year with the Eleventh Doctor. The Sarah Jane Adventures series 2 is 2009. Utopia's Cardiff scene and the Torchwood series 1 finale are 2008; Partners in Crime, Planet of the Dead and The End of Time keep their stored dates (08:49). | 24 Dec, form |
| A real stored value changes only if two sources agree. Non-TV places guessed from titles ("Planet — ...", "Deep Space — ...") count as placeholders. | 24 Dec, form |
| When the wiki and AHistory differ, use whichever cites the story. An AHistory estimate is usable, rated low. | 24 Dec, form |
| Named worlds: clues lean human = human space; lean alien, or no clue = alien space; all low and flagged so they can be found. Looking like Earth is not enough to say it is Earth. | 24 Dec, form |
| Undated human colony: 2200 to 2500, moved two years later for each beat. Undated TV Comic, Countdown and TV Action strips are dated from their neighbours. Enormous spans plot at the end of the range. | 24 Dec, form |
| A story with several settings is split into one beat each; if there is only one date, both use it. A flashback stays with its frame story unless it is explicitly set during another story. | 24 Dec, form |
| Beats under the wrong Doctor move to the right one. Unbound Universe is always parallel. Real-world TV items stay at their broadcast date. Split The Slitheen Excursion into ancient Greece and modern day. | 24 Dec, form |
| Beats no source can date get an assumed date, all rated low ("reasoned deductions, not just random"): alien worlds 500 years either side of that Doctor's previous story, no place or TARDIS 1,000 either side, human space 2200 to 2500 staggered, rest of the solar system 2050 to 2200, present-day Earth release year plus or minus 2. Flag `date-assumed`. | 24 Dec, 09:33 |
| Guides, poems, promos, games and untitled entries stay on the chart, low and flagged `place-assumed`. Most of the not-stories belong in untelevised adventures: applied to printed guides, letters and poems, not to things that were broadcast or performed. Only those 237 beats for now. | 24 Dec, 09:57 and 10:06 |
| "Outer solar system" on 189 comic beats was only a stand-in: the wiki's place replaces it, dates follow. Reference works carry the flag `reference`; they need a closer look because some contain narrative elements. | 24 Dec, 10:16 |
| HMS Aquitaine is a spaceship: placed near a black hole in human space, replacing "ship at sea" (12 Dec). Reference works: no further investigation for now, to come back to later. | 24 Dec, 10:45 |
| PR 162 batches 1 to 5: 91 beats answered, listed in `docs/research/owner_answers_24dec_v1.py`. | 24 Dec, 11:31 to 13:58 |
| UNIT dating, only where there is no date or the evidence conflicts: Third Doctor with Liz Shaw 1970, Jo Grant 1971 to 1973, Sarah Jane 1974; Fourth Doctor with Sarah Jane and UNIT 1975. | 24 Dec, 11:35 and 11:36 |
| Events a story only mentions are untelevised adventures, recorded without the Doctor appearing to be in that story (`v2.mentionedIn`). Petrified is two different stories with one title. | 24 Dec, 15:05 and 15:20 |
| A scene in another story that is part of its narrative (the Doctors in The Day of the Doctor) is not untelevised and takes the story's medium. A flashback outside the narrative (Nightshade) is an untelevised adventure, and is called untelevised whatever medium it is shown in. Recorded in `v2.sceneRole`. Retire the First Frontier, White Darkness and Falls the Shadow copies of magazine preludes. | 24 Dec, 15:38 and 15:39 |
| Open questions: the story's own wiki page beats a stored place or year; several settings get one beat each; when title and scene text disagree the title wins; no page on either wiki keeps the low assumed value; the media label follows the wiki; parked beats are not questions. | 24 Dec, 16:23 ("Yes please") |
| Retire true copies: rows we added ourselves for a Doctor the footnote row already lists, with the same story, place and date. | 24 Dec, 16:23 ("Yes please") |
| Summer Falls is a fictional book in the Doctor's universe, inspired by an actual Eleventh Doctor adventure. | 24 Dec, 16:23 |
| Retire the wrong-Doctor copies of The Ghosts of N-Space, Interstitial Insecurity, The Hollows of Time, The Lonely Planet and Scream, and two repeated War Doctor scenes of The Day of the Doctor. Move The Man in the Ion Mask to the Third Doctor. | 24 Dec, 16:40 ("Sure") |
| Last open questions: 20 answers, listed in `docs/research/last_questions_v1.py`. The Strange Case of the Skinny Man is a feature, not a story: dropped. The Bidding War is only the Ninth Doctor's. The Eleventh Doctor's call to Clara is made from Trenzalore near the end of The Time of the Doctor. | 24 Dec, 17:12 |
| The Constant Doctor is one Fifth and one Twelfth Doctor beat; the First Doctor adventure they talk about is an unseen event. The Auton Infinity is in Snowdonia and on a spaceship in the vortex. | 24 Dec, 17:28 |
| The Man in the Ion Mask is printed 1976 but placed a few years earlier, 1971 to 1973, because of UNIT dating inconsistencies. An exception for this story; explicit dates otherwise stand. | 24 Dec, relayed by Chas 17:59 |
| Retire the wrong-Doctor copies of Trading Futures, Deep Blue, Goth Opera, The Deadstone Memorial and The Fall of Yquatine. State of Decay is already covered, so Goth Opera needs no Fourth Doctor scene. | 24 Dec, 15:20 |
| Fields no source can answer are marked confirmed unknown, but still need a place and date, even with wide error bars. | 24 Dec, form |
| The story's own text counts on its own against a stored value. How far apart two dates may be depends on the distance: a year matters in the 1980s, a few years hardly matter in the 16th century, and resolution falls the further out. Clive's scale: exact from 1945 to 2035, otherwise about 2% of the distance from 2000, 5% beyond 10,000 years. | 24 Dec 09:05, 09:08 |
| In human space, with a specific year and no other sign of where it is, the later the year, the higher in the band. | 24 Dec 08:42 |
| Big Finish: "don't check big finish for these, place them based on existing data and my guidance". | 16 Dec 21:07, verbatim |
| Parked items are not revisited unless he says so, and are left out of counts of unplaced stories unless the spin-offs are explicitly mentioned. | 16 Dec 20:46 |
| Spin-offs and variants are much less important than the Doctor timeline; broad assumptions about cast placement are fine. | 16 Dec 22:53 |

## B. This week's chat rulings

**16 Dec 20:07 (paraphrase, applied by `spinoff_placement_v1.py`; detail in `build_guide.md`, "Spin-off placement bearings"):** K9 London 2050; The Churchill Years split around Victory of the Daleks; Jago & Litefoot start six months after The Talons of Weng-Chiang; Paternoster Gang two years after; Class episode 1 present day at Coal Hill; Torchwood series 1, series 2, Children of Earth and series 4 rules; Sarah Jane Adventures; Gallifrey series from the Doctor aged 800.

**16 Dec 20:11 (paraphrase):** the other spin-offs with ten or more stories were to be looked at too (Torchwood, Class, Gallifrey, Sarah Jane, Jago & Litefoot, Paternoster, Churchill, K9 were the series counted at 19:48).

**16 Dec 20:15 and 20:16 (paraphrase): the ten-year rule.** The bearing wins unless a specific date (wiki infobox, a single wiki year tag, AHistory, an owner entry) is at least ten years outside the bearing's range; then the date and its place are used. Weak dates never count as specific.

**16 Dec 20:18 (paraphrase):** Sarah Jane Adventures stories are in Bannerman Road, except Death of the Doctor.

**16 Dec 20:46 (verbatim):**

> Miracle day - yes. Children of earth - yes (also, I' don't remember if I mentioned, but that's when Ianto dies) time war - yes. named-planet, - put all those in the alien band. The bernice, river song and rose spin offs all involve time travel shenannigans, so dating them will be a whole thing. Take the ones that you don't currently have a time/place for (based on wiki, text, ahistory or other canon source) and park them. let's not revisit unless explicitly stated, don't include those in counts of unplaced stories unless those stories or "spin offs" are explicitly mentioned, keep ones you currently have good dates for. If you haven't already, put the memory tardis ones outside time and space, with the 15th doctor one concurrent with Reality War, for the others, pick one of the companions who is in it and place the time 10 years after their last currently known appearance. If there's no companions, put it on gallifrey time. The war between the land and the sea is 2025, London. The UNIT stories with kate stewart are between that and the end of Power of Three (which takes place over the course of a year, late 2011-2012) Can you list the spin offs that leaves us with?

What it changed: Miracle Day added as ten new beats (2011.60 to 2011.77, United States); a note on Children of Earth; the Time War volumes; 14 named-planet Gallifrey volumes into the alien band (12 plus name hash); 49 Bernice, River Song and Rose beats parked (`parked_spinoffs_v1.csv`); 18 Memory Tardis beats outside time and space; The War Between the Land and the Sea 2025.5 London; the Kate Stewart UNIT spread from 2012.83 to 2020. How I read "good date": a stored date status that is not inferred, interpolated, placeholder, matched or pass 2 fuzzy. How I read "last currently known appearance": the latest sourced single-point date of the companion, not an interpolated or midpoint one. That reading gives extreme far-future dates for some Memory Tardis stories (Tegan and Turlough 10,000,010); flagged to him, not yet ruled on.

**16 Dec 21:12 (verbatim question):** "We're  going to hit a usage limit shortly, what will it take to wrap up this current branch?"

**16 Dec 21:42 (verbatim):**

> Tell you what, if the branch is currently working as is, put all that in the tech debt doc and I'll merge it. Then write a detailled handover doc. What's the current status, what sources are in your stores that can't be put in the wiki, make sure we've got details of how to use the clive method and the name-based statistical analysis. How much we've got left to complete, how you feel about it, known bugs, all that sort of thing

What it changed: Chas's round 238 review points were logged as open in `docs/tech_debt.md`, not fixed; `docs/handover_clive_v1.md` was written. PR 74 stays a draft until he marks it ready and merges it.

**16 Dec 22:53 (verbatim):**

> OK, assume there's no new data coming in. Can you come with suggestions for the most optimal ways to increase the accuracy of the largest number of existing beats in time, space and the doctors chronology? The spin offs  without the doctor in are much, much less important than the rest of it and we're happy with broad assumptions regarding placement of cast members

**16 Dec 23:10 (verbatim):**

> So, regarding point 1,  the TV stories are the absolute gold standard of ordering, the gospel. Only night of the doctor, real time and death comes to time are out of order and they're easily accounted for. Next up is the eyespider chronology, an awful lot of work has been put into researching that, so apart from disagreeing on exactly where the john and gillian stuff places and where the eighth doctor adventures start, that's also grade A primo stuff. There really shouldn't be much left after that, so I'm not sure what I've been missing to get us from there to the point you describe (though companion placement isn't that useful anymore, old companions often turn up again in the modern era, and big finish always seem to be doing things where the doctor picks up a companion again after 20 years, often for several stories, for one series the 6th doctor even travelled with one of the 8th doctors companions)

What it changed: I stopped proposing companion-based placement. Standing consequences: the TV spine and the Eyespider chronology are trusted; John and Gillian placement and the start of the Eighth Doctor adventures are explicit holds; only Night of the Doctor, Real Time and Death Comes to Time are out of TV order. My measurement that `mainlineOrder` and calendar date disagree is in `docs/analysis_notes_v1.md`.

**16 Dec 23:13 and 23:17 (verbatim):** "ok, go on" then "do A please" (write the interpolation rule for the roughly 300 present-day Earth beats and show the proposed dates first).

**16 Dec 23:25 (verbatim):**

> put them into pr 74 and then, given that you know the architecture of this data better than anyone, can you come up with an outline for how an editor app might function? I want to be able to edit the data without manually editing json or dragging stuff around a spreadsheet. The most important functions are editing the time, place and order of existing beats, editing the cast is a lower priority, splitting, merging and adding beats are much, much lower priorities. If it makes it easier, we can just forget about spin offs and variants for the alpha version

What it changed: 56 present-day Earth beats dated by interpolation (59 first, corrected to 56 at 23:56); `docs/editor_app_outline_v1.md`.

**16 Dec 23:54 (verbatim):** "I can largely reconstruct that myself, start with 4, get that committed, then 3 and then 2" (items from Clive's list of what was not in the docs: 4 data behaviour, 3 scratch analysis, 2 this rulings log). Committed as `data_behaviour_notes_v1.md`, `analysis_notes_v1.md` and this file.

## C. Earlier rulings: where they are recorded (all in `docs/build_guide.md` unless stated)

| Date | Topic | Section |
|---|---|---|
| 11 Dec | Gate reading; Season 6B contents; Error 404 date; status fields not carried | 8.3, 7.2, 7.51, 6.5 |
| 12 Dec | "Human" and "alien" meaning; cast across beats; transit defaults; text beats stored values; Third Doctor UNIT-era bearings and companion bearings; Companion Chronicles format; Once and Future and The Annihilators; planets-visited table; derived ratings | 3.2.2, 3.5, 8.6, 7.3, 8.5, 7.51, 8.7a, 6.5 |
| 13 Dec | Quick pass ordering; quick pass locations and dates | 7.52, 7.53 |
| 14 Dec 09:29 to 18:09 | Trust ranking; century and decade dates; wiki versus existing date conflicts (12:31, 13:14); outside time and space stories; humans in space; same-work and companion bearings (12:15); Massacre interlude (15:07, refined 15:28); gazetteer; planet pages; cast in pass 2; Eighth Doctor Timelines A and B (15:45, 16:20); pass 4 splits (17:06); Target Novelisations, pass 5 (17:35); pass 6 monsters (18:09); Logopolis visions; Zoom issues | 7.54 and the sections after 8.7a |
| 15 Dec | AHistory dates, precision, flashbacks and recaps, cameo rows, Downtime, large years | `docs/ahistory_rulings_15dec_v1.md`; `docs/ahistory_notes_v1.md`; `docs/date_precision_v1.md`; build guide "AHistory dates, date precision and cameo rows" |
| 16 Dec | Emoji toggles | 2.4.1 |
| 16 Dec | Spin-off bearings and second round | "Spin-off placement bearings" |

## D. Rulings by The Dude that Chas has queried, and what happened

* Round 238 review of PR 74 (Chas): Young Winston date and place disagree; Weapon of Choice keeps 3653 against the wiki 3553; Almost Perfect and Into the Silence wrongly moved by the Tosh and Owen rule; location provenance; GL_BASE pin; ten-year boundary tests. All logged as open in `docs/tech_debt.md`. None fixed, because The Dude said to log them and merge.
* The Miracle Day additions: Chas said to leave them for the owner; The Dude authorised them at 20:46.

## E. PR history (why some are closed)

Merged by The Dude's authorisation: 65, 66, 69, 70, 73 (main head 92a3987). Open drafts: 61 (Giggle rebuild, not authorised), 72 (read-only broad-class report, not for merge until he says), 74 (this branch). Closed without merge: 59, 62, 63, 64, 67, 68, 71. I do not hold the reason for each closure beyond that they were superseded or abandoned; the PR threads on GitHub are the record. Treat this line as a gap to fill from the threads.

## 24 December 2026, 18:22: minis and the Asylum prequel

Destination: Daleks, 15 Years of the War Master! and the Asylum of the Daleks prequel are mini-episodes. The prequel is set in an English cafe. Script: `docs/research/minis_cafe_v1.py`.

## 24 December 2026, 18:34 to 18:38: answers in the unknown-places sheet

Ten places answered, applied at his "Yes please". Vastra is the only Silurian awake in 1888, so the Silurians of A Good Man Goes to War are collected in the 21st century; the Judoon come from the Shadow Proclamation. Script: `docs/research/sheet_answers_v1.py`.

## 24 December 2026, 19:22: Redux and the Ark

The Sirens of Time Redux is retired as a re-edit of The Sirens of Time. Doctor Who and the Ark goes on a space station in Earth orbit. Script: `docs/research/redux_and_ark_v1.py`.

## 24 December 2026, 19:48: Robot, Beautiful Chaos, Liverpool docks

Robot v Robot is retired as a duplicate of Robot vs Robot. The Stella Stora entry under Beautiful Chaos is retired. The Liverpool docks are confirmed. Script: `docs/research/robot_chaos_docks_v1.py`.

## 24 December 2026, 19:59: Campaign and the Asylum prequel

Campaign is dated 218 BC (Hannibal crossing the Alps). The two entries for the Asylum of the Daleks prequel are one mini-episode; the wiki title is kept. Script: `docs/research/campaign_and_prequel_v1.py`.

## 24 December 2026, 21:04: Shadow Proclamation and Susan

The Shadow Proclamation entry of A Good Man Goes to War is in alien space. The Message of Mystery is on Skaro and is a solo Susan story: no Doctor, kept beside the First Doctor for placement only. Script: `docs/research/judoon_and_susan_v1.py`.

## 24 December 2026, 21:21: Dark Eyes 1, A Tangled Web and Interference

Dark Eyes 1 was stored twice; the "Dark Eyes 1:" titles stay, in story order where the other copy sat, with the extra Fugitives scenes. The Eleventh Doctor comic A Tangled Web is on a windswept moor on Earth. Interference has two titles, one per book; Dust is in the 38th century and the Earth scenes are in 1996. Script: `docs/research/dark_eyes_interference_v1.py`.

## 24 December 2026, 21:31: Dark Eyes 2, 3 and 4

Also stored twice. The "Dark Eyes N:" titles stay, in story order. Script: `docs/research/dark_eyes_2_to_4_v1.py`.

## 24 December 2026, 21:35: Rivers of Light

Third Doctor, UNIT era with Liz Shaw: 1970. No longer parked. Script: `docs/research/rivers_of_light_v1.py`.

## 24 December 2026, 21:43: more duplicates and River Song

One entry per story for Breadcrumbs, Davarrk's Experiment, A Yuletide Tale and The Feast of the Stone; Faithful Friends is two parts with a Doctor; The Last Resort is only the Eighth Doctor novel. Expiry Dating stays as four scenes. Dead Rising is on the Vrexel colony, Never Alone is 1970, Suspicious Minds is at Madame Tussauds in the mid-2000s, Peepshow is on Inter Minor (still undated). Script: `docs/research/duplicates_and_river_v1.py`.

## 24 December 2026, 21:49: Shalka and The Unknown

Scream of the Shalka is one entry, under Shalka Doctor. The Unknown is in Earth's solar system in the 2300s. Script: `docs/research/shalka_and_unknown_v1.py`.

## 24 December 2026, 21:56: second round in the unknown-places sheet

The Mines of Terror is on an alien planet; The Rebel's Gamble is in Virginia in the American Civil War. Formats filled in or corrected for twelve entries. Script: `docs/research/sheet_answers_2_v1.py`.

## 24 December 2026, 22:01: formats and four duplicates

The Way Forward, The Potential Daleks (a box set title), the prose copy of Search for the Doctor and Swamp of Horrors – Viewing Notes are retired. Every blank format is filled. Script: `docs/research/formats_and_four_v1.py`.

## 24 December 2026, 22:22: written-in places checked

The 58 entries with a place written in but not confirmed were checked. Results, and the entries left for a ruling, are in `docs/research/written_places_v1.csv`. Script: `docs/research/written_places_v1.py`.

## 24 December 2026, 22:39: twelve entries retired

Three Bernice Summerfield stories filed under a Doctor (four entries), four scenes that are not in their story, and four repeats. Script: `docs/research/written_places_retired_v1.py`.

## 24 December 2026, 22:54: The Light at the End and far dates

In The Light at the End the Doctor tries to reach Gallifrey but does not get there, so BT-000280 stays retired. A date a long way out is fine if that is the date (The Pilot).

## 25 December 2026, 07:15: the 214 entries with no place

Every wiki page that cites each story was read, with TARDIS Guide (the owner's suggestion), Big Finish pages and our own texts. Results for all 214 are in `docs/research/unknown_places_214_v1.csv`. Script: `docs/research/unknown_places_214_v1.py`.

## 25 December 2026, 07:39: the Slist Show and Doctor of War

Christmas Special (BT-003256) is the one entry for the Slist Show story. The Key to the Key to Time belongs to Doctor of War, which already held it (BT-007287), so the War Doctor copy is retired. Script: `docs/research/slist_and_key_v1.py`.

## 25 December 2026: review of PR 179

Five places went back to unknown: We Are the Daleks!, Crucible, Firebreak, A Prologue and The Red and the Blue. The Dude: a date within a year is good enough that far back, so The Judgment of Solomon stays at 793. Script: `docs/research/unknown_places_review_v1.py`.

## 25 December 2026, 07:46: the 311 stand-ins

The 311 entries that read "Unknown location" but were rated low: 81 now have a place, 121 are marked as having no setting (guides, poems, promos, games with no story), and 109 go back to unknown. Results: `docs/research/stand_in_places_v1.csv`. Script: `docs/research/stand_in_places_v1.py`.

## 25 December 2026, 07:58: four repeats retired

Time's Assassin is one entry (BT-002289), Tesseract is one entry (BT-005408), and The Last Will is one entry (BT-005157). Script: `docs/research/four_repeats_v1.py`.

## 25 December 2026, 08:02: The False Guardian

One entry, BT-002285 in the 41st century; BT-002286 is retired. Script: `docs/research/false_guardian_v1.py`.

## 25 December 2026: review of PR 180

The 121 "no setting" entries were judged one title at a time; those with no evidence went back to unknown. Script: `docs/research/no_setting_review_v1.py`.

## 25 December 2026: second review of PR 180

Radio Times, Introducing Doctor Who: Redacted and the court in Doctor Who and the Adaptation of Death go to unknown. Script: `docs/research/no_setting_review_2_v1.py`.

## 25 December 2026, 08:56: repeated scenes

The 52 second copies are retired: one appearance had come in from two source lists. The Fifth and Sixth Doctors are added to Waiting for Gadot. "Four Doctors" (comic) and "The Four Doctors" are different stories. Script: `docs/research/repeated_scenes_v1.py`.

## 25 December 2026, 09:23: Nine Minutes Past Four

Later only if the story mentions the Time War. It does not (full story read on doctorwho.tv), so 1912.5 stays, from the rule for stories set in the TARDIS. The value not used, about 4043, came from the 16 December placing of Ninth Doctor Time War stories.

## 25 December 2026, 09:45: plotting dates

63 dates borrowed from a neighbouring story, only so the entry can be plotted, go from medium to low and are marked assumed. The years do not change. Script: `docs/research/plotting_dates_v1.py`.

## 25 December 2026, 10:06: Death of the Doctor

BT-005625 moves from 1951.73 to October 2010, the date of the Sarah Jane Adventures story it belongs to. BT-005626 is the promotional video of the same name, set in the TARDIS, and keeps its plotting date.

## 25 December 2026, 10:06: places from the sheet

The Dude filled in Doctor Who and the Vortex Crystal (Gathwyr), Dr Who Travels in Space (Robot City, on an unknown planet) and Season 17 (an unnamed planet, in August). He read the poem Full Stop: no setting. Script: `docs/research/sheet_places_v1.py`.

## 25 December 2026, 10:24: Salvation and Full Stop

The audio Salvation (Doctor Who: Redacted, episode 10) moves from the First to the Thirteenth Doctor. Full Stop is spoken by the Twelfth Doctor alone, so the other eleven entries, including Untitled 0021, are retired. Script: `docs/research/salvation_full_stop_v1.py`.

## 25 December 2026, 10:39: two stories called Ghosts

The Tenth Doctor and River Song audio (Demonese 2, assumed date) and Doctor Who: Redacted, episode 8 (Powell Estate, 2022, now DW-05459) are separate stories. Script: `docs/research/ghosts_v1.py`.

## 25 December 2026, 10:39: River Song

The Dude asked what could be found for the River Song stories parked on 16 December. All ten are off the parked list. Script and reasons: `docs/research/river_song_v1.py`.

## 25 December 2026, 11:49: more places from the sheet

Placed from his notes: #FindTheDoctor, 2020: The Movie, A Sonnet by Will Shakespeare, Amy's History Hunt, An Unlikely Heist, And Introducing... 50 Years is a trailer with no setting. Script: `docs/research/sheet_places_2_v1.py`.

## 25 December 2026, 11:58: A Genius of War, 50 Years and Perfect Timing

A Genius of War is A Genius For War mistyped, and 50 Years is a trailer that adds nothing new: both retired. Six stories from the charity anthology Perfect Timing are placed. Script: `docs/research/perfect_timing_v1.py`.

## 25 December 2026, 12:23: places from TARDIS Guide

The Dude is filling the sheet from the wikis and TARDIS Guide. His four new notes and a first batch looked up on the same sites are applied. After Chas's review, places a page only lists, without showing the Doctor there, are kept as leads, not entries. Script: `docs/research/guide_places_v1.py`.

## 25 December 2026, 12:33: the misspelled Dorium Maldovar, and a second batch

Bring Me the Head of Dorium Moldovar (BT-006426) is a mistyped copy of Bring Me the Head of Dorium Maldovar (BT-006361): retired, ID reserved. A second batch looked up on the wikis and TARDIS Guide is applied by the same script.

## 25 December 2026, 12:41: a third batch

The Dude asked for another batch. Fifteen stories are placed from TARDIS.wiki pages and from what the Doctors' biography pages in the Tardis Wiki say happens in each story. Where a page describes a setting without naming the world, the world is assumed and flagged. Script: `docs/research/guide_places_2_v1.py`.

## 25 December 2026, 12:55: Hidden Mysteries

Hidden Mysteries is the later name of the game launched as An Unlikely Heist. The Thirteenth Doctor's Hidden Mysteries entry (BT-005320) is retired; her scenes stay under An Unlikely Heist, still the name of the game's main story. The Tenth Doctor's entry stays, since he is in the game but no page says where. Script: `docs/research/hidden_mysteries_v1.py`.

## 25 December 2026, 13:53: a fourth batch

Twenty more entries are placed from TARDIS Guide, TARDIS.wiki and every Tardis Wiki page that mentions the story. Three use the earlier guidance that the Doctor's own TARDIS is a fair low-confidence inference. Settings described without a name are called "not named" and flagged. Script: `docs/research/guide_places_3_v1.py`.

## 25 December 2026, 13:59: Zygon and the Tenth Doctor

Only a scene from The Day of the Doctor: BT-005463 is retired, ID reserved.

## 25 December 2026, 14:03: Zygon

The same for the Twelfth Doctor webcast Zygon, a scene from The Zygon Invasion: BT-006343 is retired, ID reserved.

## 25 December 2026, 14:11: the sheet again, and a fifth batch

The Dude's new sheet notes: Worlds Collide (Thirteenth Doctor) is present-day Earth, and he finds no sign of the Fifteenth Doctor in it. Seventeen more entries are placed, eleven of them numbered Untitled entries or Wild Ride matched to their wiki pages. Four Untitled entries look like second copies of others; nothing is retired without his word. Script: `docs/research/guide_places_4_v1.py`.

## 25 December 2026, 14:22: five retired

Untitled 0018 is Wild Ride, 0032 is 0016, 0024 is 0008 and 0030 is 0014; and the Fifteenth Doctor is not in Worlds Collide. All five retired, IDs reserved. Script: `docs/research/duplicates_1422_v1.py`.

## 25 December 2026, 14:34: Mind Snatch

The Dude, from the strip itself: the main setting is the Doctor's cottage in Wales, 1976. Script: `docs/research/mind_snatch_v1.py`.

## 25 December 2026, 14:52: the 1994 Yearbook strips

The Dude found both Quinn and Howett strips in the Internet Archive copy. Seven Untitled entries are one gag panel, Grim Realisation of a Time Lord: one story, no setting. Doctor Who's Infamous Moments in History had no entry and is added, one scene for each Doctor and two for the Second. The strip gives the events; the years are from general history and assumed. Script: `docs/research/yearbook_1994_v1.py`.

## 25 December 2026, 15:26: The Brilliant Book 2012

The Dude sent the pages. Apply Within is set at Craig Owens's house in Colchester during Closing Time. The Lesson of the Unholy Water is set at a monastery well in the early 17th century. Script: `docs/research/brilliant_book_2012_v1.py`.

## 25 December 2026, 16:13: more of The Brilliant Book 2012

Tricky Dicky and Apply Within add nothing: both retired, IDs reserved. Three Months, Three Companions. (for a time Untitled 0031) fills in a little for Day of the Moon: Area 51, April to July 1969, placed just before it. Waving Through Time is placed from its page: Pinewood, 11 March 1968, with scenes in 1601 and 1066. Script: `docs/research/brilliant_book_2012_2_v1.py`.

## 25 December 2026, 16:21: Children in Need 2003

Some Doctors play The Weakest Link, so it goes on the Game Station, five years before the Ninth Doctor arrives in Bad Wolf: 200,095. Place and date are assumed. Script: `docs/research/children_in_need_2003_v1.py`.

## 25 December 2026, 16:29: Happy Families

December 1993, central London: the television studio. Script: `docs/research/happy_families_v1.py`.

## 25 December 2026, 16:35: The Appliance of Science

The planet Zanussi, a world of sentient washing machines, 1981. Script: `docs/research/appliance_of_science_v1.py`.

## 25 December 2026, 16:40: Radio Times

The Seventh Doctor advert: a beach on Earth, 1989. Script: `docs/research/radio_times_v1.py`.

## 25 December 2026, 17:11: adverts and webcasts

- On Through the 80's!: Australia, 1980, the Fourth Doctor and Romana II.
- The Final Battle: an older Leela outside the Capitol, late in the Time War, no Doctor. The Tardis Wiki has the Fourth Doctor in a short closing scene, so that scene is its own beat under him. Confirmed by The Dude, 17:35: the wiki is right.
- The Eleventh Doctor Returns: entirely in the TARDIS, possibly after The House of Masks.
- The Passenger (the trailer): England in the 2020s, an older Tegan, no Doctor.
- Who Is The Master?: Missy broadcasts to the Twelfth Doctor's TARDIS; he is out. The same entry, moved from the Tenth Doctor.
- Retired: The Ultimate Challenge (it is Search Out Space), Time Lord Style (two entries), We're Recruiting... (features), Fear is a Superpower (a scene from Death in Heaven); at 17:44, The TARDIS is landing just in time for Christmas! (an advert with nothing new).
- 17:41, The Lesson of the Unholy Water: the same place as The Rebel Flesh and The Almost People, St John's Monastery island.
- 17:54, The Story of Aladdin: the Crackerjack pantomime of 24 December 1974, with Terry Walsh as the Third Doctor. Borderline canon, but allowed: a BBC production with the regular stunt double. At 18:02: the setting is the pantomime itself, BBC Television Centre, London, 1974, on a Friday, not Aladdin's cave. The broadcast date was a Tuesday.

Script: `docs/research/adverts_and_webcasts_v1.py`.

## 25 December 2026, 18:15: Untitled 0019, and research on comics, short stories and audios

Untitled 0019 is another case of the Doctor working for the BBC: a BBC studio, London, 2024. The adventures only mentioned in other stories stay on the list for now; a way to place entries with no information at all comes last, once the numbers are down. Script: `docs/research/comics_shorts_audios_v1.py`.

## 25 December 2026, 18:30: eight doubles dropped

The Highwayman (Untitled 0020), The Prisoner Paradox (The Prison Paradox), Time Out of Mind (Holiday Special), Vampire Hurricane (Snowfall), Untitled 0025 (After Midnight and Before Midnight), Crucible and Firebreak (Cybergene), The Twilight Enclave (Fear of the Light). Script: `docs/research/eight_doubles_v1.py`.

## 25 December 2026, 19:00: carry on with the short stories

The Dude asked for the next batch, starting with Ten Days of Christmas. Script: `docs/research/ten_days_of_christmas_v1.py`.

## 25 December 2026, 20:48: Perfect Timing, both books

The Dude sent both Perfect Timing books. Nine of the ten Perfect Timing stories in the catalogue were read in full; Time Ruins is in neither book. The texts are private and not committed. Script: `docs/research/perfect_timing_texts_v1.py`.

## 25 December 2026, 20:58: three Thirteenth Doctor books

The Dude sent Ghost Town, Paper Moon, At Childhood's End, The Church on Ruby Road and Nine Lives. The first three correct our entries (`docs/research/thirteenth_doctor_books_v1.py`). The Church on Ruby Road agrees with ours. Nine Lives is an unofficial Shalka Doctor anthology and none of its stories are in the catalogue. The texts are private and not committed.

## 25 December 2026, 21:16 and 21:19: mistyped titles

The Dude found that Freedom of Death is Freedom or Death. A check of the other placeless entries for near-miss titles found two more doubles. He approved dropping all three: BT-005402 (Freedom of Death, held by BT-005374), BT-003226 (To Cut a Blade of Glass, held by BT-003209) and BT-002229 (The War of Words, held by BT-002485). Take a Bow is retitled Take a Bow (Tie). Momento Mori (BT-006490) and Moment Mori (BT-006486) may be one story; no source confirms it, so both stay.

## 25 December 2026, 21:27: same title, different story

The Dude asked for the suspected mix-ups to be checked, dates as well as places. 83 titles share a place or date across story entries. Most are one story in two forms and are correct. 39 entries are changed (`docs/research/same_title_mixups_v1.py`), nearly all because they had been matched by title to a different story. Two are left for a ruling: The Crossroads of Time, gamebook (BT-003587), and Doctor, Doctor, Doctor, Twelfth Doctor (BT-006364): no source found for either as a separate story.

## 25 December 2026, 21:41: the two left over

The Dude: there are no Seventh Doctor gamebooks, and the comic is the right Crossroads of Time, so BT-003587 is retired (held by BT-003586). He also pointed to Crossroads in Time, an unproduced Sixth Doctor and Mel audio: a rejected pitch with no plot or setting, not added. Doctor, Doctor, Doctor (BT-006364) is the 2016 LEGO Dimensions webcast, set on Brick Boulevard.

## 25 December 2026, 21:57: two passes on what is left

The Dude asked for the remaining entries with no place to be batched, checked twice each and reported. 80 were checked (the 12 "mentioned in" entries are left alone, as he asked). Pass one covered every wiki page that cites each story and the private library, for all 80. Pass two, the web, covered the 19 most likely. Eleven are placed (`docs/research/two_pass_places_v1.py`). Three look like copies of entries we already have and wait for his word: Secret of the Cybermen (BT-001315), The Big Dig (BT-001321) and Infinity (BT-002205).

## 26 December 2026, 07:47: copies dropped, and the untitled TV Comic strips

The Dude approved dropping three copies (Secret of the Cybermen, The Big Dig, Infinity for the Fourth Doctor) and explained that TV Comic printed its strips without titles, so guides named them differently. The checklist in DWM 63 and the Tardis Wiki between them give a strip for every weekly issue from 784 to 936, and the strips are in the private library. Seven real strips are corrected; The Kingdom Builders moves to the Third Doctor. Sixteen entries match no strip of their own and wait for his word.

The second pass on the remaining placeless entries is finished as far as the web allows: eleven more are placed (`docs/research/letters_and_tv_comic_v1.py`). One Night Only is the 2025 Fela Kuti novella; an earlier note said it was a different story, which was wrong.

## 26 December 2026, 08:00: sixteen TV Comic entries dropped

The Dude approved dropping the sixteen that match no strip of their own (`docs/research/tv_comic_phantoms_v1.py`): seven copies and nine found in no source. IDs stay reserved.

## 26 December 2026, 08:25: Third and Fourth Doctor strips

The Dude asked for the Third Doctor's strips to be checked the same way as the Second Doctor's, and warned that TV Comic reprinted stories with later Doctors. Checked against the checklists in DWM 64 to 66 and the Tardis Wiki (`docs/research/third_doctor_strips_v1.py`). Real strips now carry their own issues, settings and companions; The Planet of the Daleks (strip) and The Orb are added; the Fourth Doctor's reprints are kept. Nineteen entries that match no strip of their own wait for his word. Four leads from Chas's review of 08:36 are applied.

## 26 December 2026, 08:59: nineteen strip entries dropped

The Dude approved dropping the nineteen (`docs/research/third_doctor_phantoms_v1.py`): four clear copies, three that are most likely garbled copies (Doctor Who and the Doctor, The Unheard Music, The Mind-Snatchers), and twelve found in neither the DWM checklists nor the Tardis Wiki. IDs stay reserved. Trial of Fire takes the better place evidence of its dropped copy.

## 26 December 2026, 09:07: another pass on the entries with no place

The Dude asked for the research to go on. The 52 were read again on file and the likeliest looked up on the web (`docs/research/last_places_pass_v1.py`). One place comes from a review; four are assumptions and are flagged. 59 are left, 12 of them the "mentioned in" entries he asked to leave alone.

## 26 December 2026, 09:38 and 09:43: best guesses

The Dude set out a system for stories with nothing to place them: ask who is in it and where they usually are, when that Doctor was last near there, and what mood the Doctor is in. His examples: the Sixth Doctor fighting the Krotons, and the Twelfth Doctor looking back on his lives in Full Stop. All 59 entries with no place, the twelve "mentioned in" ones included, and Full Stop have been through it (`docs/research/best_guesses_v1.py`, list in `docs/research/best_guesses_v1.csv`). A guess has no confidence: it stays rated none, its place name ends in "(best guess)" and it carries the flag `best-guess` and its reason. Three turned out to have some evidence and are ordinary low, assumed places.

## 26 December 2026, 10:04: the Eyespider base chronology

The Dude pasted Eyespider's pages for the Second and Third Doctors, asked for them to be saved as the base chronology, and for our entries to be fitted to them: we should have everything on the list, and then some. Saved in `docs/eyespider_base_chronology/`. Thirteen entries moved and five added (`docs/research/eyespider_fit_v1.py`). Where the list and an earlier placing of ours disagree, the list wins; The Man in the Ion Mask therefore moves from after The Daemons to before The Forgotten, with its date ruling unchanged.
