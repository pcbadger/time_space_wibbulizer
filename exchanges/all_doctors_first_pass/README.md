# All Doctors first pass (location, y, year, transit)

Requested by The Dude, 12 Dec 2026 06:52: first-pass locations and dates for all the Doctors, then back to the Third Doctor audio.

What this is: one row per source story (prose, comics, games, audio) for Doctors 4 to 15, the War Doctor and the Fugitive Doctor, per `build_first_pass_v1.py` (rerun from the repo root). One beat per story, no splitting. It follows build guide 8.5 and 8.6 (first-pass rule, transit defaults).

Rules used: a title or collection keyword gives a place band (Moon, Mars, Paris, Gallifrey, alien world and so on); otherwise the row takes the median y of that Doctor's existing beats; the year is the median year of that Doctor's existing TV beats (a labelled proxy); transit is the single-beat TARDIS default (`vortex`). Every row is `year-placeholder`, low or low-medium confidence, and says which rule produced it.

What it is not: not verified, not a plotted visit, not a beat. Presence of the Doctor is listing-level only. Rows whose normalised title already matches an existing beat in `data/doctor_NN.json` are skipped (counted in `summary_v1.csv`); a title that differs slightly from an existing beat will show here as new, so some rows are probably existing beats under another name. Cameo and multi-Doctor rows are not yet separated. Doctors 1 and 2 are done elsewhere and Doctor 3 has its own pass (Third Doctor branch). Pre-Hartnell and spin-offs are not covered. `data/*.json` is read, never written.

`summary_v1.csv`: per Doctor counts (new rows, keyword rows, default rows, skipped title matches).

## v2 refinement (12 Dec, Theory: Timeline pages)
`timeline_dates_v2.py` applies dates from the Tardis Wiki "Theory: Timeline - Doctor Who universe" page (community-compiled, not verified) to rows whose normalised title and medium match one timeline entry: 175 rows changed in `doctor_NN_first_pass_v2.csv` (year, yearLabel, date_basis, flags `timeline-date` or `timeline-date-approx` for wildcard years such as 29XX, taken as mid-range). Rows with several timeline entries, entries marked SOURCE?, unusable text, and the generic title "Christmas Special" are logged in `refinements_v2.csv` and not applied. Location, y and transit unchanged (date does not set place). Multi-Doctor strips such as Running to Stay Still match under several Doctors and need an identity check.

## v3 bulk revision (Chas review of aa817c8)
`build_first_pass_v3.py` replaces v1/v2 as the working output (`doctor_NN_first_pass_v3.csv`, `disposition_v3.csv`, `summary_v3.csv`; theory page text kept in `theory_timeline_extract_v1.txt`). (1) Every source row is kept and keyed doctor+medium+source ID with a disposition (new_candidate, matches_existing_beat, same_title_other_source); same-title rows across media are no longer dropped and are not counted as new beats. (2) War and Fugitive Doctor have no existing file, so location, y and year are blank/unknown, not medians. (3) Keyword locations are leads only and medians are graphical placeholders (flags keyword-lead, placeholder-location). (4) Timeline dates keep the original text and source; only plain single dates change `year`; c./Before/After/Between/Early/Late/ranges/wildcards/"or" go to `year_approx` with flag timeline-date-approx and leave `year` as placeholder; SOURCE? checked on the entry and next two lines; 19XX held; confidence not raised. (5) participation_hold and split_candidate columns present; transit default flagged unverified. v1 and v2 files kept for history.

## v4 (DiscContinuity Guide, supplied by The Dude 12 Dec 07:19 as reliable)
`apply_disccon_v4.py` reads `sources/disccon_extract_v1.csv` (the "Location:" line of each page of disccon.zip: Doctors 4 to 8 main-range audio, Dalek Empire, Unbound, Other) and writes `doctor_NN_first_pass_v4.csv` from v3: 191 audio new candidates matched by title within the Doctor's folder; location = line head (cut at Links/Q.v/Untelevised/brackets) tagged "(DiscCon)", raw text kept in `disccon_location_text`, y by keyword lead on that text; a year changes `year` only when the head holds one plain 4-digit year (57 rows), otherwise `year_approx` with disccon-date-approx. Multi-place or multi-date lines (e.g. The Foe from the Future: 1977 and 4000AD) take the first year only and are beat-split candidates, not split. Not applied: Fourth Doctor Adventures and other ranges the guide does not cover; no confidence raised; log in `disccon_applied_v4.csv`.

## planet_pages_leads_v1.csv (planets1.zip, 75 planet pages)
Tardis Wiki planet pages matched by story title to v4 rows: 34 hits. Most pages only record a past visit or a recollection, so they are NOT story settings: 10 hits (6 planets) are setting leads (Hysperikos Prime, Ormelia, Benelisa, Mirphak, Galspar, Palmorio), 6 rows are Spiral Scratch alternate-timeline planets (held), the rest are mention-only. Leads only: no v4 row changed, no date taken from these pages. The zip holds no Third Doctor planet pages.

## planets_first_leads_v1.csv (planets1st.zip, 93 planet pages, mostly First Doctor)
101 title hits, of which 78 are First Doctor stories already stored in `data/doctor_01.json` (read only, frozen; no change, no comparison claimed beyond title match). For Doctors 4-15 only 3 are setting leads (Bukol, Refkeet Nine, Planetoid 50); the rest are mentions or title collisions with a First Doctor story. Leads only; no v4 row changed.

## owner_changes_log_v1.csv (12 Dec 09:50)
Planetoid 50 row (D10 row1110) changed to Planetoid 50, y 12 on The Dude's instruction. The Glass Princess rows for Doctors 4-8 changed from placeholder to "Unnamed planet (Clio's planet, at war with Dolmara)", y 12, from the Tardis Wiki page he supplied (one story, eight Doctors visit; year left as is). Old and new values logged.

## short_stories_epub_checks_v1.csv (Short Stories zip, 6 epubs)
None is a Third Doctor story. Continuity Errors: the Doctor appears only as a subject of a 2643 lecture (hold on both existing rows). No v4 row changed.

## Owner-added rows (12 Dec 10:09)
OWNER-0001 What I Did on My Holidays added to Doctor 9 (Devon, Dec 2006, Ninth Doctor and 2006 date per the owner). OWNER-0002 to 0004 added to Doctor 8: Scream of the Shalka and The Feast of the Stone (Shalka Doctor) and The Curse of Fatal Death (Curse of Fatal Death doctors). Rule from the owner: most variant Doctors attach to the most relevant main Doctor. Locations and dates for Scream of the Shalka and Curse of Fatal Death are not researched yet. Variant stories I know of but were not asked for are not added.

## novel_text_year_leads_v1.csv (EDA 76, NSA 31, VNA 61 epubs: 166 novels)
All 166 epubs read into text; 147 match a stored beat in data/doctor_NN.json (read only) and 150 match a v4 row. Where a stored year is not within 3 years of any of the five most frequent year numbers in the body, it is listed (108 pairs: 21 strong, 20 medium, 67 weak). Strong cases include stored years that look like timeline guesses against text-stated dates: The Domino Effect (stored 3890, text dateline 17 April 2003), The Sleep of Reason (2002.5/2005.1 vs December 1903 diary), Dark Progeny (3640 vs 11.9.2847 headers), So Vile a Sin (3030 vs January 2982), Godengine (2550 vs 2157). Leads only; keyword counts are not a reading; no stored beat or v4 row changed. Applying text over stored values needs the owner's go-ahead per story.

Correction to the novel match counts (10:30): my "147 match a stored beat" understated it because epub filenames carry author names and series prefixes (Timewyrm, Cat's Cradle). After re-matching by hand only six EDAs have no stored beat: Dreamstone Moon, Autumn Mist, Frontier Worlds, Coldheart, The Infinity Race, The Crooked World. All six have v4 rows. Interference Book One/Two and Vanderdeken matched stored beats but not v4 rows by title only. Two more year leads added (The Death of Art, The Taking of Planet 5): 110 pairs.

## Applied 12 Dec 10:3x on The Dude's "yes": four text-dated corrections (data/doctor_07.json, doctor_08.json)
EDA-68 The Domino Effect: London, 17-20 April 2003 (running headers; was ~3890 planet). EDA-41 Dark Progeny: Ceres Alpha, 2847 (was 3640). VNA-56 So Vile a Sin: Sept 2981 to Jan 2982 (was 3030). VNA-51 GodEngine: May 2157 (was 2550). The Sleep of Reason NOT changed: the only year in the text is a December 1903 diary read about a hundred years later, so stored 2002.5/2005.1 is consistent. The other 17 strong leads and all medium/weak leads are not applied.

## Six new Eighth Doctor beats (12 Dec 10:3x, on The Dude's instruction)
Added to data/doctor_08.json from the epub text: EDA-N11 Dreamstone Moon, EDA-N24 Autumn Mist (Dec 1944 INFERRED), EDA-N29 Frontier Worlds, EDA-N33 Coldheart, EDA-N57 The Crooked World, EDA-N61 The Infinity Race. Only Autumn Mist has a usable date; the rest carry the graphical placeholder year 2001 with the year-placeholder flag. Ids are new (EDA-N..) because the stored EDA-NN ids do not follow the epub list numbers.
