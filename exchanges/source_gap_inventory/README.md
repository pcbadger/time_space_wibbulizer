# Source gap inventory for Doctors 3 to 15 and spinoffs (basic, research only)

A first-pass look at what `input_data/` holds for each Doctor and where major inputs look missing or thin. It checks file presence and row counts only. It does not check that every story is listed, and nothing in `data/`, `docs/` or production is changed.

Files:
- `doctor_source_matrix.csv`: per Doctor, dataset beats now, rows in each master (prose pass60, audio, comics pass37, games pass11), rows in `doctor_appearances_all.csv`, and which per-Doctor listing files exist (csv, markdown, or MISSING).
- `companion_page_check.csv`: for 126 cast-list companions and recurring allies, whether an Appearances or biography file with a matching name exists in `input_data` (match by name, with aliases for Brigadier, Charley, C'rizz, Molly and Osgood).

## Main findings

**1. Per-Doctor listing files (from the matrix).**
- Complete (Appearances, audio, comics, novels, biography, other realities): First to Eighth, Tenth, Eleventh, Twelfth.
- Ninth: no comics or novels CSV (markdown pages only), no Other realities page.
- Thirteenth: novels in markdown only, no Other realities page.
- Fourteenth: no audio page (may be none exist: confirm), comics and novels in markdown only.
- Fifteenth: audio in markdown only (5 audio rows in the master), comics CSV present, novels markdown only, no Other realities page.
- War Doctor: no dataset file at all (`data/` has `doctor_01` to `doctor_15` and `spinoffs` only); novels markdown only.
- Fugitive Doctor: Appearances CSV only; no biography page (a Fugitive audio series markdown page exists but the biography and comics/novels pages are missing).
- Appearances CSVs exist for the War, Fugitive and Valeyard and Curator figures, but none has a dataset file.

**2. Master files versus the Appearances list (possible gaps, not proven).** The prose master (pass60) has fewer rows than the Appearances lists for later Doctors: Ninth 23 vs 43, Tenth 111 vs 136, Eleventh 69 vs 104, Twelfth 43 vs 72, Thirteenth 36 vs 55, Fifteenth 11 vs 23. Comics master (pass37) is smaller than the comics listed in Appearances for the classic Doctors (First 71 vs 86, Fourth 101 vs 121, Tenth 251 vs 300). These differences may be intended exclusions (reprints, prose listed as short stories) but each needs a reconciliation when that Doctor starts.

**3. Companion pages.** 86 of 126 cast-list companions and recurring allies have no matching Appearances or biography page in `input_data`. Notably missing for long-running companions: Ian, Barbara, Susan, Vicki, Steven, Dodo, Katarina, Sara Kingdom, Adric, Nyssa, Tegan, Turlough, Harry Sullivan, Romana I and II, K9 (all marks), Kamelion, Brigadier-era allies Benton and Yates, Amy, Rory, Martha, Donna, Mickey, Jack, Clara, Bill, Nardole, Graham, Ryan, Yaz, Dan, Ruby Sunday, Belinda, River Song, Wilfred Mott, Vastra, Jenny, Strax and Osgood. Present (appearances pages): Jamie, Zoe, Victoria, Ben, Polly, Jo, Liz, Leela, Sarah Jane, Peri, Mel, Rose, Brigadier, and the Big Finish and EDA/VNA companions (Charley, Evelyn, Fitz, Anji, Sam, Lucie, Helen, Liv, Izzy, Trix, Compassion, C'rizz, Frobisher, Bliss, Molly, Tania, Mary Shelley).
This matters for the new `friends` and `foes` columns: most TV-era companions have no listing to cross-check against.

**4. Cast-list "Missing" expansions.** `docs/cast_list.csv` already flags 30-odd entries as "Missing" expansions (Big Finish, DWM comics, Titan comics, TV specials, stage plays, Nu-Who, SJA, Flux, VMA/VNA novels, Shalka, War Doctor, Curse of Fatal Death). These characters (for example Erimem, Nova, Destrii, Fey Truscott-Sade, Astrid Peth, Karvanista, Handles, Grant Markham) have no source pages here.

**5. Spinoffs.** `input_data` has Torchwood (three CSVs) and Big Finish Companion Chronicles, Short Trips and Interludes lists. There are no listing files for The Sarah Jane Adventures, K-9, Class, Bernice Summerfield, Jago and Litefoot, UNIT audio, Gallifrey, Counter-Measures and similar. `data/spinoffs.json` has only 57 beats. The scope of "spinoffs" needs The Dude's ruling before any of those are sourced.

**6. Other input areas that look thin or absent.**
- Doctor Who Magazine comics: `DWM comic stories` and `backup` CSVs exist; other comic families (TV Comic present; Doctor Who Adventures, Marvel UK, IDW, Titan) are covered by the comics master and Appearances only, with no per-family listing pages beyond a few.
- Annuals: only the 2025 Official Annual; no earlier annuals or Target novelisation lists (the latter may be out of scope).
- TV: `List of Doctor Who television stories` and the multi-Doctor list exist; stage plays, charity specials and webcasts appear in Appearances only.
- Games: pass09 and pass11 masters cover games and live productions; no per-game pages other than Legacy and Lost in Time.
- Thirteenth Doctor novels and Fifteenth audio exist as markdown, which the converter may have truncated (PR #5 known limitations: `[TABLE]` placeholders and partial tables). Check these pages first.
- `Series 1 Redacted` exists as CSV and `Series 2 Redacted` as markdown only.

## Suggested priority
1. Ruling on spinoff scope and on whether War Doctor and Fugitive Doctor get their own dataset files.
2. Ninth to Fifteenth listing gaps (point 1) and the Fourteenth audio check.
3. Reconcile prose and comics master versus Appearances (point 2) at the start of each Doctor's work.
4. Obtain companion pages for the long-running companions (point 3) before the friends/foes pass for that Doctor's era.

## Limits
Name matching for companions is by filename only. A page may exist under a different name. Row counts compare differently built files and are indicators only.

## Rulings from The Dude (11 Dec 2026, 13:07) and updates

- **War Doctor** is bundled in with the Ninth Doctor (no separate dataset file).
- **Fugitive Doctor**: one dataset file covering all of the pre-Hartnell Doctors (not just the Fugitive). The Fugitive biography, comics, novels and audio pages that the matrix shows as MISSING do not exist on the wiki, so they are not gaps. (The wiki's own `Fugitive Doctor` page has now been supplied and converted.)
- **Spinoffs**: all will be included eventually. For now only spinoff episodes in which a Doctor appears are in scope, and each Doctor's Appearances page is the source of truth. No other spinoff sources are needed at this stage, so point 5 above (SJA, K-9, Class and the rest) is withdrawn for now.
- **Fourteenth Doctor audio**: none exists. Not a gap.
- **Ninth Doctor comics and novels**: there are few, which is why they are markdown only. Not a gap.
- **Companion pages**: the missing-companion list is in `companion_fetch_list.txt`, prepared for the page fetcher (`companion_page_fetcher.html`, sent to The Dude). It has 14 "Non-valid sources" pages first, then 52 companions or allies with biography plus `/Appearances`, then 34 minor or comic/audio-only characters with biography only. Page titles are best guesses at wiki names; the fetcher logs any that fail.
- **Pages titled "Non-valid sources" are valid inputs.** The wiki labels some sources "not valid" (for example the Blue Peter segment, the *Doctor Whoah!* comics, the *Trip of a Lifetime* trailer). The Dude confirms they are absolutely valid for this dataset. Consequences: (a) any NOTVALID medium tag in `doctor_appearances_all.csv` (three Fifteenth Doctor rows: *Find the 600!*, *The Fifteenth Doctor Audition Piece*, *It's Christmas Time!*) is not an exclusion flag; (b) every Doctor probably has a `Doctor/Non-valid sources` subpage, and only the Ninth and Fifteenth are in `input_data` so far; the other Doctors' subpages are first in the fetch list; (c) the existing Appearances CSVs may omit these items, so the Ninth and Fifteenth need a check against the new pages.
- The Ninth and Fifteenth Non-valid sources pages and the Fugitive Doctor page are converted and offered in a separate import branch.
