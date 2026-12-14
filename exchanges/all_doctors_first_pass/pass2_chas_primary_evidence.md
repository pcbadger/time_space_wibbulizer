# Pass 2 primary source evidence

Chas, 14 December 2026. PR #39 snapshot `457915d1070ed343f6b1cc2d88ffc251af6ba150`. Assignment export `pass2_assignments_v1.csv` assigns location, date and cast for `V2-WARDOC-0002` to Chas.

| Beat field | Before | Evidence and proposed handling |
| --- | --- | --- |
| Location | Planet Karn — Sisterhood Sanctuary, y 12.88, matched from beat 166 | The [official Eighth Doctor profile](https://www.doctorwho.tv/characters/eighth-doctor) locates the crash on Karn. The [official story listing](https://www.doctorwho.tv/stories/the-night-of-the-doctor) places the Sisterhood in the regeneration story. Planet corroborated. Keep the existing sanctuary qualifier and y as provisional pending a scene and coordinate check. |
| Date | 2462.91, shown as approximately 2463 CE, matched from beat 166 | The story listing gives 14 November 2013 as the premiere. Neither official page supplies a diegetic year. Keep the matched date provisional. |
| Cast | Friends and foes absent | The official story credits name Cass and Ohila. Cass matches the pinned cast list as Companion / Crew. Candidate friends value: Cass, story-level lead for the whole short. Ohila has no exact cast-list entry. No foes proposed. |

This is an evidence record. Populated fields: 0. Retain both beat IDs and existing data. Compare the scope of beat `166` before promoting the candidate. The wiki check for this beat remains open.

## Donor comparison, 14 December 2026

At the pinned #39 head, `data/doctor_09.json` includes both rows. Beat `166` is the titled War debut and has a Cass bandolier note and legacy `companions: Solo`. Its category is `mini`, while its master media says `Prose`. `V2-WARDOC-0002` is the TV listing, with no source IDs, and borrows the same date and coordinate from `166`. The shared fields therefore do not independently corroborate each other. Only the TV row has assignments in the pass 2 export. The official whole-short credits do not imply Cass was present at the War debut. Keep the Cass candidate scoped to the whole-short listing pending disposition review. Preserve both IDs, the legacy Solo value, and the existing date and location. No populated values in this update.

## Forged in Fire, 14 December 2026

The pinned assignment CSV assigns date, location and cast to Chas on each of the three rows below. I matched the audio titles and War Doctor to the [Big Finish release, About, chapters 1.1–1.3](https://www.bigfinish.com/releases/v/doctor-who-the-war-doctor-begins-forged-in-fire-2363). The June 2021 release date is publication metadata.

| Beat | Before | Evidence and disposition |
| --- | --- | --- |
| row1157, Light the Flame | Inferred unnamed location, y 12.42, year 2462, blank cast | Karn is a location candidate from the chapter synopsis. Check the episode or excerpt for the opening location and scope before assigning a coordinate. |
| row1158, Lion Hearts | Inferred unnamed location, y 12.42, year 2460, blank cast | Gallifrey is a reference to faction or origin in the synopsis. The mission setting remains unresolved. Biroc and Tamasan are named, but neither has an exact cast-list entry. |
| row1159, The Shadow Squad | Inferred unnamed location, y 12.42, year 2459, blank cast | Tamasan and the Dalek Time Strategist are chapter leads, with no exact cast-list entries under those names. No location established from the synopsis. |

The listing supplies no diegetic year for these chapters. I retain all three dates as inferred and keep coordinates and cast unchanged. These are source findings only, with zero populated fields.

## The Christmas Invasion novelisation, 14 December 2026

At the pinned PR #39 head, `V2-TENTHD-0005` is the Tenth Doctor prose listing. Both cast fields are blank; the assignment export gives its cast check to Chas. [Penguin's listing for Jenny T Colgan's novelisation, ISBN 9781787531369](https://www.penguin.co.uk/books/438242/doctor-who-the-christmas-invasion-by-jenny-colgan/9781787531369) explicitly names Rose Tyler and distinguishes the work as a novelisation. The listing is for the audio reading of that prose. Rose Tyler matches the pinned cast list (Companion / Crew). Proposed friends value: Rose Tyler as a story-level lead. Preserve blank foes until a cast-list match is supported. The synopsis supports Earth and Christmas Eve at story level; it does not establish the Powell Estate coordinate or a calendar year for this beat. Retain the existing donor location, y 1.28 and year 2006.985 as provisional. No populated fields in this evidence update.

## Tenth Doctor Adventures Volume Two, 14 December 2026

I checked the assigned rows against the merged first tranche (`1ad2d07`) and the [Big Finish release listing, About, episodes 2.1–2.3](https://www.bigfinish.com/releases/v/doctor-who-the-tenth-doctor-adventures-volume-02-1658). The release identifies Rose Tyler in all three adventures and its first synopsis explicitly names Jackie. Both names match the cast list as allies.

| Beat | Before | Candidate and remaining evidence |
| --- | --- | --- |
| row1030, Infamy of the Zaross | Both cast fields blank; inferred 1818 | Friends: Rose Tyler, Jackie Tyler, story-level. The Norwich setting is corroborated and is outside my assignment. No in-story year in the synopsis. |
| row1031, The Sword of the Chevalier | Both cast fields blank; inferred unnamed location at y 5.18 | Friends: Rose Tyler, story-level. The synopsis independently supports the existing 1791 year, which is outside my assignment. I found no precise setting in that synopsis. |
| row1032, Cold Vengeance | Both cast fields blank; inferred 2293 | Friends: Rose Tyler, story-level. The synopsis corroborates Coldstar, which is outside my assignment. No in-story year in the synopsis. |

All three cast checks are assigned to me. These are candidates for the first batch; no fill CSV or data field changed. Existing dates, coordinates and IDs are retained.

## Owner-supplied wiki exports, 14 December 2026

Checked against PR #40 head `497eb2442d1d7a127f49c2792cfcd2af666b70bc`. Raw XML stays outside Git.

| Export | SHA-256 | Main namespace pages | Other pages |
| --- | --- | ---: | ---: |
| Tardis-20261214094321.xml | `6a379c65154fbf99a169319d9199d38c5a0ab8a943336323678519644dab28c2` | 375 | 7 |
| Tardis-20261214094418.xml | `a9299210ce8c1c9574f62ce7a49ee73c97419271e2745ae119534079a7c76eed` | 128 | 3 |

All 513 page records carry a revision ID. Main namespace includes locations, games and related pages.

- **GL02-0001, Attack of the Graske.** Before: London, y=1, year 1883.2 flagged as a donor estimate. The video game page, revision [3867580](https://tardis.fandom.com/wiki/Special:PermanentLink/3867580), infobox `setting` and Plot, supports London 1883 for one sequence and lists modern Earth and Griffoth separately. The 1979 Rose drop-off is another time reference. Recommend reviewing a split and retaining the parent ID. Keep the existing date provisional at whole-beat scope. No cast fill from the generic Viewer or plot-only Rose reference.
- **V2-FIRSTD-0183 and V2-FIRSTD-0206 (Clive).** The location export's [Dido revision 3560902](https://tardis.fandom.com/wiki/Special:PermanentLink/3560902) explicitly cites the Rescue novelisation for planet identity. Its History section gives the crash as in or soon after 2493, without verifying the exact December day. [Xeros revision 3794011](https://tardis.fandom.com/wiki/Special:PermanentLink/3794011) cites the TV Space Museum for the museum on Xeros. The prose transfer and graph coordinate still require their own evidence. No applied changes.

## The Eternity Clock, 14 December 2026

`Tardis-20261214094418.xml`, [revision 3851104](https://tardis.fandom.com/wiki/Special:PermanentLink/3851104), setting, companions and Plot. Checked against PR #40 `acb7eb106f48ad2effcc2420ae2df651db899650`. The infobox and plot distinguish Stormcage 5145 and London phases in 1561, 1892, 2012 and 2106. River Song is a story-level cast candidate.

- `GL01-0031`: before, year 1995 inferred, unnamed location at y=3.62, blank cast. All three fields assigned to Chas, with no fill recorded. Mark for disposition reconciliation with the two existing episode beats before adding children or using a single year. Keep all IDs and values pending review.
- `GAME-11-ECa`: before, London labelled 1605/1892, y=1.56. Wiki supports 1561/1892 instead. `GAME-11-ECb`: before, 52nd century plot value 5146.5, y=11.96. Wiki gives 5145 for the Stormcage scene. Both IDs are outside this assignment export. Record these as discrepancies for independent game or walkthrough verification. No fill or coordinate change.
