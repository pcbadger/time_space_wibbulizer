# Resolving wiki date conflicts: a working guide

Written 14 Dec 2026 while resolving the first 343 conflicts (Clive). Purpose: make the next conflicts, and the conflicts that new wiki dumps will bring, quick to settle. The rule behind it is The Dude's: story text first, then the wiki and Lance Parkin; where the wiki gives a date and an existing date that is not from story text disagrees, the wiki wins, the old value is kept for audit, and midpoints are labelled plotting proxies. Build guide 7.54 has the full text of the rules.

## The files

| File | What it is |
|---|---|
| `wiki_date_conflicts_v1.csv` | Every beat whose existing, non-pool date lies outside the wiki's date for the same story. Made by `p2_wiki_conflicts.py`. Regenerate after any change to the data or the dumps. |
| `wiki_conflict_story_check_v1.csv` | The one-by-one check of the doctor+title and title+media rows: same story, same story in another form, scene beat, footnote, different story, unsure. |
| `wiki_conflict_decisions_v1.csv` | Every ruling about a single beat (APPLY, KEEP or HOLD, with the reason). The triage tool reads it first, so a decision is never made twice. Add a row here to settle a conflict. |
| `wiki_conflict_triage_v1.csv` | The tool's verdict on every current conflict: the action and why. |
| `beat_corrections_v1.csv` | Where the replacements go (year and yearLabel). Each row keeps the old year, label and source and the wiki page and dump revision. |

## Run it

From the repo root, with the dumps in `private_text_sources/wiki_dumps/`:

1. `python3 -I p2_wiki_conflicts.py` (list the conflicts).
2. `python3 -I p2_conflict_triage.py` (classify them; read `wiki_conflict_triage_v1.csv`, look at HOLD and CHECK TEXT rows first).
3. Add decisions for the HOLD rows to `wiki_conflict_decisions_v1.csv`, rerun step 2.
4. `python3 -I p2_conflict_triage.py --apply` (writes the APPLY rows to `beat_corrections_v1.csv`), then rebuild: `master_beats.py`, `build_v2.py`, `id_maps.py`, the app load test, and `tools/test_p2_period.py`.

## The decision tree (in this order)

1. **Already corrected or ruled?** Stop. The decisions file wins.
2. **Is the match the same story?** Doctor+title+media: yes. Doctor+title or title+media: check the wiki page's Doctor, medium, author and series against the beat (the beat's label usually names the range and author). Same title does not mean same story: Casualties of War, Endgame, The Collector, The Iceberg and Time of Your Life each name two works.
   - Wiki page is the novelisation or audio adaptation of the beat's story: **KEEP**. The original's own page governs; the adaptation page is noise.
   - Different work: **KEEP**, never takes the wiki date.
   - Cannot tell (wiki names no Doctor, anthologies differ): **HOLD**, say what is needed.
3. **Is the beat a scene of a multi-beat story** (title ends "(2. Planet Kastria)" or the story has several beats)? **KEEP.** The wiki date is the story's, not the scene's.
4. **Is the beat a multi-Doctor story** where the wiki gives one Doctor's part (Zagreus, Once and Future, The Five Doctors)? **KEEP.**
5. **Is the existing date compatible?** Inside the wiki period, or within 3 years of a wiki year: **KEEP** (precise date kept with its provenance).
6. **Is the story text held** (`private_text_sources`)? **CHECK TEXT**: story text beats the wiki.
7. **Anything else: APPLY.** That includes labels that look exact (a year with a source, an owner master list year, a theory timeline listing, DiscCon): the wiki still wins unless the text says otherwise (The Dude, 13:21).

## What the wiki gets wrong (check before applying)

- **A wiki value that comes from category tags only** (no infobox setting) is weaker than one from the infobox. Several year tags (1066 and 1980), a year tag outside the century tag (1925 and the 3rd century), or "alternate timelines" mean a split or multi-era story: hold. The code now refuses these (`tags_consistent`); the Futurists and Backtrack were the cases.
- **A setting with several dated parts** ("Pompeii, 1980; 23-24 August 79") is a frame plus a main story: not one date. A setting like "1970s and 9 February 1855" is a split.
- **Early, mid, late, end of, turn of, prehistory** in the setting: hold, do not use a midpoint.
- **Centuries with three digits** ("392nd century") were once read as two digits; check any century above the 99th.
- **"Untitled"** stories are never matched on the title.
- **Frames and flashbacks:** a story with a modern frame around a historical story often has a year tag for the frame only. The Story & the Engine has the tag 2019 and is set in Lagos in 2025: held.
- **TV episodes with a broadcast-era setting** and a lone year tag: check the episode before replacing.

## What the old dates got wrong (why the wiki usually wins)

Existing dates on first-pass beats often came from the Doctor's era or a companion's timeline, not the story's setting: The Face-Eater 1998 (Sam's timeline) against Proxima 2 in 2132; Grimm Reality 2001 against 2890; Bunker Soldiers 1961 against Kiev in 1240. A date that is the publication year, a broadcast year, a Doctor-era placeholder or an interpolation is almost always wrong, and a label that says "approximate", "interpolated" or "midpoint" is a proxy by definition.

## Patterns that settled many rows at once

- A beat filed under the wrong Doctor with the right title, medium and author is the same story; apply the wiki date and note the Doctor mismatch for the later Doctor-file check (Kingdom Builders, Wolfsbane, Freedom, The Houseguest).
- An existing range or midpoint ("Victorian era 1837 to 1901", "19th-century midpoint") that contains the wiki date: apply the narrower wiki date.
- Stories set outside time and space, in dreams or entirely in the TARDIS have their own rule (build guide 7.54): neighbouring dates, not the wiki.

## Still open when this guide was written

Four HOLD rows in `wiki_conflict_decisions_v1.csv` (The Dark Planet, Suitors Inc., Visiting Hours, The Story & the Engine) and the pool gaps in `pass2_gaps_v1.csv` (see build guide 7.54, "Gaps after the dumps so far").

## Text date recheck (14 Dec 2026, `p3_text_dates.py`, `p3_text_report.py`, `date_recheck_text_v1.csv`)

Every year in each of the 279 story texts is collected with its context (publication boilerplate near "copyright", "first published", ISBN and similar is dropped) and scored by a model trained on the 109 novels and short stories whose wiki page gives a single-year setting. Findings:

- The first year found is right (within a year of the wiki setting) only 37% of the time; the most frequent year 53%; the model's top pick 74% of the time when the true year appears in the text at all. The true year appears in the text for 73% of these stories, so about a quarter never state it.
- The model's probability is calibrated on held-out texts: P of 0.7 or more is right 94% of the time (32 texts), 0.5 to 0.7 is right 67%, below 0.5 is right 21 to 39%. A year with only one or two mentions is right just 36% of the time, so "high" also needs three or more mentions.
- Result over the 226 story-level beat rows with a text (scene rows, footnote rows and non-prose media excluded): 64 text agrees with the existing date, 1 pool beat gets a text-only proposal, 13 existing dates are contradicted by a high-confidence text year (kept, listed for review), 8 medium and 21 weak are held, 119 held because the existing date is not contradicted or the text is not decisive.
- Of the 13, four also have a single-year wiki setting that agrees with the text (Business Unusual 1989, Atom Bomb Blues, The Turing Test, Empire of Death 1863); several others are multi-era stories (Time Zero, The Shadows of Avalon) where one text year cannot decide, and The Book of the Still is a text error (the wiki and the existing date agree on 4009).
- Nothing in the data was changed. A text year is a story-level pick, so it never replaces the date of a scene beat.

Applied 14 Dec 2026 15:07 (The Dude: "yes please"): of the four text-and-wiki conflicts, two were corrected (Business Unusual to 1989.5, The Turing Test to 1945.5, via `beat_corrections_v1.csv` with the old values kept). Two were not real: Atom Bomb Blues (existing 1945.54 already matches the wiki's 1945; the text's 1944 is within a year) and Empire of Death (the text file is the 5th Doctor novel, 1863, and the existing 5th Doctor beat already says 1863.13; the 15th Doctor beat of the same title is the 2024 TV story). Lesson: a text file must be matched to the right Doctor as well as the title, as with the wiki same-title pages.

## Location recheck of story texts and wiki settings (14 Dec 2026)

`p3_text_locations.py` counts capitalised place names (gazetteer plus planets list) in each story text and compares the most frequent one, and the wiki infobox setting, with the beat's current location. Output `location_recheck_text_v1.csv` (no story text, only counts). Nothing is written to the data.

Result over 7,536 beats: 5,307 have neither a text file nor a wiki setting that names a listed place (mostly audio, comics and short stories with no text), 1,174 agree with the current location (1,066 of them not pool beats), 600 held as weak, 427 pool beats where the wiki setting names a place (pass 2 already handles those), 15 conflicts, 13 proposals. On inspection none of the 28 is safe to apply: the top "place" is usually a common word or a person (Legion, Thursday, Jupiter, Purgatory, Coralee), a region word where the current value is already more specific (London against "England"), or a Time Lord story where Gallifrey is the topic (Cold Fusion). The recheck therefore confirms the existing locations rather than changing any; the real gap is the 2,673 pool beats with no source text, which needs more wiki pages, not more analysis of the texts we have.
