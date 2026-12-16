# Story-level broad-class pass v1 (read-only)

Beats left unknown by the first pass: 1976, in 1793 stories plus 19 untitled beats (see broad_class_untitled_v1.csv).

Stories with a wiki page found: 1337; with no page: 456.
Stories fully resolved: 468 (500 beats).
Setting known but species or era open: 280 stories.
Mixed earth/space: 104 stories. Still unknown setting: 941 stories (1038 beats).

## Result by setting / species / era (stories)

* unknown / - / -: 941
* earth / - / present: 267
* space / unknown / -: 181
* mixed / - / -: 100
* space / alien / unknown: 83
* space / human / future: 64
* earth / - / future: 56
* earth / - / past: 43
* outside / - / -: 15
* space / alien / future: 12
* earth / - / unknown: 7
* space / alien / past: 6
* space / alien / -: 6
* space / alien / present: 5
* mixed / - / present: 4
* space / - / -: 1
* space / unknown / future: 1
* earth / - / -: 1

## Unknown setting by media (stories)

* Audio: 246
* Short story: 189
* Comic: 184
* Prose: 103
* TV: 67
* Interactive: 49
* footnote (scene in another story): 36
* Novel: 30
* Other: 18
* Video: 12
* Live: 7

## Accuracy check (first method, wiki infobox and plot)

Run against 330 stories that already had strong placement and a wiki page: setting agreed for 266 (81%), era (Earth only) for 121 of 141 (86%). Compared with the first-pass word rules, not a human ruling. Not re-run for the later sources below.

## Sources, in the order used

1. The Dude's rulings (`broad_class_rulings_v1.csv`).
2. Tardis wiki dumps held locally: infobox setting, plot sections, and category tags (set in a place, year, century, far future, outside time and space). Plot years alone are not trusted for alien space.
3. AHistory year (independent of the wiki); where sources disagree on era, the midpoint is used and the disagreement is written in the evidence column.
4. Local story texts (anthology epubs, novels): low confidence; 3+ mentions of a year with matching places used by hand for a few.
5. Doctor Who Magazine OCR text (`dwm_clues_v1.csv`): searched for each weak title; the OCR is column-interleaved and mostly adverts and listings, so only six strip guides and contents pages gave a usable clue (`broad_class_clues_v1.csv`).
6. Adaptation links (`adaptation_links_v1.csv`): an adaptation shares its parent's class; a mixed parent makes the adaptation mixed.

Source text is read in memory or from the private store and is never copied into the repo; only classifications, page titles, issue numbers and short evidence notes are recorded.
