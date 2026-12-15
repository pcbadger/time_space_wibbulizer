# AHistory (Parkin and Pearson, Mad Norwegian 2007) as a dating source

Private OCR of the scan (not committed). The Dude rates it on a par with the wiki, with detailed dating guidance. In its footnote section the bold grey numbers are reference numbers, not dates (The Dude, 14 Dec 2026).

Its dating rules (from the introduction): every story is in one universe; each date carries its source, usually dialogue; undated stories get an explicit arbitrary year with reasoning in the footnotes; dates suggested by other compilers are listed; history is as in the real world; information is taken literally unless contradicted; Gregorian AD; a year is 365 days; "N years ago" is exactly N; far dates are rounded; a generation is 25 years; more advanced technology is later. Coverage ends about the Tenth Doctor's third series, so it cannot date later stories.

`ahistory_parse.py` reads the OCR and writes facts only:
- `ahistory_entries_v1.csv`: 615 dated entries (507 titles) with date label, year, whether approximate, evidence-type flags from the footnote (arbitrary or undated; behind-the-scenes source; in-story evidence; 46 titles flagged arbitrary or undated), and PDF page.
- `ahistory_vs_beats_v1.csv`: 257 proposals, nothing applied. 297 titles agree with at least one beat (floor of the beat year within a year of any AHistory date for the title, adaptations and footnote rows included). 31 titles have only weak (inferred) beat dates where AHistory gives one (medium). 226 titles have no beat near any AHistory date (low until reviewed: 201 differ by more than 5 years).

Limits: the parser recovers entries whose header line has a date, a dash and a title (about 615 of the book's far larger set); OCR garbles some years and titles (for example a few implausible far-future numbers), stories with several eras are compared on any match, and title matching is by normalised name. Every row needs a human check before anything changes.
