# Story-level broad-class pass v1 (read-only)

Beats left unknown by the first pass: 2154, in 1924 stories plus 20 untitled beats (see broad_class_untitled_v1.csv).

Stories with a selected wiki page: 1475; with no wiki page: 449 (of which 0 use a local story-text fallback).
Stories fully resolved: 383 (426 beats).
Setting known but species or era open: 337 stories.
Mixed earth/space: 70 stories. Still unknown setting: 1134 stories (1254 beats).

## Result by setting / species / era (stories)

* unknown / - / -: 1134
* earth / - / present: 152
* space / unknown / -: 141
* earth / - / unknown: 87
* space / human / future: 77
* earth / - / past: 73
* mixed / - / -: 66
* space / alien / unknown: 63
* earth / - / -: 39
* outside / - / -: 29
* earth / - / future: 28
* space / alien / future: 9
* space / alien / past: 8
* space / alien / present: 7
* space / alien / -: 6
* mixed / - / present: 4
* space / - / -: 1

## Unknown setting by media (stories)

* Audio: 285
* Comic: 265
* Short story: 254
* Prose: 118
* TV: 67
* Interactive: 49
* footnote (scene in another story): 47
* Other: 18
* Novel: 15
* Video: 9
* Live: 7

## Accuracy check (first method, wiki infobox and plot)

Run against 330 stories that already had strong placement and a wiki page: setting agreed for 266 (81%), era (Earth only) for 121 of 141 (86%). Compared with the first-pass word rules, not a human ruling. Not re-run for the later sources below.

## Sources, in the order used

1. The Dude's rulings (`broad_class_rulings_v1.csv`).
2. Tardis wiki dumps held locally: infobox setting, plot sections, and category tags (set in a place, year, century, far future, outside time and space). Plot years alone are not trusted for alien space.
3. AHistory year (independent of the wiki); where sources disagree on era, the midpoint is used and the disagreement is written in the evidence column.
4. Local story texts (anthology epubs, novels): low confidence; 3+ mentions of a year with matching places used by hand for a few.
5. Doctor Who Magazine OCR text (`dwm_clues_v1.csv`): searched for each weak title; the OCR is column-interleaved and mostly adverts and listings, so only six strip guides and contents pages gave a usable clue (`broad_class_clues_v1.csv`).
6. Adaptation links (`adaptation_links_v1.csv`): linked adaptations are listed in `adaptation_inheritance_proposed_v1.csv` as proposals only (a well-placed parent could give its adaptation a class); nothing is applied until Chas and The Dude agree.

Source text is read in memory or from the private store and is never copied into the repo; only classifications, page titles, issue numbers and short evidence notes are recorded.
