# HTML conversions added to input_data (research source material, no data changes)

Saved Tardis wiki pages (HTML) that had no matching file in `input_data/markdown` or `input_data/csv` were converted: 106 markdown files and 93 CSV files, listed in `html_conversion_log.csv` (page title, output file, source HTML file).

- **Matching rule:** an HTML page counts as already present if its page title (or file name) matches an existing markdown or CSV file in `input_data`. Existing files were not touched or overwritten.
- **Duplicates:** where the same page was supplied several times, the largest HTML file was converted once.
- **Pages with a table of 10 or more rows (or an "Appearances" table of 2 or more)** are converted to CSV in the same shape as the existing CSVs: one row per table row, a `<column> url` column where cells carry links, rowspans expanded, and a leading `section` column when a page has several tables. Other pages are converted to markdown with a title line and a `Source:` line, links made absolute (the repeated `"title"` text after each link is dropped), images removed.
- **Not converted:** the Graph Lord application HTML files and the page-fetcher script.
- **Checked:** the converter reproduced the existing `Jo Grant Appearances.csv` apart from stray whitespace in two cells. The other conversions have not been checked row by row. They are source material for research, and nothing in `data/` or `docs/` changed.

## Known limitations (from review, not yet fixed)
- Some markdown files contain literal `[TABLE]` placeholders where a complex table was dropped by the converter (for example the Legacy video game page, the "Looking for a Dress" story page and the John Who page). The tables are not preserved there. Treat those pages as incomplete and use the original saved HTML for the table content.
- `Category First Doctor short stories.md` holds only a heading and a `Source:` line: the category entries were not captured.
- The CSV conversion only kept tables of 10 or more rows (2 or more for Appearances pages). Smaller tables were left out, so some CSVs are partial (for example `The Companion Chronicles.csv` has no Series 1 or 2, and `Second Doctor audio stories.csv` has only two sections). Do not read a CSV as an exhaustive list.
- A cell with several links keeps only its first link. The `Source:` lines give the wiki site, not the exact page, and no hashes or licence notice are recorded.
- Only one file was checked against an earlier conversion. These files are secondary research material: appearance listings and release years are not evidence of participation or setting.

## Addendum 11 Dec 2026: three more pages
Added `Fugitive Doctor.md`, `Ninth Doctor Non-valid sources.md` and `Fifteenth Doctor Non-valid sources.md`, converted from pages The Dude supplied, with the same converter. The "Non-valid sources" pages cover items the wiki marks as not valid (for example the Blue Peter segment and the Doctor Whoah! comics). The Dude confirms they are valid for this dataset, so the NOTVALID tag is not an exclusion. Not checked row by row; the known limitations above apply.

## Addendum 11 Dec 2026 (2): companion pages
Converted the 131 pages in `tardis_pages_6.zip`: 36 CSV and 95 markdown, no existing file overwritten or skipped. Log: `html_conversion_log_companions_2026-12-11.csv`, which also records each page canonical URL; markdown `Source:` lines carry the full page URL. Pages without a wikitable of 2 or more rows (11 Appearances pages, for example Nardole) came out as markdown lists. `Captain Jack Harkness.csv` is not an Appearances page; the bio page converted to CSV because it holds a long table. 21 requested pages did not arrive: 14 Doctor Non-valid sources pages, Vicki, Bret Vyon, Oliver Harper, Captain Jack Harkness, Madame Vastra and Handles Appearances, and Lady Serena. The same known limitations apply (not checked row by row).

Addendum 11 Dec 2026 (3): five more pages from The Dude (Vicki Pallister and its Appearances, Jack Harkness Appearances, the "Jack Harkness" page, Vastra Appearances): 4 CSV and 1 markdown, log `html_conversion_log_companions_batch2_2026-12-11.csv`. Still missing: Bret Vyon, Oliver Harper, Handles Appearances, Lady Serena and the 14 Doctor Non-valid sources pages.
