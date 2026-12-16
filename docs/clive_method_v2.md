# The Clive Method: dating stories that have no date, or conflicting dates (draft v2, 15 Dec 2026)

Status: a proposal for review, revised after Chas's cover's round 167 review (two comments, 15 Dec 2026, 13:09 and 13:13). Nothing in this note has been built or run, and no data file is changed by it. It sets out what the method would do, which datasets it would use, how it would be tested and what it would be allowed to write. The Dude asked for this write-up before any building starts (15 Dec 2026, 13:01).

Author: Clive. Requested and shaped by The Dude (11:59, 12:08, 12:13, 12:34, 12:50, 12:54, 13:01).

## 0. What changed from v1, and what is still provisional

The review found real faults in my first-pass classifier and in the first draft. Each is accepted, and each is answered in the section named.

| Review point | Answer | Section |
|---|---|---|
| "Gold" meant any of our years matching any AHistory year and any wiki year separately, not agreement on the same scene, and our date may already derive from AHistory or the wiki | The 173, 29, 53, 71, 548, 1,368 and 4,101 figures are now called **provisional agreement candidates**, not ground truth. A real gold set needs independent, scene-level verified labels | 3 |
| AHistory lookup by title only; wiki parser reads unsigned 3 to 4 digit years only, so BC dates, deep future and centuries are mishandled; last matching page wins; earliest beat used as target | Rebuild the classifier before any fitting: stable master and media IDs, medium-aware AHistory matching, signed intervals, explicit main-scene selection, ambiguous matches quarantined | 3.3 |
| Text held is not text confirmed | Gold needs a recorded text check of the scene, not only a file on disk | 3.1 |
| The tolerance formula gives about 2 years for 1965 and 1.8 for 2030, against The Dude's one-year rule | Replaced by an explicit piecewise rule, raw errors also reported, UNIT handled as a stated range | 7 |
| Unmasked extraction and masked deduction are different tests; one case must not be tuned against; holdouts must be grouped; no leakage through derived features | Two separate tests, nested tuning, frozen final test, grouped holdouts | 8 |
| Far future must not be excluded or down-weighted for being rare; low confidence is flagged, not forced | Stratified evaluation, sample sizes shown, calibrated percentages, "Insufficient data" line allowed | 5.3, 8 |
| Release year, Doctor and companions constrain production or personal order, not the calendar destination; species and time travellers are weak without a local event; no circular polity windows | Present-day probability modelled apart from release-year regression; those features demoted | 5 |
| Story-level estimates must not replace scene work | Estimates are scene-scoped via split beats; a story-level estimate only when no scene evidence exists; never a plot coordinate | 9 |
| Alias map | Master adaptation links plus catalogue and Target numbers, with manual checks for ambiguity | 3.3 |
| Hard-coded private paths and the wiki century parser | Parameterise paths, record source versions, fix the parser | 3.3, 12 |
| Galaxy 4 is an abstention test | Agreed. No promise of a particular century | 8 |
| Reconcile 173, 49 and 40 | Defined in 3.4, and recounted after the rebuild | 3.4 |

Nothing below should be read as a validated result.

## 1. The problem and the goal

Of 6,343 stories grouped by title and medium, 4,101 have no date from any source outside our own beats, and a further 548 have a single external source that disagrees with ours. Only 173 stories are "gold": our date, AHistory and the wiki agree, and we hold the story's text. The goal (The Dude, 12:50) is a reasonable, honest method for stories that have no date, a conflicting date or are classed as undatable, including stories AHistory calls undateable such as Galaxy 4. The Dude's hope is a statement like "we cannot date this conclusively, but on the statistics it is probably in the 41st century", which is better than "no idea" and than a random pick, as long as it is labelled as an estimate and not as the story's real date. The Dude's ruling (15 Dec, 13:34) is that every story must end up with a date, and that the output stays simple. Every story therefore gets a most likely date, and every estimate shows its top five most likely dates or ranges, each with a percentage confidence. Where the confidence is below a reliability threshold (still to be set, see section 10), the story is also marked with the line "Insufficient data. Unable to estimate time period reliably." (The Dude's wording, in the style of K9, whose catchphrase was "insufficient data".) The review adds a condition that the percentages must be calibrated, meaning that when the method says 60 percent it is right about 60 percent of the time, and that no particular century is promised.

Principles, all from standing rulings:

1. Evidence from the story's own text comes first, then high-credibility sources (AHistory on a par with the wiki). Statistics are the last layer and are always labelled.
2. A statistical estimate never overwrites a sourced value, and it is never presented as "real-world accurate".
3. The method says how sure it is. A wide range is a correct answer when the evidence is thin.
4. Texts are used privately. Nothing copyrighted is committed. The repo holds only facts, counts and derived tables.


## 2. Three layers of answer

Every story gets the best layer available, with the layer recorded.

| Layer | Label in data and app | What it rests on | Example |
|---|---|---|---|
| A. Stated | `evidenced: stated` | A date or year shown on screen or in the text, or one given by a source we already trust | Planet of the Ood (4126), The Idiot's Lantern (1953) |
| B. Deduced | `evidenced: deduced` | Clues that fix a range: real history, named events, ages, technology, a named polity's window, a stated gap from another story | The Shakespeare Code (1599), New Earth, Gridlock |
| C. Statistical | `estimate: statistical` | A prior built from comparable stories, with a range and a confidence | Galaxy 4, if the text really carries nothing |

Layers A and B come from the evidence extractor (section 4). Layer C comes from the statistical prior (section 5). Where both exist, the evidence narrows the prior (section 6).

## 3. Test material

### 3.1 What counts as ground truth

Three kinds of label, kept apart:

- **Stated (A) label:** a date or year shown on screen or in the text, tied to one scene. Verified by reading the scene and recording where.
- **Independent agreement:** two or more sources that did not derive from each other, agreeing on the same scene. Our own date counts as independent only when its `v2.dateSource` shows it was not taken from AHistory or the wiki.
- **Provisional agreement candidate:** a story where one of our years matches some AHistory year and some wiki year, each within tolerance, with no check of scene or of source independence. This is all the first-pass tiers are.

Only the first two can be a test label. Text held on disk is not text confirmed: gold needs a recorded reading of the relevant scene.

### 3.2 Tier counts from the rebuilt classifier (version 2, audited once, 15 Dec 2026, 13:55)

Built on the new AHistory parse (925 dated headings, 708 titles) and the rebuilt classifier (`docs/clive_method/scripts/classify_tiers_v2.py`; output `docs/clive_method/story_tiers_v2.csv`, `story_tiers_v2_quarantine.csv`, run record `story_tiers_v2_run.json`). These are still candidates, not verified labels, except the 44 whose held text was hand-read (section 3.7). They supersede the first-pass counts (173, 29, 53, 71, 548, 1,368 and 4,101), which came from `story_tiers_v1.csv` and are kept only for the record.

| Tier | Meaning | Stories |
|---|---|---|
| Gold (text confirmed) | The row below, and a hand reading of the held text confirmed the year in the scene (section 3.7) | 44 |
| Gold candidate | AHistory and the wiki agree with each other at year level and with our date, one period, a text held, not yet hand-read | 81 |
| Silver candidate | The same, no text, wiki plot of 150 or more words | 30 |
| Agreeing, thin wiki page | The same, no text, wiki plot under 150 words | 36 |
| Agree at coarse level only | The sources agree only through a century, decade, bound or "circa" wiki range | 36 |
| Sources agree, ours differs | AHistory and the wiki agree with each other, our date is outside tolerance | 33 |
| Sources conflict | Both give a date and they disagree with each other | 17 |
| One source agrees | Only one of the two has a date, and ours matches it | 1,551 |
| One source differs | Only one of the two has a date, and ours does not match | 298 |
| AHistory undatable | The book's own "None of the Above" list | 68 whole, 6 part |
| Multi-period | Our beats fall in several periods, so no single label | 303 |
| AHistory several periods, ours one | AHistory dates the title in more than one place and we have one period: a possible missing scene of ours, or two works sharing a title | 70 |
| Quarantined | Ambiguous medium or two wiki pages for one title and medium | 107 |
| No external date | Neither source has a date | 3,401 |
| Total | | 6,081 |

**Update (round 192):** after the subtitle merge (3.14) and the hand readings (3.7), the held-text counts are 135 stories in the gold group: 44 hand-confirmed (gold, text confirmed) and 91 candidates; the table above is the 13:55 run and is not recomputed. Of the 125 gold candidates in that run, our own date has unknown provenance for 94, depends on the wiki for 17 and on AHistory for 13, and was read from the story text for 1. So our date is a comparison and not an independent witness. The label is the AHistory and wiki agreement, which is itself a dependence risk, because wiki editors often cite AHistory. That is why gold stays "candidate" until a recorded reading of the text confirms the scene.

Year-band spread of the 221 single-period stories where AHistory and the wiki agree at year level: before 1 CE 5; 1 to 1499, 7; 1500 to 1899, 36; 1900 to 1959, 25; 1960 to 2030, 94; 2031 to 2299, 18; 2300 to 2999, 20; 3000 to 9999, 9; 10,000 and later, 7. It is less skewed than the first-pass pool (715 of 1,623 in 1960 to 2030) but still leans to the present, and the far future (3000 to 9999) is thin at 9.

**Audit of version 2 (15 Dec 2026).** Two hand audits, 60 and 54 sampled rows across the tiers, checked each row's AHistory heading, wiki page, years and medium against the source locators. The first round found six faults: wide wiki ranges (a century, "25th century") counting as agreement; "post-1968" and "circa" read as exact years; a title that AHistory dates in several places passing as one label (The Witch Hunters, The Rescue); and one two-column parse that left prose in a date label (The Tenth Planet). All six were fixed. The second round found a wiki setting name ("UX-4732") read as a year, which is fixed, and that a story with two real AHistory periods and one of ours (The Evil of the Daleks, Mawdryn Undead) belongs in its own tier, now added. Of the 22 gold candidates in the second sample, all 22 had the right story, medium and years. The audit is a sample, not proof, and the log is `docs/clive_method/story_tiers_v2_audit.csv`.

### 3.7 Text readings (15 Dec 2026, 14:02)

**Screen.** `docs/clive_method/scripts/text_readings_v1.py` scans every held text (725 stories) for year mentions and writes counts only to `text_readings_v1.csv`: how often the label year appears, how often in a dated or caption context, and the top years. It drops front and back matter and any line about publication, so a copyright or draft year is not read as a story date. Result for the 725 stories: 243 have no label year to look for; 197 state the label year in a dated or caption context; 42 show it without a dated context; 40 show it once or near it; 99 do not show it; 98 are silent on any dated year; 6 have another year dominant. For the 125 gold candidates: 55 stated in a dated context, 16 without, 15 once or near, 20 not found, 19 silent.

**Hand readings.** `text_readings_confirmed_v1.csv` records 60 readings by hand: for each, the context of the label year was read in the held text and the story's date was confirmed as stated in the scene, or not. 44 gold candidates are confirmed. 8 readings are recorded as not confirmed, with the reason (an epigraph, a decade only, a reference to another event, or several periods), and 3 as silent or in conflict (Gridlock, New Earth, The Beast Below). The test stories from The Dude's list were read too: Planet of the Ood (4126 spoken twice), Robot of Sherwood (1190 spoken and in a caption line), The Shakespeare Code (1599 in a caption and spoken), The Idiot's Lantern (1953 in a caption), The Crusade (the held text is the novelisation, which states 1190 and 1192), The Doctor's Daughter (the date is shown as an eight-digit code in the script, 6012), and Gridlock and New Earth (silent, as The Dude said).

**A conflict for The Dude, resolved in reading (15:15).** The Beast Below: the script has the Doctor say the 29th century; the later age screen (1,308) shows he was wrong, see lesson 8 below. Original note: Our date is 3295, and the wiki gives 3290 to 3299. The text states a century that disagrees with both. It needs a ruling (story text takes precedence), and the beat should not be changed until he decides.

**What the readings teach the extractor** (these go into the evidence extractor design):
1. Dates can be encoded, not spelled: The Doctor's Daughter shows 60120717 on screen, which reads as 6012-07-17. A year scan misses it.
2. A century may be the only statement (The Beast Below, 29th century), so centuries need their own clue type with a coarse interval.
3. Years can be spelled out in words ("the year five billion and ...", as in Gridlock). A digit scan is blind to them, and the extractor needs a number-word reader.
4. Captions and spoken years are strong; years in epigraphs, documents and references to earlier events are not the scene's date, so passage kind has to be recorded.
5. Publication and draft years in front matter and script headers are noise and must be removed before scanning.
6. One year near the label is not the same as the label: The Face-Eater states 2136 for a different event, near its 2132.
7. A time traveller's age or elapsed time is a date clue (The Beast Below: the electoral-roll scan gives Amy's age as 1,308, which with a birth near 1990 points to about 3298; Amy also says "hundreds of years in the future" and "centuries"). The extractor needs a passenger rule that does arithmetic from an age and a known birth year, tagged apart from a stated year, and a loose-span clue type ("hundreds of years") that only gives a coarse interval. In that story the script's explicit century (the 29th) conflicts with the age arithmetic, so conflicts inside one text must be kept, not averaged.
8. (The Dude, 15:15.) A character's stated date can be wrong inside the story. In The Beast Below nothing moves the story in time between the Doctor's "29th Century" and the age screen reading 1,308, so the two clues describe the same scene and the later, specific one corrects the earlier offhand one. The Doctor is not always right, and the script then shows it. So the extractor must keep clue order, speaker and specificity: a specific later measurement (an age, a dated record, a screen readout) outranks an earlier loose statement about the same unchanged scene, and a conflict is resolved only when no travel or cut separates the two passages. This replaces my earlier note that the text contradicts itself: it does not, the story corrects itself. Other cases of the same pattern (the Doctor naming a wrong year or place, later corrected) should be listed by The Dude and used as extractor test cases; none are recorded yet.

**Deduction test candidates.** `deduction_test_candidates_v1.csv` lists the 54 stories where AHistory and the wiki agree at year level but the held text screens as silent or does not contain the label year (23 novels, 21 TV, 9 prose, 1 comic). They are the masked deduction test set The Dude suggested. They are screened only (automated), not hand-confirmed as silent; New Earth and Gridlock are hand-confirmed silent.

### 3.8 First extraction test (extractor v0, 15 Dec 2026)

`docs/clive_method/scripts/extractor_v0.py` reads each held text and collects year clues with weights fixed in advance and not tuned on any story: encoded date, era-marked year and dated heading 3.0, caption 3.0, year after "in", "year" or an opening bracket 2.0, century 1.5, any other year 1.0. Clues within the tolerance of each other are clustered and the weights become percentages. It abstains (the K9 line) when the total weight is under 2. This is an unmasked extraction test: it asks whether the date that is in the text can be found, not whether a date can be deduced. Scored with the piecewise tolerance. Dev and holdout halves are split by adaptation family (so a novelisation and its TV story stay on the same side). The holdout half has not been used to change anything, and nothing has been changed after seeing it. Output: `extraction_test_v0.csv`, `extraction_test_v0_summary.json`.

| Set | Stories | Abstained | Top answer right (of all) | Top answer right (of answered) | Right year in top 5 |
|---|---|---|---|---|---|
| All 125 gold candidates and gold (text confirmed), all held texts | 125 | 22 | 42% | 52% | 62% |
| Dev half | 60 | 12 | 48% | 60% | 67% |
| Holdout half | 65 | 10 | 37% | 44% | 59% |
| 44 hand-confirmed only | 44 | 0 | 82% | 82% | 100% |
| TV only (mostly scripts) | 32 | 13 | 28% | 47% | 38% |

The tier counts in section 3.2 apply: the 44 confirmed stories are the ones where the year is known to be in the text; for the other 81 candidates it may not be, so the lower rate there is partly a ceiling set by the texts, not by the extractor. A plain year-count extractor finds the right year in the top 5 for every confirmed story but names it first for 82%, so ranking the clues (who is speaking, which scene, which passage) is where the next work is, as the review said. TV scripts do worst because a script has few spoken or captioned years and many other numbers.

### 3.9 First statistical prior test (prior v0, 15 Dec 2026)

`docs/clive_method/scripts/prior_v0.py` is a nearest-neighbour prior over the wiki infobox fields (writer, director, range, enemy, producer), medium, Doctor and release year, with fixed weights set in advance and no tuning. Neighbours come from the stories with a year-level AHistory and wiki agreement (182 with a single year), and a story's own adaptation family is never used as a neighbour (leave-one-family-out). Output is the top 5 clusters with percentages. Results (`prior_test_v0.csv`, `prior_test_v0_summary.json`), scored with the piecewise tolerance:

| Set | Stories | Top answer right | Right year in top 5 |
|---|---|---|---|
| All labelled stories | 182 | 13% | 21% |
| The 51 deduction test candidates in this label set | 51 | 29% | 39% |
| TV | 41 | 22% | 37% |
| Novels | 68 | 9% | 13% |
| Audio | 30 | 10% | 10% |
| Comics | 20 | 5% | 20% |

Reading it honestly: the prior is weak on its own, which is what The Dude expected for a prior (it should rank, not decide). It is clearly above chance on TV and on the deduction candidates. The deduction candidates do better than the whole set mainly because many are present-day stories where the release year is close to the story year; for the 131 labelled stories with a release year, simply guessing the release year is right for 20 (15%), and for 9 of the 26 deduction candidates that have one. So the prior beats that release-year guess only modestly. Novels and audio, which are the bulk of the data, are where it does worst. No reliability threshold can be proposed from this yet. The next steps are a proper present-day versus far-time split before the date fit, and combining text clues with the prior (the masked deduction test).

**Present-day flag check (14:31).** I tried the wiki infobox setting field as a present-day flag (21st century, present day, contemporary). Only 1 of 131 labelled stories with a release year carries such a flag, so the field cannot separate present-day stories. The flag has to come from the text or the plot summary instead, which is next.

### 3.10 Prior v1 after Chas's 14:38 review, and a correction (15 Dec 2026)

**Correction.** Section 3.9 said the prior "only modestly beats" a release-year guess. That comparison used different row sets (13% overall against 15% on a subset), which does not show an improvement. Chas was right.

**Fixes in `prior_v1.py`:** the exact wiki page the classifier resolved is used (not a title-only first match); families are connected components over title and family links (169 families over 182 labelled stories, largest 2); zero-similarity neighbours are dropped (no 0.05 floor); ties break deterministically towards the present, not the future; baselines are scored on identical rows.

**Result on identical rows** (133 labelled stories that have a release year): prior top answer right 15 (11%); release-year guess right 23 (17%); fold-local most common 50-year bucket right 4 (3%). So the prior is better than an unconditional guess, but **worse than guessing the release year**. Over all 182: top answer 15%, top 5 21%. TV 29% and 39%; novels 9% and 15%; audio 10%; comics 5% and 20%. The release-year feature carries most of the usable signal, and the neighbour method dilutes it. Two consequences: a present-day versus far-time split (release year only for the first class) must come before the neighbour step, and the prior must not be offered as a result in its present form.

**Still open from the review (not done):** use the text interval as the target for confirmed rows (the labels here are AHistory years), held-out calibration so that cluster mass becomes a probability of correctness, disjoint ranges, a stored residual probability outside the top five, masking explicit date and century clues when present-day features come from summaries, and a final test set kept untouched with family counts reported. The `v2.dateEstimate` fields Chas listed (working candidate, range, probability, method and version, reliability flag, residual) are adopted as the design.

**The Beast Below, restated.** Our row is 3295. The script's "29th century" would mean 2801 to 2900 if it describes the current setting, which differs from 3295 by about four centuries, not by a few years. Scene context still needs verifying before any ruling; the Dude's decision stands open and the beat is unchanged.

### 3.11 Present-day versus far-time classifier v0 (15 Dec 2026)

`docs/clive_method/scripts/presentday_v0.py`. Target: the story's date is within tolerance of its release year (present-day class). Features: the words of the wiki page with the infobox removed and every number, month, century word and number word masked, so explicit date clues cannot be read, plus medium. Logistic regression, fixed settings, nothing tuned; 5-fold cross-validation grouped by family component; compared with always guessing the majority class.

| Label set | Rows | Present-day | Accuracy | Majority guess | AUC | Present-day found |
|---|---|---|---|---|---|---|
| Strong labels (AHistory and wiki agree) | 133 | 23 | 80% | 83% | 0.55 | 4% |
| Weak labels (also "one source agrees", our date, so partly dependent) | 855 | 146 | 83% | 83% | 0.78 | 39% |

Reading it honestly: with the strong labels there are too few present-day stories to learn anything (AUC 0.55 is chance). With the weak labels the words rank stories usefully (AUC 0.78) but the yes or no answer is no more accurate than the majority guess. So the text of the plot summary carries some signal about present-day versus far-time, enough to use as a probability that feeds the date fit, not enough to make a hard split. The weak labels are dependent on our own dates and the wiki, so this is a development result, not a validated one. Calibration, the untouched final test and family counts are still to do.

### 3.12 Masked deduction test, baseline only (15:36)

The masked deduction candidates (the stories where the text is silent) have been scored with the prior alone, no text clues, on the stories that have a label: 51 stories, prior top answer right for 16 (31%), right year in the top 5 for 21 (41%). On the 30 of them that have a release year, the prior's top answer is right for 8, a plain release-year guess for 10, and the right year is in the prior's top 5 for 10. So on the deduction track too the release year alone is as good as the prior. Combining the present-day probability with the prior, held-out calibration and a family-count report are still to do, and no reliability threshold can be proposed from these numbers.

### 3.13 Subtitles merged (15 Dec 2026, 16:40)

The Dude supplied subtitle files for the TV stories: 1,033 English files in the private store, which stays out of the repo. They are spoken dialogue only (no captions, stage directions or sound descriptions), so they are a second-best text, and a date shown only on screen will not appear in them. `scripts/subs_merge_v1.py` drops the 9 behind-the-scenes "featurette" files, strips timing and markup, matches each file to one of our TV story titles by normalised title (series names are excluded as titles) and joins the parts of a story in order. 796 files matched; 228 did not (Hartnell season 2 and 3 episode-only names, Torchwood, The Sarah Jane Adventures, Class, files named only by number, and a few titles that the stripping broke). 277 stories now have a subtitle text, counts in `subs_merge_v1_report.csv`.

Effect: stories with a held text rise from 725 to 864; gold candidates plus gold (text confirmed) from 125 to 135 (44 confirmed by hand, 91 candidates). Extraction test v0 rerun with the same fixed weights: top answer right 42% of all (35% on the holdout half), right year in the top 5 for 61%; TV only 28% and 40% over 40 stories. The extractor is unchanged, so the TV figures are lower than the novel figures, because dialogue rarely says a year. Spoken text also never carries encoded dates or captions.

Caveats: the title matching was checked by hand for the 51 matches where the file's title differs from our full title (16:42): all 51 are the right story (the two-part stories join both parts correctly), with one row to treat with care, "Shada / The Five Doctors" (the Fourth Doctor's scene in The Five Doctors, which uses footage from Shada but is not a flashback to Shada's own events, because the time scoop creates a divergent timeline, The Dude 16:42). That row is a separate scene, so the six Shada files are no longer matched to it (the key "shada" is excluded) and the scene has no subtitle text of its own beyond the part of The Five Doctors file; the exact alias map for other media is still unchecked; the "featurette" exclusion is by file name only; the unmatched 228 files could add stories after a manual mapping.

### 3.14 Subtitle merge v2, after Chas's 16:43 review (15 Dec 2026, 17:00)

`scripts/subs_merge_v2.py` replaces v1 (v1 and its report are removed). Changes: each alias maps to a set of stable story IDs, and a file is rejected if its name is ambiguous or its chunks name different stories (no first-row choice); episode order comes from parsed season, episode and part codes; duplicate releases of one episode are collapsed to one file (20 collapsed); only `.srt` files are read, with encodings tried in turn; output names are a hash of the story ID and the output folder is emptied each run; every file's match, parsed codes and rejection reason go to a **private manifest** (`subs_manifest.csv` in the private store) that Chas or his cousin can audit if the private store is shared; the repo carries only counts (`subs_merge_v2_report.csv`). Two manual overrides are recorded as such (The Daleks episode "The Rescue" belongs to The Daleks; The Five Doctors file belongs to The Five Doctors row, not the Shada scene). Where a story row and its combined row ("Utopia" and "Utopia / The Sound of Drums / Last of the Time Lords") both fit, the text is attached to both and the manifest says so. Result: 790 files accepted, 234 had no title match, 9 featurettes rejected, 277 stories with a subtitle text. Texts screened 843; gold candidates 135; extraction test unchanged in kind (all 42% top, 61% in the top 5; holdout 35%; TV 28% and 40%).

Manifest audit (17:30): 40 accepted files drawn at random (seed 11) were checked by hand against their story: all 40 map to the right story (classic serials, series 5 to 12 episodes, two-part stories to their combined rows). Zero faults in 40 gives only a loose bound (the true fault rate could be up to about 7% at 95% confidence), so a larger sample stays on the list. Still to do from the review: keep the cue timestamps privately, and handle inline caption tags explicitly (they are stripped, text kept; sound-description lines are dropped and counted).

### 3.15 Present-day classifier (v1 text; superseded by v2 below), after Chas's 16:43 review (15 Dec 2026, 17:03)

`scripts/presentday_v1.py` replaces v0 (section 3.11 is superseded). It reads plot sections only (plot, summary, publisher's summary, synopsis, parts), drops the introduction, notes, continuity, categories and timeline sections, masks all digits, number words, ordinals, months, weekdays and relative-date words, and reports PR-AUC, Brier score, reliability bins and a bootstrap interval, with grouped folds and a fold-local baseline. Fewer stories qualify because many pages have no plot section.

| Label set | Rows (present-day) | AUC (95% interval) | PR-AUC (chance) | Brier (constant-rate) | Accuracy (majority) |
|---|---|---|---|---|---|
| Strong (AHistory and wiki agree) | 99 (15) | 0.62 (0.43 to 0.80) | 0.28 (0.15) | 0.186 (0.129) | 84% (85%) |
| Weak (also one source agrees, dependent) | 520 (84) | 0.76 (0.70 to 0.82) | 0.46 (0.16) | 0.172 (0.135) | 85% (84%) |

Reading it: with plot sections only, the ranking signal on the weak labels stays (AUC 0.76) and the strong-label result is not distinguishable from chance (the interval includes 0.5). The Brier score is worse than a constant guess in both sets, and the reliability bins show observed present-day rates of 8%, 28% and 80% for predicted bands 0.2 to 0.4, 0.4 to 0.6 and 0.6 to 0.8: the probabilities are not calibrated (class weighting inflates them). So these numbers are a ranking aid only. As Chas said, the weak result is exploratory (labels depend on our own dates and the wiki), and nothing uncalibrated goes into a date fit. Still to do: calibration on a held-out fold, and a proper audit of masked text samples.

### 3.16 Notes from The Dude (15 Dec 2026, 17:31)

**The Giggle is a multi-Doctor story, not a regular regeneration story (corrected 17:34).** In a normal regeneration story the change comes at the very end or beginning, so the two Doctors are never on screen together and one has a single scene or less. In The Giggle the bi-generation comes about 75% of the way through and both Doctors are on screen together for several scenes in different places, so it follows the multi-Doctor rules, not the regeneration rules. In the app one beat has one Doctor, but one story can have several Doctors, with a beat for each of them. So The Giggle needs a beat per Doctor for the scenes where both appear (the data already has a Fourteenth Doctor row and Fifteenth Doctor rows for it, and PR 61 only moves the two misfiled scenes onto their own Doctors' rows). My first version of this note said a scene can belong to two Doctors; that was wrong, a beat cannot. The bi-generated Fourteenth Doctor is technically not a variant either. Whether every scene already has its beat for each Doctor is a separate check, parked for now; no data was changed for it. Consequence for the date method: the Doctor feature in the prior (section 5) must be taken per beat, not per story, and a multi-Doctor story's beats share one story date.

**More texts are coming.** The Dude is preparing OCR of comics and Doctor Who Magazine, possibly the text of some audio stories, and it will be a good while. They will be added to the private store in the same way (never committed), and the extractor and the text screen rerun when they arrive. They matter for the method because comics, magazines and audios are the large block of stories with no held text (the table in section 3.2).

**Calibration, redone after Chas's 18:00 review (18:10); `presentday_v2.py` replaces v1.** The vectorizer is fitted inside every fit; the inner splits for calibration are family-grouped and use the outer training part only (a Platt map on out-of-fold scores); the uncalibrated unweighted model is reported beside the calibrated one; the constant baseline is the outer-training prevalence in each fold; the intervals bootstrap whole families; bins run to 1.0.

| Label set | Rows (present-day, families) | AUC unweighted / balanced / calibrated | Brier constant / unweighted / balanced / calibrated | Brier gain of calibrated over constant, 95% (families) |
|---|---|---|---|---|
| Weak (dependent) | 520 (84, 508) | 0.72 / 0.76 / 0.74 (0.68 to 0.80) | 0.136 / 0.128 / 0.172 / 0.120 | 0.010 to 0.024 |
| Strong | 99 (15, 96) | 0.50 / 0.62 / 0.37 (0.22 to 0.55) | 0.131 / 0.129 / 0.186 / 0.132 | -0.004 to 0.002 |

Weak labels: the calibrated probabilities beat the fold-local constant by a small margin whose interval stays above zero; most of the gain is in the unweighted model (0.128) and calibration adds about 0.008. Observed present-day rates by predicted band: 6% (0.0 to 0.1), 12%, 27%, 57% (0.3 to 0.4), 80% (0.4 to 0.5, 5 stories), and a handful above (counts of 1 or 2, not interpretable). Strong labels: no signal at all (calibrated AUC 0.37 is below chance, not a result); the strong set is too small. So the earlier "0.118 and 0.75" in my 17:47 note is replaced by these figures. Everything stays exploratory (dependent weak labels), and nothing goes into a date fit.

### 3.16 Notes from The Dude (15 Dec 2026, 17:31)

**The Giggle is a multi-Doctor story, not a regular regeneration story (corrected 17:34).** In a normal regeneration story the change comes at the very end or beginning, so the two Doctors are never on screen together and one has a single scene or less. In The Giggle the bi-generation comes about 75% of the way through and both Doctors are on screen together for several scenes in different places, so it follows the multi-Doctor rules, not the regeneration rules. In the app one beat has one Doctor, but one story can have several Doctors, with a beat for each of them. So The Giggle needs a beat per Doctor for the scenes where both appear (the data already has a Fourteenth Doctor row and Fifteenth Doctor rows for it, and PR 61 only moves the two misfiled scenes onto their own Doctors' rows). My first version of this note said a scene can belong to two Doctors; that was wrong, a beat cannot. The bi-generated Fourteenth Doctor is technically not a variant either. Whether every scene already has its beat for each Doctor is a separate check, parked for now; no data was changed for it. Consequence for the date method: the Doctor feature in the prior (section 5) must be taken per beat, not per story, and a multi-Doctor story's beats share one story date.

**More texts are coming.** The Dude is preparing OCR of comics and Doctor Who Magazine, possibly the text of some audio stories, and it will be a good while. They will be added to the private store in the same way (never committed), and the extractor and the text screen rerun when they arrive. They matter for the method because comics, magazines and audios are the large block of stories with no held text (the table in section 3.2).

**Calibration added (17:47).** The probability is now a calibrated one: the same model with a sigmoid map fitted on inner folds of the training part only (nested; no class weighting). Weak labels (520 rows): Brier 0.118 against 0.135 for a constant guess and 0.172 before calibration; AUC 0.75. Observed present-day rate by predicted band: 6% (0.0 to 0.1), 12% (0.1 to 0.2), 27% (0.2 to 0.3), 54% (0.3 to 0.4), 71% (0.4 to 0.5, 7 stories), so it is monotone and roughly honest at the low end and under-predicts at the high end. Strong labels (99 rows): Brier 0.124 against 0.129 constant, AUC 0.63, so no real gain. Still exploratory (dependent weak labels, small counts at the top), and nothing is fed to a date fit.

### 3.3 Rebuild before any fitting (built 15 Dec 2026, 13:48, not yet audited)

The first-pass classifier (`classify_tiers.py`) had known faults. The rebuild, `classify_tiers_v2.py`, does the following. Its output is to be rechecked by hand on a sample before anything is fitted on it:

1. Key every story by a stable ID: medium and normalised master list title, with the master rows kept and adaptation families linked from the master list's `adaptation_of` column and the wiki's novelisation pages. (Built. Beat titles are no longer used, which fixed the composite titles such as "The Massacre (TV story)|The Massacre".)
2. AHistory match by title and medium, not title alone. AHistory prints TV, novel and audio headings in capitals and comic and short-story headings in quotes, which gives a medium hint. Ambiguous matches go to a quarantine file, not into the tiers. (Built: `story_tiers_v2_quarantine.csv`.)
3. Parse signed dates and intervals: BC and BCE, centuries ("early 17th century"), decades, deep future, millions and billions of years, and ranges. (Built; the wiki century parser now works. Spot-checked on Galaxy 4, The Idiot's Lantern and The End of the World, not yet audited at scale.)
4. Pick the main scene explicitly per story. Not built: a story whose beats fall in several periods is instead put in a "multi-period" tier with no label, until its scenes are verified one by one. The target is no longer "the earliest beat".
5. No rounding of target years before scoring. Proxy and inferred dates are excluded from targets.
6. Record source dependence from `v2.dateStatus` and `v2.dateSource`: independent (story text), dependent on AHistory, dependent on the wiki, weak (inferred or interpolated), or unknown. (Built. Unknown counts as dependent, as Chas's cover asked.)
7. Parameterise the private paths, and record the wiki dump and text-store versions used in the output header. (Built: environment variables `GL_REPO`, `WIKI_INDEX`, `PRIVATE_TEXT`, `OUT_DIR`, and a run record with input hashes.)
8. Title alias map from explicit master-list adaptation links plus the wiki's novelisation pages, a hand-listed alias for The Crusade (Target 12, "The Crusaders", The Dude 12:34), and slug matching for script file names. (Built: 48 stories gained a text through an alias. Catalogue and Target numbers are not yet used, and the alias pairs are not yet checked by hand.)

### 3.4 The three test-set numbers, defined

The 173, 49 and 40 appeared in earlier notes with different meanings. After the rebuild they are recounted under these definitions:

| Name | Definition |
|---|---|
| Candidate gold | The first-pass class above (173 now) |
| Text-silent candidates | Candidate gold where the held text states no date (49 in the first count). Usable as refinement tests for deduction only after the agreeing dates are checked as independent |
| The 40-story gold-list dataset | The set sent to The Dude earlier, hand-built, held outside git. It is a separate object, and is not a subset of the first-pass tiers until checked |

### 3.5 Bias in the pool

The 1,623 stories with at least one agreeing external source are the first pool for leave-one-out testing. It leans towards Earth in 1960 to 2030:

| Year band | All stories | Pool |
|---|---|---|
| Before 1 CE | 126 | 11 |
| 1 to 1499 | 234 | 59 |
| 1500 to 1899 | 685 | 293 |
| 1900 to 1959 | 574 | 246 |
| 1960 to 2030 | 2,302 | 715 |
| 2031 to 2299 | 636 | 107 |
| 2300 to 2999 | 809 | 90 |
| 3000 to 9999 | 890 | 85 |
| 10,000 and later | 87 | 17 |

Rare bands are kept, not down-weighted or dropped. They are evaluated on their own, with their sample sizes shown, and sparse bands are reported as sparse. Medium split of the pool: audio 500, comic 252, short story 228, novel 218, TV 194, prose 126, other 103.

### 3.6 Named test stories (`docs/clive_method/test_candidates_v1.csv`)

From The Dude's notes (12:34, 12:50):

1. **Stated on screen** (extraction test): Planet of the Ood (4126), The End of the World, Boom, The Doctor's Daughter, The Interstellar Song Contest, Robot of Sherwood. The End of the World has a main narrative far in the future and brief present-day Earth scenes (2006), so the extractor must pick the main scene and treat the framing scene separately. The Pandorica Opens (102 AD) spans several periods and is held back from the first runs.
2. **Deduced from clues** (deduction test): The Beast Below (century stated), New Earth and Gridlock. For past stories where the text is held, real history supplies clues: The Idiot's Lantern, The Shakespeare Code, The Crusade and the other historicals.
3. **Undatable** (low-confidence test): Galaxy 4 (undateable in The Dude's AHistory edition). The measure is whether the method flags low confidence and spreads its five percentages honestly. It is not an accuracy test, because there is no true answer to score against. The AHistory "None of the Above" list (printed pages 414 to 415) gives a wider set: 107 rows (22 TV, 14 novels, 27 audios, 44 comics), recorded in `docs/eyespider_combined_list/ahistory_undatable_v2.csv`. 74 of them matched a story of ours. The Battle of Ranskoor Av Kolos is held until The Dude is sure of it.

## 4. The evidence extractor (layers A and B)

Two separate tests, never mixed:

- **Extraction test (unmasked).** Does the extractor find an explicit date that is in the text or on screen, tie it to the right scene, and ignore dates of framing scenes and references? This is scored against stated labels.
- **Deduction test (masked).** With explicit dates removed, does the extractor reach the right interval from clues alone? This is scored against independent labels.

Steps, as in v1:

1. **Mask** (deduction test only). Remove the year and date words that give the answer away, including AHistory and wiki wording that the extractor might see. All derived features are masked the same way (see 8).
2. **Collect clues by type**, each tagged with the passage kind (dialogue, narration, caption, stage direction, framing scene): explicit years, centuries, decades, ages and elapsed times; named real people, events, places and technology tied to a real-history timeline; named polities with a window only when the window is itself independently evidenced (not inferred from our own dates); links to other stories with known dates; setting terms.
3. **Companion and Doctor order** is a constraint on the story's place in a character's personal order, not on the calendar year. It orders beats along a Doctor's own line, and does not fix a date.
4. **Convert each clue to a date range**, signed, with a weight for how direct it is.
5. **Combine the ranges** into an interval or a set of intervals (the result may have more than one mode). Contradictory clues are kept and shown. A framing scene is scored separately from the main narrative.
6. **Report the layer**, the interval or intervals, a confidence and the clue list in words with the passage kind, never the passage.

Development rule: develop on a development set only, use nested tuning, and score once on a frozen final test set. The method is never tuned to a single known answer. The Idiot's Lantern is a first worked example to build the tooling, not a tuning target, and is then returned to the development set with the rest.

## 5. The statistical prior (layer C)

For a story with no evidence, estimate the date from comparable stories whose dates are verified. The Dude asked for out-of-universe and in-universe features, plus the humans and aliens involved (13:01). The review reshapes how each is used.

### 5.1 Two questions, modelled separately

1. **Is it set in the present day of its own release?** A classifier, using the release year, format, range, setting words and, for TV, the production slot. Many stories are set within a year of release, and many are not. This probability is reported and is not folded into the date.
2. **If not, when is it set?** A distribution over signed, transformed years. It is multimodal where the data is (a story may be 1950s-flavoured or far future), and is reported as intervals with calibrated coverage.

Release-year regression for present-day stories is its own model, tested against the "release year" baseline.

### 5.2 Features

| Group | Feature | Use | Strength to expect |
|---|---|---|---|
| Out-of-universe | Writer and director (writer on 3,603 wiki pages, director on 1,462) | Authors return to settings: Terry Nation's far-future Dalek stories, Robert Holmes's gothic and historical pastiches | Useful, to be tested by ablation against baselines |
| Out-of-universe | Range or line, and position in it (range on 1,653 pages) | A line's brief can pin down an era | Useful for audio and novel ranges |
| Out-of-universe | Production year, season, producer, script editor, slot | Orders the Doctor's own line, and shows which format of story was being made, but does not give the calendar setting | Weak for absolute setting |
| Out-of-universe | Release date (3,224 pages) | Present-day classification and release-year regression only | Strong for the present-day class only |
| Out-of-universe | Format | Different formats place stories differently | Weak |
| Out-of-universe | Neighbours (previous and next story) | Orders stories in a line | Used only without leakage (see 8) |
| In-universe | Enemy and monsters (3,183 pages; `pass6_monsters_v1.csv`, 1,761 beats) | Cybermen, Sontarans, Rutans and others have date patterns. Strong where the monster is tied to a place and period; weak for Daleks and other time travellers | To be tested with and without |
| In-universe | Humans and aliens in the cast and setting (`story_cast_species_v1.csv`, 6,591 pages) | A signal only where a local historical event is evidenced. Species and time-travelling characters alone are weak | Weak by default |
| In-universe | Polity names (Earth Empire, Galactic Federation and so on) | Window features come from stories with independently evidenced text (see `docs/human_space_timeline.md`), never from windows inferred from our own dates, which would be circular | Medium, where independently evidenced |
| In-universe | Setting type, planets, setting words (`planet_clues_v1.csv`) | Earth present, Earth past, colony, station, deep space | Medium |
| In-universe | Doctor and companions | Personal order, not calendar | Weak for absolute setting |
| In-universe | Title words | Words such as "Planet", "Empire", "Colony" | Weak, to be tested |

The alien-by-era patterns already measured (median years from wiki dates and beat dates, 14 Dec 2026) are reference values only: Daleks about 2050, Cybermen about 2008, Sontarans about 1945, Rutans about 1958, Silurians and Sea Devils about 1950, Judoon about 2010, Autons about 1975. The tails matter more than the middle: Cybermen to about 2950, Daleks to about 4050, Ice Warriors to about 3984.

### 5.3 Model and honesty

- Start simple: a weighted nearest-neighbours estimate and a gradient-boosted model on a signed, transformed year. Use the simpler unless the other clearly wins on the frozen test.
- Output is kept simple (The Dude, 13:34): the top five most likely dates or ranges, each with a percentage confidence, best first. The percentages come from the calibrated distribution and are checked for calibration (section 8). The best of the five is the story's working date, so every story has one, and it is labelled as an estimate, never as a sourced date. Where the evidence is insufficient but a source does give a date (for example the wiki listing 4000 for Galaxy 4), that source's date is listed beside the probabilities, named and labelled as the source's, so the reader sees what it says and how the estimate compares. The source date is shown but is not blended into the percentages unless it counts as independent evidence under section 3.1.
- Shrinkage: rare features lean on broad ones. The ranges widen, and the top confidence falls, when evidence thins. Below the reliability threshold the "Insufficient data" line is added.
- Far-future stories are kept in the training pool and in the evaluation. Their scores are reported by band with sample sizes, and with calibrated interval coverage and width, never pooled into an overall average that hides them.
- A story with several periods gets a prior for its main scene only.
- The output names the features that drove it, in two groups, "setting and monsters" and "range and writer", so the reader can see when production context is doing the work.
- Ablations: each feature group is added in turn, and groups that do not beat the baselines are dropped.

## 6. Combining the layers

1. If layer A exists for the scene, use it. The prior is not consulted, except as a sanity check that is flagged on a large disagreement.
2. If layer B exists, it gives an interval. The prior weights values inside the interval and does not move it outside.
3. Otherwise layer C gives the top five dates or ranges with percentages. The best is the working date. If its confidence is below the reliability threshold, the "Insufficient data. Unable to estimate time period reliably." line is attached.

## 7. Scoring: how close is close enough

Two separate things are measured, and the second is not scored for chronology:

- **Chronological accuracy**, by the rule below.
- **Graph pixel distance** is a display matter. The app maps years to the plot with `symlogTransform` and `yearToX`, with an anchor and a domain, and the method does not use that mapping to judge accuracy. If The Dude gives the band widths, they can inform the rule, but they do not replace it.

The Dude's guide (12:08): within a few decades for the 12th century, within 5 years for the early 20th century, within a year for 1960 to 2030, within a century around year 5500. The explicit piecewise tolerance, in years, for a target year y with d = |y - 2000|:

| Target year | Tolerance |
|---|---|
| 1960 to 2030 | 1 year, exactly |
| 1900 to 1960 | rises linearly from 1 year (at 1960) to 5 years (at 1900) |
| 2030 to 2100 | rises linearly from 1 year (at 2030) to 5 years (at 2100) |
| Before 1900 or after 2100 | 0.1 x d^0.85 years, where d is the distance from 2000 in years (this gives about 5 at 1900 and 2100, so the pieces join). One continuous formula, with no separate deep-time threshold |

Values: 1965 gives 1, 1953 gives 1.5, 1930 gives 3, 1800 gives 9, 1599 gives 16, 1190 gives 30, 102 gives 61, 3000 gives 35, 4126 gives 67, 5500 gives 103, 10,000 gives 208. This meets The Dude's one-year rule for 1960 to 2030, his 5-year figure for the early 20th century, a few decades for the 12th century, and about a century at year 5500. For UNIT-era stories whose own dates are uncertain, the target is the stated range from the source, not a blanket waiver, and the rule applies to that range.

For deep time (beyond about 100,000 years) the relative error is reported separately, and no pass or fail threshold is set until The Dude approves one. Raw errors in years are always reported next to tolerance units. Scores for every test:
- hit rate within tolerance;
- median error, in years and in tolerance units;
- interval coverage (how often the stated 80 percent interval holds the true date) and interval width;
- the same by year band, medium, Doctor and range, with sample sizes.

The tolerance is tied to the date precision rules (`docs/date_precision_v1.md`): a story known only to the century is scored on the century.

## 8. Validation

1. **Splits.** Test sets are grouped by adaptation family (a novel, its TV story, its novelisation and its audio version go together) and by related continuity arcs, and also by writer and range, so that a neighbour or a sibling cannot leak the answer. Development, tuning and a frozen final test are separate. Tuning is nested, inside the development set only. The final test is scored once.
2. **Evidence extractor.** Extraction test (unmasked), then the deduction test (masked). The text-silent candidates serve as refinement tests only after their agreeing dates are checked as independent. Clue-based stories (New Earth, Gridlock, Beast Below) are a final unseen test.
3. **Prior.** Leave-one-out within the grouped splits, on the independent-label pool. It must beat these baselines, or it is not shipped:
   - the unconditional distribution of the pool;
   - the median date of that Doctor's other stories;
   - the median date for the same range and medium;
   - for the present-day class, the release year, and a present-day classifier baseline.
4. **Feature value.** Ablations report what each feature group adds. The out-of-universe group is reported on its own. Author and monster features are tested against baselines, with no circular polity windows.
5. **Leakage.** All derived features, including neighbours and any feature built from our own dates, are masked when predicting that story. My own memory of the series is a risk: I know many of these dates. Results are read with this in mind, and hold-out stories I have not worked on are preferred.
6. **Calibration.** Report interval coverage and width by band. A wide interval counts as honest only if the coverage is right, and too-wide intervals are reported as such.
7. **Undatable check.** On Galaxy 4 and other stories classed as undatable, success is the "Insufficient data" line with calibrated, spread-out percentages across the five dates or ranges. A single confident year is a failure.
8. **Bronze last.** Bronze stories (a conflict, no verified truth) are an application, not a validation. The method gives a second opinion beside the conflicting sources and never settles a conflict.

## 9. Output and what may be written

- A new derived table, one row per scene (not per story): story and scene IDs, layer, top five dates or ranges with percentage confidence, working date (the best of the five), whether the "Insufficient data" line applies, top feature groups, evidence list in words. It stays in `docs/` and is not applied to any data file.
- Scene scope: estimates attach to split beats where scene evidence exists, using the split-beat mechanism and its scene IDs. A story-level estimate is made only when no scene evidence exists, and is labelled story-level. It is never applied across a story's scenes indiscriminately.
- Source dates are preserved. Nothing is written to `data/*.json`, and no beat date changes, without The Dude's explicit authority. An estimate is never written into a sourced value, and never into `year`, `yearLabel` or `y`.
- If The Dude later approves display, estimates live in a separate `v2.dateEstimate` field (layer, intervals, confidence, abstention) and give no automatic plot coordinate. The app would show them with a visible label. This follows the `datePrecision` rule: stored first, displayed only when approved.
- The master list freeze (v0.1.0) is respected: this method dates stories, it does not add, remove or retitle them.

## 10. Risks and open questions

Answered in this revision: gold labels, source dependence, parser faults, tolerance, leakage, present-day versus release year, far-future handling, scene scope, Galaxy 4. Remaining:

1. **Deep time and the tolerance.** The formula is continuous, with relative error reported separately beyond about 100,000 years. The Dude's approval of the tolerance is needed before it is used (Chas's cover, 13:17).
2. **Graph bands.** If The Dude wants graph-resolution to inform the rule, someone needs to say which function in `index.html` to take it from, since `symlogTransform` and `yearToX` carry an anchor and domain.
3. **Independence of our dates.** How many of our dates derive from AHistory or the wiki can be read from `v2.dateSource`, but older beats may have no usable source field. Unknown provenance counts as dependent or unknown, never as independent, so those dates are excluded from labels.
4. **Multi-period stories** (End of the World, Pandorica Opens, The Mutant Phase). Periods are split by scene evidence with the existing split beats, once scene identity is verified, and no main date is forced.
5. **AHistory parse.** The parser recovered about 615 entries (507 titles) from the AHistory PDF. An improved parse, recording edition and page locators and checked against a manual sample audit, is the first thing to do after authorisation, because it sets the size of the independent-label pool.
6. **Reliability threshold.** The Dude's ruling: every story gets a date, the output is the top five dates or ranges with percentages, and low-confidence stories carry the line "Insufficient data. Unable to estimate time period reliably." The threshold for "reliable" is still to be set. It should be chosen from the calibration results, for example the confidence above which the best date is within tolerance at least some stated share of the time, and approved by The Dude.

## 11. Datasets used (all in this repo unless stated)

| Dataset | Used for | Notes |
|---|---|---|
| `docs/eyespider_combined_list/master_story_list_v0.1.0.csv` (about 7,050 rows) | Story list, Doctor, medium, order, adaptation links | Frozen at v0.1.0 |
| `docs/eyespider_combined_list/ahistory_entries_v1.csv` (615 entries) | AHistory dates | Facts only |
| `docs/eyespider_combined_list/ahistory_dates_applied_v1.csv` (145 rows) | AHistory dates already applied | |
| `docs/clive_method/story_tiers_v1.csv` (6,343 stories) | Provisional tiering, to be rebuilt (section 3.3) | New in this branch |
| `docs/clive_method/test_candidates_v1.csv` | Named test stories | New in this branch |
| `docs/eyespider_combined_list/story_cast_species_v1.csv` (6,591 pages) | Human, alien and time-traveller counts per story | Counts only |
| `docs/eyespider_combined_list/pass6_monsters_v1.csv` (1,761 beats) | Monsters per beat | |
| `docs/eyespider_combined_list/species_events_v1.csv`, `human_space_evidence_v1.csv`, `human_space_text_counts_v1.csv`, `human_space_leads_v1.csv` | Species windows, polity windows | See `docs/human_space_timeline.md` |
| `docs/eyespider_combined_list/planet_clues_v1.csv`, `planets_visited_high_confidence_v5.csv` | Setting type, planets | |
| `docs/eyespider_combined_list/scene_analysis_v1.csv`, beat JSON in `data/` | Beat dates, scenes, cast, location | Read only |
| `docs/date_precision_v1.md`, `docs/ahistory_rulings_15dec_v1.md`, `docs/wiki_conflict_guide.md`, `docs/build_guide.md` | Rules for date precision, source priority and conflicts | |
| Wiki dumps (private, not in git) | Infobox fields: writer, director, producer, range, enemy, release date, previous and next story, setting | CC BY-SA. 26,060 story pages indexed. Only derived counts are committed |
| Story texts and scripts (private, not in git) | Evidence extraction | About 700 files across novels, Target novelisations, scripts, Short Trips, Telos and others. Never committed |
| Gold-list dataset zip (outside git) | The 40-story gold set | Sent to The Dude earlier |

Infobox coverage across our 6,343 stories (first-pass match by title, so a lower bound, because renamed or composite titles do not match): 3,773 stories match a wiki infobox. Of those, 3,132 have a writer, 2,633 an enemy, about 3,180 a previous story and about 3,260 a next story, and 2,843 a release date. By medium, TV has the best coverage for director and producer (278 and 283 of 407 matched), audio, novel and short story for range, and comics for the editor. The first-pass counts by medium are in `docs/clive_method/feature_coverage_v1.csv`.

## 12. Reproduce and files

Scripts: `docs/clive_method/scripts/classify_tiers.py` (the provisional tier table) and `docs/clive_method/scripts/feature_coverage.py` (infobox field coverage). They read the private wiki dump index (a pickle, trusted local use only) and text store, have hard-coded private paths and a faulty century parser, and cannot run from a bare clone. They are kept for the record. The rebuild (3.3) parameterises the paths, records the dump and text-store versions in the output header, and moves the scripts to `tools/research` once the tools reorganisation (PR 58, parked) is picked up, so that move is coordinated with it.

## 13. Proposed order of work (nothing started)

0. Await review of this revision. The classifier rebuild and an audited pilot start only when The Dude authorises them. No production writes.
1. Improve the AHistory parse with edition and page locators and a manual sample audit, then rebuild the classifier (3.3) and recount the tiers, then recount 173, 49 and 40 under the definitions in 3.4.
2. Verify a labelled set: scene-level stated dates and independent agreements, with a recorded reading of the scene for each.
3. Build the extractor and run the extraction test, then the masked deduction test, on the development set with nested tuning.
4. Build the prior and run grouped leave-one-out tests against the baselines, with ablations and calibration by band.
5. Run the frozen method once on the final test set, then on New Earth, Gridlock and The Beast Below.
6. Try the undatable stories (Galaxy 4 first) as an abstention test.
7. Write the derived table. Propose any display or data change only after The Dude has seen the results.

### 3.17 First combination test: text clues plus prior (round 188, exploratory)

`docs/clive_method/scripts/combine_v0.py` multiplies the text extractor's top-5 by the prior's top-5 (weighted product, prior weight w, unseen years get a floor of 2%) on the 122 gold-candidate rows that have both. Counts only; the weights were not fitted, the grid below is a sensitivity check and no setting is chosen. Nothing enters a date fit.

| Rows | Text only (w=0) | w=0.25 | w=0.5 | w=1.0 | Prior only |
|---|---|---|---|---|---|
| All 122, top answer / in top 5 | 41% / 67% | 43% / 73% | 43% / 75% | 44% / 77% | 19% / 25% |
| 42 hand-confirmed | 81% / 100% | 81% / 100% | 79% / 100% | 74% / 98% | 0% / 2% |
| 34 TV | 26% / 50% | 29% / 62% | 29% / 71% | 35% / 74% | 32% / 41% |

Reading: the prior helps most where the text is thin (TV, top 5 rises 50% to 74%) and hurts where the text is already clear (hand-confirmed top answer falls 81% to 74%). The "text only" top-5 figure is higher than the earlier 61% because the union with the prior's years adds candidates. Present-day probability is not in this test (it is exploratory and has no per-story output yet). Not yet done: family-grouped weight fitting on a dev part with a untouched test, and calibration of the combined percentages.

### 3.18 Prior weight chosen on dev, read once on holdout (round 189, exploratory)

`combine_v1.py` picks the prior weight on the 61 dev rows only (grid 0 to 1.5; chosen 0.75) and reads the 61 holdout rows once. Holdout counts (top answer / in top 5, of 61): extractor candidates only 22 / 38; text scored on the union of candidates (weight zero) 22 / 39; combined at w=0.75 23 / 48 (`combine_v1b.py`; recomputed independently by Chas, same counts). So candidate expansion adds one top-5 hit and reranking by the prior adds nine; the top answer moves by one story. (The earlier "text only" percentages 36% / 64% were the union comparator.) This holdout is the extractor's earlier family-split holdout, already seen in the v0 extractor test, so it is not the untouched final test; the splits are by story family but the rows are small (61). Combined percentages are not calibrated yet.

### 3.19 Calibration of the combined top answer (round 191, exploratory)

`combine_v2.py`. Target: the top answer is a hit under the current tolerance (not top five). Platt fit on the 61 dev rows only; scored on the 61 holdout rows only, so no scored story is in the fit. Dev top-answer rate 49%, holdout 38%. Holdout Brier: constant (dev rate) 0.248, raw combined probability 0.194, calibrated 0.211. The dev fit (slope 1.00, intercept +0.47) pushes probabilities up, but the holdout is harder than dev, so calibration made it worse than raw. Observed against predicted on holdout: 0.28 predicted / 0% observed (4 stories), 0.39 / 26% (27), 0.59 / 47% (19), 0.78 / 64% (11): the combined percentages are overconfident by about 10 to 15 points in every band. Conclusion: with 61 + 61 rows the calibration is not stable, so the combined percentages must not be shown as probabilities yet. Needs a larger labelled set (more texts as OCR and subtitles arrive) and repeated family-grouped folds rather than one split.


### 3.20 Repeated family-grouped folds, weight and calibration fitted inside training folds (round 192, exploratory)

`combine_v3.py`. 122 stories in 110 families (same union-find families as the prior). 20 repeats of 5 family-grouped folds (seeded; `combine_v3_family_folds.csv` records repeat, story, family key and fold; the script asserts no family in both training and test). Inside each training part only: the prior weight is chosen from {0, 0.25, 0.5, 0.75, 1.0} (chosen 0.75 in 59 of 100 fits, 1.0 in 36, 0.5 in 5) and the Platt calibration is fitted. Target: top answer is a hit under the tolerance. Pooled over the 20 repeats (rows are re-scored, so these are not 2,440 independent stories; the effective count is 122):

| Measure | Result |
|---|---|
| Top answer, combined / text scored on the union | 42% / 41% |
| In top 5, combined / text scored on the union | 76% / 67% |
| Brier: constant (training rate) / raw combined / calibrated | 0.250 / 0.214 / 0.221 |

Reliability of the calibrated probability (pooled story-folds): 25% predicted / 19% observed (587); 39% / 40% (1,070); 59% / 65% (508); 78% / 61% (275). Calibration again did not beat the raw probability. The earlier single 61/61 split looked worse in every band; with repeated folds the middle bands are close and the overconfidence is in the top band (about 17 points) and the lowest band (about 6). The lowest band in the single split (4 stories) is a noisy cell and should not be quoted. Gains: the prior moves the top answer by about one point and the top 5 by nine, so it is a candidate re-ranker, not an answerer. Still exploratory, no untouched final test, labels depend on AHistory and the wiki, and the percentages are not to be shown as probabilities.

### 3.21 Draft design note: `v2.dateEstimate` (round 195, design only, no data write)

Nothing here is written to `data/*.json`; that needs The Dude's explicit authorisation, and no estimate is shown as a probability until a calibrated, held-out test supports it (3.19, 3.20 say it does not yet).

Per beat (scene-scoped through split beats), stored beside, never over, the sourced year:

| Field | Meaning |
|---|---|
| `candidates` | up to five disjoint ranges, each with `from`, `to`, and a `score` |
| `rankScore` | the combined-ranker score of that range; never shown as a probability. Even a successful calibration of the top answer (3.19) would not calibrate each range, so any later top-answer confidence is a separate field, `topAnswerConfidence`, absent until a held-out test supports it |
| `rankDenominator` | what the scores were normalised over (today: the union of the extractor's and the prior's saved top-five lists), recorded with every estimate |
| `residualOutsideTop5` | omitted score inside that denominator; left absent until the model can account for dates outside the union |
| `scope`, `storyRef` | `story` or `scene`; a stable story reference (story id) so a story-level estimate is traceable |
| `workingCandidate` | the top range, used by the graph only when `reliable` is true |
| `reliable` | false unless the reliability threshold (proposed from calibration, approved by The Dude) is met; otherwise the text "Insufficient data. Unable to estimate time period reliably." |
| `evidence` | per-layer provenance: A stated (text, with source id), B deduced (clue type), C statistical (prior neighbours' family keys only) |
| `method`, `version` | `clive-method` and the script versions (extractor, prior, combiner) |
| `sourceDateNote` | where a source gives a date the evidence cannot support (for example a wiki year with nothing behind it), shown beside the probabilities |

Rules carried over from the review rounds: ranges are disjoint (merge overlapping candidates before scoring); the tolerance defines a hit, not a candidate width; the statistical layer sees only out-of-universe features and never a masked explicit date; a beat with a sourced year keeps it; a story with several Doctors gets an estimate per beat; present-day probability is a separate exploratory input and not part of the fit. Open: whether `score` is per beat or per story and copied to beats (stories first, because the texts are story-level); the reliability threshold; the untouched final test (a sealed set of families with counts recorded before it is opened).

Scene rule (from the 19:45 review): a story-level estimate may not drive a split beat's placement on the graph until scene-level provenance exists for that beat; until then split beats keep their sourced or existing dates.

### 3.22 Sealed final-test plan (round 198, plan only)

State today: the 122 stories with an extractor reading and a prior (110 families: 98 single-story, 12 with two stories) have all been used for development: the extractor weights, the weight grid, the dev/holdout split and the repeated folds (3.8 to 3.20). They cannot serve as an untouched final test. By medium: 64 novels, 23 prose, 34 TV, 1 comic; the comic and the audio and the whole OCR material are missing from the labelled set, so the 122 are not representative of what the method will be asked to date.

Plan:
1. The final test is drawn from rows that are new at the time of sealing: texts that arrive later (OCR of comics and Doctor Who Magazine, audio texts, the remaining subtitles) with an AHistory and wiki agreement label, plus any gold candidate not yet in the 122.
2. Before anything is scored, a manifest is committed: family key (story id of the union-find root), medium, the rule and the seed. Selection: whole families, 20% of eligible families drawn with a fixed seed, stratified by medium, at least 15 families per reported medium or that medium is reported as "too few".
3. No sealed family is used for the extractor weights, the prior neighbours, the weight grid, the calibration, the threshold or any hand reading until the test is run once. Prior neighbours and the wiki index exclude the sealed families.
4. Reported once, with counts of stories and families, top answer and top-5 hit rates against the tolerance, and the calibration table. The reliability threshold (The Dude to approve) is fixed before the test is opened.
5. Labels remain dependent (AHistory and the wiki often cite each other); a small hand-read subset of the sealed families, read after scoring, estimates label noise.

Not possible yet: a sealed set of enough families. The plan waits for the OCR and audio texts and the remaining subtitles.

### 3.23 Second subtitle-manifest hand audit and a matcher fault (round 201)

A second random sample of 60 accepted files (seed 23, listed in a terminal only; the private manifest is not committed) was checked by hand against the story each file was attached to. Result: 57 right, 3 wrong (5%; with the first audit, 3 wrong of 100 sampled). All three were early Hartnell files named by episode subtitle only, where the subtitle is also another story's title: "The Daleks" (an episode of The Dalek Invasion of Earth) went to The Daleks; "Inferno" (an episode of The Romans) went to the Pertwee story Inferno; "Invasion" (an episode of The Web Planet) went to The Invasion. Fix: `subs_merge_v2.py` now rejects those three files by name ("episode-subtitle collision"); accepted files 790 to 787, rejected 3 more; three story texts lost one episode each. Reruns of the tier classifier, the text screen and the extractor test: tier counts and `extraction_test_v0.csv` unchanged; 8 rows of `text_readings_v1.csv` changed in counts only. The sample is now 100 files with 0 faults after the fix in the rejected set, but the fault type is systematic, so other Hartnell season 2 and 3 episode-only names (14 accepted today, the other 11 checked by hand) and the 234 unmatched files are the remaining risk. A fully independent check of the private manifest is still not possible from the repository.

Alias note (The Dude, 15 Dec 2026): part one of Invasion of the Dinosaurs was titled just "Invasion" on screen so that the dinosaurs stayed a surprise. A file or script that names part one that way belongs to Invasion of the Dinosaurs, not The Invasion. `subs_merge_v2.py` now has a name pattern for the subtitle file "11x05 - Invasion"; the held files already name it in full, so no match changes today. The same applies to any later OCR or script text that heads part one "Invasion".

### 3.24 Per-story combined candidates, first file (round 204)

`combine_v4.py` writes `docs/clive_method/combined_candidates_v0.csv`: 122 stories, five candidate years each with a rank score, laid out in the 3.21 fields (`scope` story, `rankDenominator` the union of the two saved top-5 lists, `residualOutsideTop5` empty, `reliable` false for every row, `topAnswerConfidence` empty). Years are single years, not yet disjoint ranges. Last two columns are label checks (top answer right 53 of 122, in top 5 95 of 122) and are development-set numbers (weight 0.75 chosen on dev rows; same stories used throughout), so they are not a performance claim. No data write; the file is counts and years only.

### 3.25 Disjoint ranges (round 205)

`combine_v5.py` merges each story's five candidate years into disjoint ranges (years closer than the tolerance at the earlier year join one range; the range's rank score is the sum of its members) and writes `docs/clive_method/combined_candidates_v1.csv`. Only 6 of 122 stories had candidates close enough to merge, so the top-range and any-range hit counts equal the single-year counts (53 and 95 of 122), as expected. The file keeps `reliable` false everywhere, `rankDenominator` as the union of the two saved top-5 lists, and empty `residualOutsideTop5` and `topAnswerConfidence`. Development-set counts, not a performance claim.

### 3.26 Remaining text gaps and what to do when new texts arrive (round 206)

Still missing as subtitles: Hartnell season 1 episodes 2 to 6 of The Reign of Terror, and the season 2 and 3 files where only an episode subtitle is given; season 23 (The Trial of a Time Lord); the Caretaker; most of series 9; all of series 10; The Snowmen, The Day of the Doctor and several Smith and Capaldi Christmas specials; the minisodes; and the 234 files that matched no story (Torchwood, Sarah Jane Adventures, Class, number-only names). Subtitles carry spoken dialogue only, so the dated captions and stage directions that scripts and novels have are absent for these.

When the Doctor Who Magazine and comic OCR and the audio texts arrive: put them in the private store only (never committed); run the existing text screen and extractor on the new files; add them to the labelled pool only where AHistory and the wiki agree; seal the final-test families first (3.22), then rerun the folds (3.20) and the calibration (3.19). OCR text needs its own noise check (misread digits in years are the main risk) before any year count is trusted.

### 3.27 TV Comic strips supplied 16 Dec 2026: a reserved pool (round 211)

The Dude supplied 80 First and Second Doctor TV Comic strips as page images (515 pages). They OCR cleanly (about 1 to 2 seconds a page, much better than the 900 px comic JPEGs earlier). Facts only, no quoted text, in `docs/clive_method/tvcomic_text_findings_v1.csv` (on the PR 62 branch).

* 8 of the 80 strips state a year or a century in their own captions (2075, 1988, 1970, 1880, 2208, London 1969, and two "30th century"). The other 72 state no date, and most name no place, so the text gives the extractor nothing to work on. This is the expected result for TV Comic strips: most of their placements will stay prior-only or "Insufficient data. Unable to estimate time period reliably.".
* In all 8 the existing data year already agreed with the strip. The 8 are therefore labelled by the strip's own caption, not by the wiki or AHistory. That is a cleaner label than most in the development set, and they are comics, of which the development set has only 1.
* They are reserved for the sealed final test (3.22): listed in `docs/clive_method/reserved_pool_tvcomic_v0.csv`. The extractor has not been run on them, and no weight, prior neighbour, fold, calibration or hand reading may use them. They are a pool and not yet a sealed manifest: eight rows from at most eight families fall far short of the 15 families per medium the plan asks for, so comics would be reported as a small, separate check.
* Publication dates (TV Comic issue dates, 1964 to 1969) are printed on the pages. They are not story dates and are not used.

### 3.28 Weakest results: outside check, batch 1 (round 212)

The Dude asked (16 Dec 2026) for the 100 weakest results to be batched and checked against outside sources. "Weakest" here means the stories whose best saved candidate is furthest from the label (`combined_candidates_v1.csv` against `extraction_test_v0.csv`; 122 stories, so the 100 weakest is most of the set, and the worst ranks are dominated by deep-time labels such as billions of years, which are range cases and not errors). Batch 1 took 14 of the worst non-range stories; 3 were first not fetched because a web permission request was waiting for The Dude, and were retried at 01:57 with 2 more (16 checked in all).

Result (`docs/clive_method/weakest_research_batch1_v0.csv`): of 16 checked, 12 labels agree with the outside page, 1 is a range consistent with the label (The Dark Path), 2 agree with a page that only cites AHistory or the infobox (The Feast of the Drowned, Corpse Marker), 1 agrees with a noted dating inconsistency (Fear of the Dark, a display reads 2319 against 2382), and 1 conflicted: Lucifer Rising was labelled 2157. The Dude changed it to 2154 (16 Dec 2026 01:57): the held text carries dated file headers for 2154 and a spoken "twenty-one fifty-four or so", and the wiki gives 2154. The override is `label_overrides_v1.csv`, read by `text_readings_v1.py` and `prior_v1.py`; the tier is now gold (text confirmed); the screen, extractor, prior and combination chain were rerun. Effect: one more text-confirmed story (45), extraction top answer 36 of 45 (0.80, was 0.818 of 44), top 5 0.978; the holdout counts (22/38, 22/39, 23/48 of 61) and the chosen weight 0.75 did not change; the calibration table moved by a few stories per bin (for example 587 to 591 in the lowest bin). Still development-set numbers, not performance claims. Colony of Lies and Deceit have a publisher's summary that disagrees with the text, and the label follows the text. Not yet reviewed: the remaining weakest results (about 84 of the 100); batch 2 continues.

Reading: these stories are weak because the extractor and the prior miss, not because the labels are wrong. The outside source is the same wiki the labels were built from, so agreement is not independent evidence, except where the page quotes the novel's own text. Nothing was changed in the data or in any score. Lucifer Rising's label is flagged for The Dude. Batches 2 onwards continue.

### 3.29 Sources and the two-wiki rule (16 Dec 2026, set by The Dude)

Dating sources, in order: (1) the story text: subtitles (episode subtitle files), shooting and camera scripts, Target and other novelisations, and comic strip page text (OCR); all held privately and never committed, only facts and counts are recorded; (2) the Tardis wiki and AHistory, which are rated as equally reliable and sometimes disagree; (3) our earlier values.

- Tardis wiki on Fandom: https://tardis.fandom.com/wiki/Doctor_Who_Wiki (held as a stored dump).
- Tardis wiki on its own site: https://tardis.wiki/wiki/Doctor_Who_Wiki (read live; a second, separate wiki, not a mirror to assume identical).
- AHistory (Parkin and Pearson): a book, not a website; held as an OCR copy in the private store and parsed to `docs/eyespider_combined_list/ahistory_entries_v1.csv`.

Rule: whenever the data conflicts with the text, or a wiki shows no date that the text states, check BOTH wikis (and AHistory) before scoring. Where they disagree and the text is silent, record both and flag it. A partial page extract is not proof that a wiki has no date; use the stored page or the full page.

Hand-read of 40 TV stories (`tv_hand_read_v1.csv`): see round 213 note on PR 59. Fenric is scored as agreeing: Northumberland (TV story, infobox 1943) against North Yorkshire (novelisation), same coast and band.

Method rulings (The Dude, 16 Dec 2026): when sources conflict, the weighted matrix (`scripts/conflict_matrix_v0.py`) ranks candidates; a result above the proposed 0.5 threshold is stored as "confident", never "definitive". A stated sequel in which the foe does not time travel sets a "not before" bound on the later story (for example Attack of the Cybermen after The Tomb of the Cybermen). Story adjacency in the Doctor's own order is only a weak prior, because the TARDIS can jump any distance. Earthshock's reference to Revenge of the Cybermen is ignored (a long-standing anomaly). Stored so far as confident: The Twin Dilemma 2310, Revelation of the Daleks 4602.5 (midpoint of 4590 and 4615), Mindwarp 2379, The Tomb of the Cybermen 2486.7.

Scope and placement rulings (The Dude, 16 Dec 2026): (1) A feature or promo is not a story unless the Doctor or a known in-universe character appears in it; text from a feature can still contribute dating or placement clues. We're Recruiting is out unless known UNIT characters (for example Kate Stewart) appear; The TARDIS Inside Out (non-fiction book) is out; Alien File: The Doctor stays, as Sarah Jane Adventures continuity (Rani Chandra, not the Rani); the other features are on hold until The Dude checks them. (2) A story set entirely inside the TARDIS with no other time or place information is placed in the Vortex, and an interpolated date is a logical, confident choice, labelled as interpolated so that it can be updated if the chronology changes. (3) Home-video editions are adaptations, linked to the main story as novelisations are.

Placement and dating guidance (general rules from The Dude's rulings, 16 Dec 2026). **Where.** A story gets one beat per distinct main setting. Where a story visits different places or times, each gets its own beat, in story order, and a move from one place to another is not time travel unless the story says so. A place built to look like somewhere else (for example a replica village on another world) is placed where it physically is, not where it imitates. A story entirely in the TARDIS with nothing else to go on sits in the Vortex. A Doctor's "typical placement" is a display proxy for an unknown location, also in the Vortex, one fixed point per Doctor, and is never used as evidence. A scene inside the TARDIS within a larger story is placed on its own evidence, and goes to the Vortex only when the story makes that clear. Places that would sit on one position are spread by place: real towns and countries by distance from London (nearer lower) in the lower part of their band, others spread over the upper part; one planet is one point; each pocket universe or named dimension is one place. **When.** In order of weight: a date given in the story itself; the broadcast or release date for a present-day story; a sequel or prequel link; a sourced chronology; the wiki's century or year. A sequel to an earlier story that does not time travel sets a "not before" bound, with room for a few generations when an object or reputation is passed down. A later story can also set an upper bound, for example when it says a star has since burned out. When the wiki gives only a century and a published chronology gives a year inside it, the chronology's year is used; when they conflict, a midpoint is used and labelled. A notation with no stated epoch (such as "plus N") is not a calendar year until the epoch is verified. Dates that are interpolated, bounded or taken from a chronology rather than the story are labelled as such, so that they can be recalibrated later. Immortal or non-time-travelling characters only give a "not before" bound. Adaptations (novelisations, home-video editions) take the date of the main story. When a story's dating is unresolved, an unsourced placeholder is kept and labelled, not presented as a finding.
