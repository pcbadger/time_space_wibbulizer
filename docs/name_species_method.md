# Estimating whether a name is human or alien (proposal, 14 Dec 2026)

Status: proposal and a first test only. Nothing here writes to any data file.

## Labelled material in the repo and dumps

- Planets list (`planets_visited_high_confidence_v5.csv`): 245 distinct human, 277 alien and 419 unknown place names.
- Wiki character pages (dumps): 5,996 people with species "human", 1,307 with another named species (Time Lords, robots and hybrids excluded from both sides), plus 509 Time Lords kept out of the human side.

## First test (leave-one-fold-out, 5 folds, character 1 to 4-grams, naive Bayes with add-0.5 smoothing)

| Names | Labelled | AUC | Accuracy | Majority baseline |
|---|---|---|---|---|
| Place names, planets list | 522 | 0.59 | 56% | 53% |
| People, wiki (balanced 5,996 v 1,307 resampled) | 2,614 | 0.82 | 80% | 50% |

Reading: person names carry real signal (alien names are more often one word: 42% against 70% of human names being two or more words, which a plain n-gram model partly picks up). Place names on this small list carry almost none: 522 names is too few and many human colonies have invented names. Place names should not be classified by their spelling alone.

## Method proposed

1. Person names: character n-gram naive Bayes (or logistic regression on the same features) plus structural features (number of words, a surname-like final token, titles such as Dr or Captain, apostrophes, hyphens, doubled vowels). Train on wiki infobox species. Report a calibrated probability, not a yes or no, and hold anything between 0.3 and 0.7 as unknown.
2. Place names: do not use spelling. Use context features: the species of characters who appear there, the planet's other visits, wiki categories (colony, Earth Empire, planet of the Daleks), and polity windows. Spelling is a weak third feature once more labelled places exist.
3. Unknowns: positive-unlabelled learning (the labelled human or alien sets are not random samples of all names) and, if useful, semi-supervised EM over the unknown names.
4. Exclusions: Time Lords and other time travellers stay out of the human training set (The Dude, 13:03); aliens that take human names (Autons, shape-changers) are noisy labels and are checked by hand.
5. Evaluation: held-out folds split by story, not by name, so the same story's names are never in train and test; calibration curve; report coverage at each confidence threshold.

## Papers

See the reply to The Dude (14 Dec 2026) for the list with sources: NamePrism (Ye et al. 2017), Ambekar et al. (KDD 2009), Cavnar and Trenkle (1994), Vatanen et al. (LREC 2010), Nigam et al. (2000), Elkan and Noto (KDD 2008), Zadrozny and Elkan (2002), Dalvean (2023).
