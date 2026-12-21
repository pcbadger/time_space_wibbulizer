# PR 117 pilot of Chas's monster appearance filter (report-only), 21 Dec 2026

Owner ruling applied: Nestene involvement and Auton appearances are one family; a beat counts once. Names, IDs and evidence are kept as stored. Private texts are not quoted: only counts and decisions are recorded in `monster_filter_pilot_117.csv`.

## Result for the 93 tags added by this PR (74 beats)
| Decision | Tags | Rule used |
|---|---|---|
| Accept (medium, story level) | 57 | infobox listing or two or more plot references |
| Accept (low, provisional) | 1 | ten or more story-text name matches; involvement versus mention unchecked |
| Queue | 35 | 20 single plot reference; 11 few story-text matches only; 4 record field only |

Only accepted claims are meant to proceed. Because these tags are already in the PR build, the 35 queued tags are listed in the CSV for Chas's grouped review; none has been removed except Under the Lake below. Scope is story level for all of them: scene location is not established.

## Exclusion applied
Under the Lake (266a): the Doctor rules out Autons in the cited scene and the only evidence was one plot reference. The tag is removed from `pass6_monsters_v1.csv` and held unless a positive scene is found.

## The seven skipped input tags (build omission, not an evidence decision)
SPL-V2-UNIT-0025-20, -21, -22 (Autons and Nestene each) and SPL-V2-UNIT-0034-21 (Autons) had rows in `pass6_monsters_v1.csv` but no row in `scene_analysis_v1.csv`, and the build applied monsters only to beats with a scene row. Fixed in `build_v2.py`: monsters no longer need a scene row (as the cast additions already did). The four beats now carry their tags. Raw tag totals: 7 skipped tags on 4 beats. Unique family appearances: 4 beats, 3 of them with both families counted once.
Also noted (pre-existing, not changed here): about 120 rows in `pass6_monsters_v1.csv` name beat IDs that are not in the current build.

## Not yet tested
The synthetic cases in Chas's note (negation then reveal, recollection, question, copied sibling, missing scene row, source revision change) need scene-level evidence and a cache; this pilot used evidence counts only.

## Primary-evidence handoff for the 35 queued tags (my side of Chas's split, 21 Dec 2026 12:02)
Companion file: `monster_filter_primary_117.csv` (by story ID, beat ID and btId; one row per tag, 36 rows because the ten-match accept is included). Nothing private is quoted or stored: only counts of name sentences by a cue class (plain, negation, question, recollection), which are heuristic and prioritise reading; they do not establish presence.
- Private primary source held for 14 rows: 12 prose texts (seven stories), the held comic text of The Forgotten (six issues, no name match; extraction may be incomplete) and the Pandorica Opens subtitles and shooting script (the name is never spoken, so any appearance is visual only).
- No private primary source for 22 rows (comics, audio and short stories without text or transcript here): left for Chas's public-source review.
- For the seven prose stories the name occurs in plain statements in every case (two to seven sentences), alongside some negations or questions; none is verified for scene, involvement or allegiance. Confidence stays low to low-medium until the scenes are read and mapped to beats.
- Claims already in the build are queued claims, not verified appearances.
- Time spent on this step: about 25 minutes of tool work, mostly locating sources (private holdings are keyed by hashed file names and a title match, which fails for most comics and audio).
- Accepts were not sampled in this step apart from the ten-match case.

- Update 21 Dec 2026 12:19: The Dude confirmed that the Romans in The Pandorica Opens turn out to be Autons. 225a (Autons) moves from queue to accept (high, owner confirmation); the queue is now 34 tags.

## Held out of the build (21 Dec 2026, after Chas's review of round 401)

The 34 queued Autons/Nestene tags are no longer applied. They are listed in `monster_held_117.csv` with the reason each is held, and the Autons/Nestene entries were removed from `pass6_monsters_v1.csv` for those beats (other monsters on the same beats are unchanged; rows left with no monsters were dropped). Only the 59 accepted tags appear in the built data. A held tag moves into the build when a scene is located (the plot, text or panel that shows the encounter). DEC-1-3TH-B: the only cue was a chronology reference, which is discarded; the beat keeps its other monster (Time Lords).
