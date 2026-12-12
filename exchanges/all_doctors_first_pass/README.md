# All Doctors first pass (location, y, year, transit)

Requested by The Dude, 12 Dec 2026 06:52: first-pass locations and dates for all the Doctors, then back to the Third Doctor audio.

What this is: one row per source story (prose, comics, games, audio) for Doctors 4 to 15, the War Doctor and the Fugitive Doctor, per `build_first_pass_v1.py` (rerun from the repo root). One beat per story, no splitting. It follows build guide 8.5 and 8.6 (first-pass rule, transit defaults).

Rules used: a title or collection keyword gives a place band (Moon, Mars, Paris, Gallifrey, alien world and so on); otherwise the row takes the median y of that Doctor's existing beats; the year is the median year of that Doctor's existing TV beats (a labelled proxy); transit is the single-beat TARDIS default (`vortex`). Every row is `year-placeholder`, low or low-medium confidence, and says which rule produced it.

What it is not: not verified, not a plotted visit, not a beat. Presence of the Doctor is listing-level only. Rows whose normalised title already matches an existing beat in `data/doctor_NN.json` are skipped (counted in `summary_v1.csv`); a title that differs slightly from an existing beat will show here as new, so some rows are probably existing beats under another name. Cameo and multi-Doctor rows are not yet separated. Doctors 1 and 2 are done elsewhere and Doctor 3 has its own pass (Third Doctor branch). Pre-Hartnell and spin-offs are not covered. `data/*.json` is read, never written.

`summary_v1.csv`: per Doctor counts (new rows, keyword rows, default rows, skipped title matches).

## v2 refinement (12 Dec, Theory: Timeline pages)
`timeline_dates_v2.py` applies dates from the Tardis Wiki "Theory: Timeline - Doctor Who universe" page (community-compiled, not verified) to rows whose normalised title and medium match one timeline entry: 175 rows changed in `doctor_NN_first_pass_v2.csv` (year, yearLabel, date_basis, flags `timeline-date` or `timeline-date-approx` for wildcard years such as 29XX, taken as mid-range). Rows with several timeline entries, entries marked SOURCE?, unusable text, and the generic title "Christmas Special" are logged in `refinements_v2.csv` and not applied. Location, y and transit unchanged (date does not set place). Multi-Doctor strips such as Running to Stay Still match under several Doctors and need an identity check.
