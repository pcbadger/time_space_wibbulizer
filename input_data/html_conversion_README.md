# HTML conversions added to input_data (research source material, no data changes)

Saved Tardis wiki pages (HTML) that had no matching file in `input_data/markdown` or `input_data/csv` were converted: 106 markdown files and 93 CSV files, listed in `html_conversion_log.csv` (page title, output file, source HTML file).

- **Matching rule:** an HTML page counts as already present if its page title (or file name) matches an existing markdown or CSV file in `input_data`. Existing files were not touched or overwritten.
- **Duplicates:** where the same page was supplied several times, the largest HTML file was converted once.
- **Pages with a table of 10 or more rows (or an "Appearances" table of 2 or more)** are converted to CSV in the same shape as the existing CSVs: one row per table row, a `<column> url` column where cells carry links, rowspans expanded, and a leading `section` column when a page has several tables. Other pages are converted to markdown with a title line and a `Source:` line, links made absolute (the repeated `"title"` text after each link is dropped), images removed.
- **Not converted:** the Graph Lord application HTML files and the page-fetcher script.
- **Checked:** the converter reproduced the existing `Jo Grant Appearances.csv` apart from stray whitespace in two cells. The other conversions have not been checked row by row. They are source material for research, and nothing in `data/` or `docs/` changed.
