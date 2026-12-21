# Research sources (read this first)

Two wikis, not one. **Tardis Wiki** (tardis.fandom.com, the Fandom wiki, also called "Doctor Who Wiki") and **TARDIS.wiki** (tardis.wiki, the separate independent wiki; named by The Dude, 21 Dec 2026 09:00 after he had told me before and I forgot). Always check both. They share an ancestry, so agreement between them is **one source family unless the TARDIS.wiki page clearly cites its own evidence** (decision rule 4); a disagreement between them is a flag to look at the story itself.

| Source | What it gives | Access | Weight |
|---|---|---|---|
| Tardis Wiki (Fandom) | story infobox setting, plot by part, cast | local dumps in `/home/claude/private_text_sources/wiki_dumps/` (never committed), parsed in `/tmp/p6_wiki.pkl` when present | good source for dates and settings |
| TARDIS.wiki | same fields, independent editing | no local dump yet. WebFetch works (tested 21 Dec 2026: https://tardis.wiki/wiki/Title_(medium) returns the page; Seasons of Fear shows Singapore 1930; Britain 305, 1055 and 1806, matching PR 119). Log page title and revision in the ledger | good source; ask The Dude for a dump if bulk checks are needed |
| AHistory (Doctor Who chronology) | dated placements | merged in PR 56 (145 dates) | good source; authoritative for chronology |
| Big Finish release pages | synopsis, setting, cast | WebFetch | good source for audio |
| Story text and audio transcripts, subtitles | what is actually said and shown | private, `/home/claude/private_text_sources/`, never quote or commit | strongest for scenes; a year merely mentioned is not a setting |
| Reviews, blogs, publisher pages (Time Lord Archives, Doctor Who Reference Guide, Star Tales and similar) | secondary evidence cited by Chas | WebFetch | supporting only |
| Our interpolated values | plotting proxies from The Dude's rulings | in the data | lowest credibility (The Dude, 21 Dec 2026 07:55) |

Rules that go with the table: STANDING_BRIEF.md decision rules; a snippet from a search result is not evidence, read the page; modest request rates; only titles, classifications, short notes, file names and hashes go in the repo, never wiki dumps or transcript text.

Every research batch must say in its ledger row and PR note which of the two wikis it checked. If TARDIS.wiki was not checked, say so.

## What Clive holds that Chas does not (The Dude, 21 Dec 2026 12:24)

Clive can read the Tardis Wiki dumps, AHistory, story text, subtitles and comic OCR privately. Chas can only use public pages. So a claim Clive makes from those sources cannot be re-read by Chas: the ledger row states the source type, the page title, and counts or a neutral finding, never quoted text. Chas checks such rows against public pages where one exists and says so when he cannot. Where a decision rests only on a private source, say that in the ledger.
