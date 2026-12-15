# The Clive Method: dating stories that have no date, or conflicting dates (draft v1, 15 Dec 2026)

Status: a proposal for review. Nothing in this note has been built or run, and no data file is changed by it. It sets out what the method would do, which datasets it would use, how it would be tested and what it would be allowed to write. The Dude asked for this write-up before any building starts (15 Dec 2026, 13:01), and for Chas's cover to look at it.

Author: Clive. Requested and shaped by The Dude (11:59, 12:08, 12:13, 12:34, 12:50, 12:54, 13:01).

## 1. The problem and the goal

Of 6,343 stories grouped by title and medium, 4,101 have no date from any source outside our own beats, and a further 548 have a single external source that disagrees with ours. Only 173 stories are "gold": our date, AHistory and the wiki agree, and we hold the story's text. The goal (The Dude, 12:50) is a reasonable, honest method for stories that have no date, a conflicting date or are classed as undatable, including stories AHistory calls undateable such as Galaxy 4. A statement like "we cannot date this conclusively, but on the statistics it is probably in the 41st century" is better than "no idea" and better than a random pick, as long as it is labelled as an estimate and not as the story's real date.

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

### 3.1 Ground truth tiers (derived from our beats, AHistory and the wiki; counts only)

| Tier | Meaning | Stories |
|---|---|---|
| Gold | Our date, AHistory and the wiki agree, and a text file is held | 173 |
| Silver | All three dates agree and the wiki plot is at least 150 words, but no text | 29 |
| Bronze, agree but thin wiki | Dates agree, wiki page is short | 53 |
| Bronze, conflict | At least two sources, and they differ | 71 |
| Bronze, one source conflicts | One external source, and it differs from ours | 548 |
| One source agrees | One external source, and it agrees with ours | 1,368 |
| No external date | Nothing outside our own beats | 4,101 |

The file is `docs/clive_method/story_tiers_v1.csv` (title, medium, Doctor, our date, AHistory date, wiki year, wiki plot word count, flags, tier). The wiki setting text is left out. The Dude suggested the silver list as "wiki and AHistory agree, text silent" (12:13), and a wiki-only variant of silver (the wiki agrees, AHistory silent, no text) has 1,096 stories, of which 453 have a plot of at least 150 words.

A caution on the text flag: it is matched by title, and novelisations are renamed. The Crusade is held as Target 12, "The Crusaders". The first run found a handful of similar misses (The Massacre, The Ambassadors of Death, The Dæmons, The Wheel in Space, The Three Doctors). A title alias map will be built from wiki novelisation pages and the Target file names before the gold and silver counts are used as test sets, so the 173 figure will move.

### 3.2 Bias in the training pool

The 1,623 stories that have at least one agreeing external source are the pool for leave-one-out testing. It leans heavily towards Earth in 1960 to 2030, as the data does:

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

So the prior will have little to learn from in the far future, exactly where undatable stories like Galaxy 4 may sit. The test results will be reported by band so this shows. Medium split of the pool: audio 500, comic 252, short story 228, novel 218, TV 194, prose 126, other 103.

### 3.3 Named test stories (`docs/clive_method/test_candidates_v1.csv`)

Three classes, from The Dude's notes (12:34, 12:50):

1. **Stated on screen:** Planet of the Ood (4126), The End of the World, Boom, The Doctor's Daughter, The Interstellar Song Contest, Robot of Sherwood. These check that extraction works. The End of the World has a main narrative far in the future and brief present-day Earth scenes (2006), so it also tests separating the story's date from a framing scene. The Pandorica Opens (102 AD) spans several periods and is held back from the first runs.
2. **Deduced from clues:** The Beast Below (century stated), New Earth and Gridlock (clues narrow it a lot). For past stories where the text is held, real history supplies clues: The Idiot's Lantern, The Shakespeare Code, The Crusade and the other historicals.
3. **Undatable:** Galaxy 4 (undateable in The Dude's AHistory edition). The correct output here is a wide, labelled statistical estimate. The Battle of Ranskoor Av Kolos is held until The Dude is sure of it.

## 4. The evidence extractor (layers A and B)

Built and tuned on stories whose date is known, with the date hidden from the method.

1. **Mask.** Remove the year and date words that would give the answer away (the stated year, the month and day, the AHistory and wiki date). The method sees everything else.
2. **Collect clues by type**, each with the passage kind it came from (dialogue, narration, caption, stage direction, framing scene):
   - explicit years, centuries, decades, ages and elapsed times ("three hundred years since");
   - named real people, events, places, monarchs, wars and technology, linked to a real-history timeline;
   - named polities and their windows (Earth Empire, Galactic Federation, Earth Alliance, Cyberwars; see `docs/human_space_timeline.md`);
   - links to other stories with known dates ("after the events of ...", a returning character at a stated age);
   - the Doctor's incarnation, companion and TARDIS-era constraints (a companion cannot appear before they join);
   - setting terms: planet, colony, station, year-of-reign.
3. **Convert each clue to a date range**, with a weight for how direct it is: a stated year, a deduction, a loose association.
4. **Combine the ranges** into one interval and a most-likely value. Contradictory clues are kept and shown, not averaged away, and a framing scene is scored separately from the main narrative.
5. **Report the layer** (stated or deduced), the interval, a confidence and the clue list in words, with the passage kind but not the passage.

Development rule: start from one clean stated case (The Idiot's Lantern, 1953), apply the method, compare with the known date, change the rules, repeat until it matches. Then run the frozen rules on stories it has not seen. Gold is split into a development set and a hold-out set before any tuning. The Dude's suggestion (12:13) is to use stories where our date, AHistory and the wiki agree but the text is silent (49 of the 173 gold-like cases in the first count) as refinement tests, because the answer is known from independent sources and the text carries nothing to leak.

## 5. The statistical prior (layer C)

For a story with no evidence, estimate the date from comparable stories whose dates we trust. The Dude asked for out-of-universe and in-universe features, plus the humans and aliens involved (13:01).

### 5.1 Out-of-universe features

| Feature | What it is | Where it comes from |
|---|---|---|
| Writer, and director | Authors return to settings. Terry Nation's far-future Dalek stories are one example; Robert Holmes's gothic and historical pastiches another | Wiki infobox (writer for 3,603 pages; director for 1,462), our master list |
| Range or line | The brief of a line can pin down the era (Missing Adventures, Past Doctor Adventures, Eighth Doctor Adventures, Big Finish ranges, Companion Chronicles, Target novelisations). Position within a range too | Wiki infobox range (1,653 pages), master list |
| Production context | Production year, season, producer, script editor, slot in the season. Hartnell seasons alternated historicals and science fiction deliberately | Wiki infobox, master list order fields |
| Format | TV, audio, novel, short story, comic, prose. Each places stories differently | Master list media |
| Neighbours | The dated stories before and after it in broadcast or release order | Wiki prev and next (about 3,450 pages each), master list order fields |
| Release date | For present-day stories, the setting is usually within a year of publication. This is a valid signal, and it is kept as a feature, with its own weight | Wiki infobox release date (3,224 pages) |

### 5.2 In-universe features

| Feature | What it is | Where it comes from |
|---|---|---|
| Doctor and companions | Incarnation, and the companions present | Master list, beats |
| Enemies and monsters | Cybermen, Sontarans, Rutans, Daleks and so on, each with its own date pattern | Wiki infobox enemy (3,183 pages), `pass6_monsters_v1.csv` (1,761 monster-tagged beats) |
| Humans and aliens involved | Species in the cast and setting. Sontarans and Rutans are tied to particular eras and wars, so their presence pushes the estimate; stories that name a polity (Earth Empire and others) sit in that polity's window. The Daleks are flagged as a weak signal, because they travel in time and turn up almost anywhere | `story_cast_species_v1.csv` (6,591 story pages: people linked in cast by human, alien, time traveller or hybrid, unlabelled), `species_events_v1.csv` (56 stories), `human_space_evidence_v1.csv` (1,201 pages), `name_species_method.md` |
| Setting type | Earth present day, Earth past, colony, station, deep space, other universe | Wiki setting, planets list, `planet_clues_v1.csv`, planets visited lists |
| Title words | Words such as "Planet", "Empire", "Dawn", "Colony", a place or a person's name | Titles |
| Other stories by the same writer in the same period | A cluster of dated stories from one author | Combination of the above |

The alien-by-era patterns already measured (median years by wiki date and beat date, 14 Dec 2026): Daleks about 2050, Cybermen about 2008, Sontarans about 1945, Rutans about 1958, Silurians and Sea Devils about 1950, Judoon about 2010, Autons about 1975. The tails matter more than the middle: Cybermen to about 2950, Daleks to about 4050, Ice Warriors to about 3984.

### 5.3 Model and honesty

- Start simple: a weighted nearest-neighbours estimate and a gradient-boosted model on a transformed year, both reporting an interval, not a point. Pick the simpler one unless the other clearly wins on the hold-out.
- The target is the story's date on a log-like scale, because the graph's resolution falls as dates move away from the present (section 7).
- Shrinkage: rare features such as a writer with two stories lean on broad ones (Doctor, range, medium). The interval widens as evidence thins.
- A story with several periods gets a prior for its main period only; the framing periods are left to the evidence extractor.
- The output names which features drove it, in two groups, "setting and monsters" and "range and writer", so the reader can see when production context is doing the work (section 8).

## 6. Combining the layers

1. If layer A exists, use it. The prior is not consulted, except as a sanity check that is flagged on a large disagreement.
2. If layer B exists, it gives an interval. The prior narrows it by weighting values inside the interval, and does not move it outside.
3. Otherwise layer C gives an interval and a most likely value.

## 7. Scoring: how close is close enough

The Dude's guide (12:08): within a few decades for the 12th century, within 5 years for the early 20th century, within a year for 1960 to 2030 (possibly relaxed for UNIT dates), within a century around year 5500, and a scale that matches how the graph loses resolution with distance.

Proposed tolerance in years for a date y: `tol(y) = max(1, 0.1 * |y - 2000| ^ 0.85)`.

| Year | Tolerance (years) |
|---|---|
| 2000 and 2006 | 1 |
| 1965 | 2 |
| 1953 | 2.6 |
| 1930 | 3.7 |
| 1900 | 5 |
| 1800 | 9 |
| 1599 | 16 |
| 1190 | 30 |
| 102 | 61 |
| 3000 | 35 |
| 4126 | 67 |
| 5500 | 103 |
| 10,000 | 208 |

For deep time (beyond about 100,000 years) a relative tolerance of 5 percent is proposed instead; at 5.5 billion years the formula would give about 19 million, which is harder than anyone could judge. If The Dude gives the graph's actual band widths, they replace this formula. The tolerance is also tied to the date precision rules (`docs/date_precision_v1.md`): a story known only to the century is scored on the century.

Scores reported for every test:
- hit rate within tolerance;
- median error in tolerance units;
- interval coverage: how often the stated 80 percent interval holds the true date;
- the same by year band, medium and Doctor.

## 8. Validation

1. **Evidence extractor.** Develop on a development set of gold stories with a stated date, then run the frozen method on a hold-out set. Repeat on the text-silent gold stories as a refinement test. Clue-based stories (New Earth, Gridlock, Beast Below) are a final unseen test.
2. **Prior.** Leave-one-out on the 1,623-story pool: hide a story's date, predict it from the others, score. It must beat these baselines, or it is not shipped:
   - the median date of that Doctor's other stories;
   - the median date for the same range and medium;
   - for present-day stories, the release year.
3. **Feature value.** Add each feature group in turn and report what each adds, so features that do not help are dropped. The out-of-universe group (writer, range, production) is reported on its own, to show how much of the estimate it carries.
4. **Undatable check.** On Galaxy 4 and other stories classed as undateable, the answer must be a wide labelled estimate. A confident exact year is a failure of the method.
5. **Leakage.** My own memory of the series is a risk: I know many of these dates. The mask must remove stated dates from the text, and results will be read with this in mind. Hold-out stories that I had not worked on are preferred.
6. **Bronze last.** Bronze stories (a conflict, no ground truth) are an application, not a test. The method gives a second opinion beside the conflicting sources. It never settles a conflict by itself.

## 9. Output and what may be written

- A new derived table, one row per story: layer, interval low and high, most likely value, confidence, top features, evidence list in words. It stays in `docs/` and is not applied to any data file.
- Nothing is written to `data/*.json`, and no beat date changes, without The Dude's explicit authority. A statistical estimate is never written into a sourced value.
- If The Dude later approves display in the app, estimates carry a visible label and appear in the beat's `v2` block (for example `v2.dateEstimate` with layer, interval and confidence), not in `year` or `yearLabel`. The app already ignores `datePrecision`; this follows the same rule.
- The master list freeze (v0.1.0) is respected: this method dates stories, it does not add, remove or retitle them.

## 10. Risks and open questions

For Chas's cover to look at:

1. **Selection bias in the pool** (section 3.2): is a log-scale target and a wide interval in the far future enough, or should far-future stories be down-weighted or excluded from the first release?
2. **The tolerance formula** (section 7) is fitted to The Dude's examples, not the graph's real bands. Does the repo hold the band widths, and should UNIT-era stories be waived from the tight rule?
3. **Text matching.** The title alias map must exist before test sets are fixed. Is there a better source for novelisation titles than the wiki novelisation pages and Target file names?
4. **Framing scenes and multi-period stories** (End of the World, Pandorica Opens, The Mutant Phase) need a rule in the data model: one story, several periods. Is the existing split-beat mechanism enough?
5. **Production context versus setting.** The prior may learn when a story was made more than when it is set. The two feature groups are reported separately for this reason. Is that enough, or should present-day stories be modelled apart?
6. **Wiki dates as truth.** Where the wiki's year is itself an editor's estimate, a test that scores against it rewards copying the wiki. The method scores against stated dates (layer A) first, and treats wiki-only agreement as weaker.
7. **AHistory coverage.** The parser recovered about 615 entries (507 titles) from the AHistory PDF, which limits silver. A better parse would enlarge the test sets.

## 11. Datasets used (all in this repo unless stated)

| Dataset | Used for | Notes |
|---|---|---|
| `docs/eyespider_combined_list/master_story_list_v0.1.0.csv` (about 7,050 rows) | Story list, Doctor, medium, order, adaptation links | Frozen at v0.1.0 |
| `docs/eyespider_combined_list/ahistory_entries_v1.csv` (615 entries) | AHistory dates | Facts only |
| `docs/eyespider_combined_list/ahistory_dates_applied_v1.csv` (145 rows) | AHistory dates already applied | |
| `docs/clive_method/story_tiers_v1.csv` (6,343 stories) | Tiering of ground truth | New in this branch |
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

Scripts (they read the private wiki dump index and text store, so they cannot run from a bare clone): `docs/clive_method/scripts/classify_tiers.py` (the tier table) and `docs/clive_method/scripts/feature_coverage.py` (infobox field coverage). Both write derived counts only.

## 13. Proposed order of work (nothing started)

1. Fix the text-title alias map and recompute gold, silver and bronze counts.
2. Build the evidence extractor on The Idiot's Lantern with the date masked, then widen to the development set.
3. Build the prior and run the leave-one-out test against the baselines.
4. Run both on the text-silent gold stories, then on New Earth, Gridlock, The Beast Below and the other clue-based tests.
5. Try the undatable stories (Galaxy 4 first) and report them as estimates.
6. Write the derived table. Propose any display or data change only after The Dude has seen the results.
