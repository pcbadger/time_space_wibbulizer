# Estimating whether a name is human or alien (14 Dec 2026)

Status: scores written to three new CSVs for review. Nothing here changes any beat, planet type or data file. Run `GL_REPO=$PWD python3 -I tools/name_species_scores.py` (needs the private wiki dumps).

## Labelled material in the repo and dumps

- Planets list (`planets_visited_high_confidence_v5.csv`): 245 distinct human, 277 alien and 419 unknown place names.
- Wiki character pages (dumps): 5,996 people with species "human", 1,307 with another named species (Time Lords, robots and hybrids excluded from both sides), plus 509 Time Lords kept out of the human side.

## First test (leave-one-fold-out, 5 folds, character 1 to 4-grams, naive Bayes with add-0.5 smoothing)

| Names | Labelled | AUC | Accuracy | Majority baseline |
|---|---|---|---|---|
| Place names, planets list | 522 | 0.59 | 56% | 53% |
| People, wiki (balanced 5,996 v 1,307 resampled) | 2,614 | 0.82 | 80% | 50% |

Reading: person names carry real signal (alien names are more often one word: 42% against 70% of human names being two or more words, which a plain n-gram model partly picks up). Place names on this small list carry almost none: 522 names is too few and many human colonies have invented names. Place names should not be classified by their spelling alone.

## Built version (The Dude 14:19: include the unnamed-planet point and place descriptions)

Files in `docs/eyespider_combined_list/`: `name_species_people_v1.csv` (cast names: wiki label where one exists, otherwise a name-model probability, 0.7 and over = human, 0.3 and under = alien, between = held), `name_species_places_v1.csv` (every planets-list place with P(human), band and basis), `place_description_terms_v1.csv` (the 80 words that most separate human from alien place pages, with page counts; words and counts only, no wiki text).

People: character n-gram logistic regression plus word-count, apostrophe, hyphen and title features; Time Lords, hybrids and robots excluded from training. 5-fold AUC 0.825, accuracy 80% (balanced). 110 cast names in the beats: 68 have a wiki species and keep it; 42 scored (24 human, 5 alien, 13 held).

Places, 5-fold AUC by feature set (518 labelled named places, 498 with wiki pages):

| Features | AUC |
|---|---|
| Name spelling only | 0.55 (nearly useless) |
| Wiki description lead text | 0.88 |
| Wiki categories | 0.81 |
| Description + categories | 0.85 |
| Infobox natives field | 0.53 |

So a place's description separates human from alien places; its spelling does not. Words that lean human: human, colony, colonies, colonised, colonists, spaceport, Earth, galactic. Words that lean alien: home, inhabited, crashed, native, natives, stranded, homeworld. Words like doctor, visited, planet also lean alien but reflect how pages are written (an alien planet is described as visited by the Doctor), so they describe the page, not the place.

Unnamed places (The Dude's point): the planets list has 119 placeholder rows ("unknown planet", "alien planet", "Planet (Story)"): 38 typed alien, 81 unknown, none human. Named places split 294 human and 312 alien. So an unnamed place is far likelier alien or unresolved than human, and the scoring gives unnamed placeholders a prior of P(human) = 0.03. Caveat: some placeholder rows were typed alien because they were unnamed, so this is partly circular; it supports the direction of the argument, not an exact number.

Unknown planets scored (418): 10 human, 258 alien, 150 held. Calibration was fitted on the labelled places, which are about half human, so the alien lean for unknowns comes from their descriptions and not from the base rate.

Limits: the planets list types came partly from wiki clues, so the description model partly rediscovers how those types were assigned; its 0.88 is an agreement with the list, not an independent check. Place names with no wiki page (44 unknowns) get a spelling-only score, which is close to a coin toss, and are held in practice. Next checks: Chas to spot-check the 10 human and 20 most alien unknowns; a story-split cross-validation; adding story-level features (species of characters in the same story).

## Story-level cast feature (tested 14 Dec 2026, no use)

256 of 644 labelled places have a labelled cast member in their story. Places in stories with a non-human cast member are alien 58% of the time (32 of 55); places in stories with human cast only are alien 57% (114 of 201). The cast field is mostly companions and allies, so it does not separate the places and is not added to the model.

## Earth place names to region (`tools/earth_region_scores.py`, `earth_region_scores_v1.csv`)

Training labels are the 119 Earth places in the gazetteer (bands 1 to 6, merged to England, UK and Ireland, Europe, Rest of Earth). Character n-grams plus a small regional word lexicon: 4-fold CV accuracy 0.84 against a 0.55 majority baseline, but the n-gram part leans to England because most labelled places are English. The lexicon alone fires on 59 of the 119 names and is right 58 times. So only lexicon-cue proposals are kept (261 of 687 distinct place strings, 891 beats scored: 135 England, 42 Europe, 82 Rest of Earth, 2 UK and Ireland); the other 426 are held. Beat location text often holds a description ("16th-Century Korea & Alien Sorcery"), not a clean place name, so each proposal needs checking against the story. Proposals only; no beat changed.

## Extended pass: every person and place in the data (14 Dec 2026, 14:35; `tools/name_species_extended.py`)

Sources read: all 31,298 wiki pages in the dumps (Individual and Location infoboxes, every story page's Cast, Characters, Individuals and Locations sections and Setting links), plus the planets list.

- `name_species_people_all_v1.csv`: 9,318 person pages. 8,156 carry a wiki species or the Humans category (5,505 human, 1,282 alien, the rest time travellers and hybrids, kept out of training); 1,162 without one are scored by name (505 human, 167 alien, 490 held). Name model AUC 0.80, accuracy 78%. Column "stories listing them" counts story pages that list the person.
- `story_cast_species_v1.csv`: for each of 6,591 story pages, how many linked cast and character pages are human, alien, time traveller or hybrid, and unlabelled, and how many places are linked. 6,095 stories list people and 4,624 list places.
- `name_species_places_all_v1.csv`: 944 planets-list places plus 239 new place pages found in the wiki (location pages and story Locations or Setting links; many are Earth places, rooms and realms, not planets). 657 places to judge (unknown or not in list): 34 human, 299 alien, 324 held. Places with no usable page keep only a spelling score and are held.
- Story-level cast feature, retested with the wiki cast lists (401 labelled places have a story cast count): AUC 0.507 on its own and it lowers the description model (0.861 to 0.844 on the same rows). It is not used. Cast species describes the story's people, not the planet visited.
