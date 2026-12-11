# Multi-Doctor story rules (audio beats)

These rules say how to turn a multi-Doctor story into beats for the Phase 2 telemetry files. The worked example is *The Five Doctors*. The rules apply to every multi-Doctor audio story.

## 1. Which stories count

- The story must be on the Tardis wiki "List of multi-Doctor stories".
- Exclude the "Manifestation" section.
- *Zagreus* is an Eighth Doctor story only. The other Doctors, the Brigadier and the rest are holographic or memory avatars created by the TARDIS and the Doctor's mind, and are killed by Rassilon's sword in the end. Romana II, Leela, K9, Braxiatel and Rassilon are real. In general, a Doctor who appears only as an avatar, projection, hallucination or voiceover in the lead Doctor's mind or TARDIS does not count as a Doctor in the story.
- *Past Lives*, *The Artist at the End of Time*, *A Genius for War* and *Two's Company* are degeneration stories. They collapse to War Doctor rows.
- *The Lost Magic* is Twelfth Doctor only. *Master* (#49) is Seventh Doctor only.
- Sections such as Imposters, Lookalikes, Same incarnation and Memory do not make a story multi-Doctor.
- Each Doctor who really appears gets at least one entry in their own file.

## 2. One Doctor per beat

- A beat has no more than one Doctor. Two Doctors in the same place means two beats at the same location and date, one per Doctor.
- Beats are split by the usual Phase 2 rules: a new spatial band, a new period of one month or more, or a new planet or dimension. Any TARDIS or vortex travel is a new beat.
- A time scoop counts as travel, so being scooped starts a new beat.

## 3. Companion-only beats

- Notable solo moments for companions or other characters are beats too (for example Susan alone, or Sarah Jane and K9 alone in the story *The Five Doctors*).
- These beats have no Doctor. As in the main list, the main character goes in the Doctor column, and the beat is flagged as a companion timeline.
- Only notable solo moments get a beat. A character travelling to a meeting point is not enough, such as the Brigadier going to UNIT HQ from an unknown place just prior to the story *The Five Doctors*.

## 4. The companions column

- It lists only characters physically with that Doctor in that beat. It is not the story's whole cast.
- Every character in the cast_list.csv is tracked there, whether or not they are a true companion (allies, villains, vehicles and K9 included).
- Companions stay with their traditional Doctor unless the story shows them travelling with someone else. Once they travel together, they stay together for the rest of the story. Example: the Brigadier joins the Second Doctor in *The Five Doctors*. Unless they are explicitly separated. Example: The third Doctor and Sarah Jane are with Bessie in the story *The Five Doctors*, but by the time they meet up with the fifth Doctor, Bessie has been left behind.
- Phantoms and avatars are not tracked, even if some sources list them (Liz, Mike Yates, Jamie and Zoe in *The Five Doctors*, and the Brigadier and the other Doctors in *Zagreus*).
- Separate the names with a comma and a space. Use the cast list's dataset key (for example Brigadier, The Master, Jo Grant).

## 5. Lead Doctor and antagonists

- The lead Doctor is generally the latest Doctor in the story. Cross-check this against the range the story belongs to, and mark the choice as inferred when it is a guess.
- Antagonists and other non-companion characters are tagged with the lead Doctor's beats, unless the story clearly places them with another Doctor.

## 6. Untelevised or unseen follow-up

- If a story implies a return trip that is not shown (returning a companion home, going back to a location), it gets its own beat, marked untelevised.
- After such a return the Doctor travels on solo, unless the story says otherwise.
- A divergent timeline is a branch. Beats in the branch carry a branch id, and the branch's own stories follow it.

## 7. Dating and ordering

- Order beats by in-universe date, not by story order. The story order is kept in `seq` and in the notes.
- Gallifrey beats that happen at the same time share a date. Order them by how they overlap in the story.
- Gallifrey time follows the Doctor's age (about 2263 for the Fourth Doctor, 1963 for the First Doctor at about 400).
- If the setting is uncertain, use the previous beat's year for the same Doctor, and tag the note `year-chained`.
- Multi-Doctor stories for the Second Doctor mostly go in the Season 6B block, which follows *The War Games* and precedes his regeneration. See build_guide.md *Section 7.2 - The Second Doctor* for detailed reasoning.
- Multi-Doctor stories for the First Doctor mostly go during his excursion partway through the story *The Massacre* see build_guide.md *Section 7.1 - The First Doctor* for detailed reasoning.

## 8. Worked example: *The Five Doctors*

| Beat | Who | Where and when | Notes |
|---|---|---|---|
| a | Susan | Future London (uncertain) | Companion-only. Time scooped |
| b | First Doctor | Earth, during *The Massacre* | Time scooped |
| c | First Doctor, Susan | Gallifrey, Death Zone | |
| d | First Doctor, Susan | Susan's previous location | Untelevised return. The Doctor travels on solo |
| e | Second Doctor, Brigadier | UNIT HQ, 1983 | They meet there. Time scooped |
| f | Second Doctor, Brigadier | Gallifrey, Death Zone | |
| g | Second Doctor, Brigadier | UNIT HQ, 1983 | Untelevised return. The Doctor travels on solo |
| h | Sarah Jane, K9 Mark III | Probably Ealing, 1983 | Companion-only. Sarah Jane time scooped, K9 left behind |
| i | Third Doctor, Bessie | UK, UNIT era | Time scooped |
| j | Third Doctor, Sarah Jane, Bessie | Gallifrey, Death Zone | Bessie is left behind at some point |
| k | Third Doctor, Sarah Jane | Gallifrey, Death Zone | |
| l | Third Doctor, Sarah Jane | Sarah Jane's home, 1983 | Untelevised return. What happens to Bessie is unknown |
| m | Fourth Doctor, Romana II | Cambridge, 1979, during *Shada* | Time scooped |
| n | Fourth Doctor, Romana II | Time Eddy in the vortex | Between 1979 and Gallifrey time |
| o | Fourth Doctor, Romana II | Cambridge, 1979 | Untelevised return, creating a divergent timeline. The Eighth Doctor has *Shada* with Romana II and K9 Mark II in it |
| p | Fifth Doctor, Tegan, Turlough | Eye of Orion, alien world | The Doctor takes ill and goes to Gallifrey |
| q | Fifth Doctor, Tegan, Turlough, Borusa | Gallifrey, Panopticon | |
| r | Fifth Doctor, Tegan, Turlough, Borusa, The Master, Rassilon | Gallifrey, Death Zone | |

- Date order: b, i, m, o, e, h, g, l, a, d, p, n, then the Gallifrey beats.
- The Gallifrey beats (c, f, j, k, q, r) are roughly concurrent. j lines up with q, k lines up with r, and c and f span j and k as well as q and r.
- The Fifth Doctor leads, so The Master, Borusa and Rassilon are tagged with his beat.

## 9. Defaults when the source is thin

- Give each Doctor one beat at the shared location and date.
- Take the lead from the latest Doctor and the story's range.
- Mark everything inferred and tag the note `lead?` or `structure?`.
- Add a note saying which source would settle it.
