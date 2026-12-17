# TV Comic strip text check (16 Dec 2026)

The Dude supplied page images of 80 First and Second Doctor TV Comic strips (515 pages, about 1,000 px wide). They were OCR'd with Tesseract in a private store that is not committed. This file records facts only, no quoted text.

* 8 of the 80 strips state a year or a century in their captions. In all 8 the existing data year already agrees (several came from the wiki infobox, scene not checked). The change in `beat_corrections_v1.csv` raises only the evidence level (`dateStatus` sourced, `dateConfidence` high for a stated year, medium for a century).
* The Duellists states only the year the colony was founded (2044), not the story date. Martha the Mechanical Housemaid shows a year meter reading 19xx, digits not read. Both left as they were.
* The other 70 strips (all of them with no year in their text) give no date. Most name no planet. They stay with their existing placements.
* Each strip's pages carry the TV Comic issue date (1964 to 1969). That is a publication date, not a story date, and the data does not hold it.
* For the Clive Method, the 8 stated years are 8 hand-checkable comic rows with a text-stated date (only 1 comic was in the gold set before). They have not been used for any score. They should go into the sealed final test families (section 3.22 of docs/clive_method_v2.md) before any extractor change, not into development.

Facts per strip are in `tvcomic_text_findings_v1.csv`.
