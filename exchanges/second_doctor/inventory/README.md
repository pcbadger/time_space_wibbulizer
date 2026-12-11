# Second Doctor inventory (Clive, draft 1)
`source_disposition_draft.csv`: every Second Doctor row in prose pass60 (124), comics pass37 (74), games pass11 (6) and the audio list (92), matched to `data/doctor_02.json` by exact normalised title only.
Matched: prose 47, comics 15, games 1, audio 1. Unmatched: prose 77, comics 59, games 5, audio 91. 84 of 155 beats match no source row.
Exact-title matching is crude: unmatched does NOT mean missing. The next pass is fuzzy and manual review of prose and comics, then audio research. No dates or casts are asserted here.

## Draft 2 (`source_disposition_draft2.csv`)
Adds substring and close-match (0.85) matching. Prose 47 exact + 2 fuzzy, 75 unmatched (74 labelled "2nd Doctor", 1 "Dr. Second (Dr. Men variant)"); comics 15 + 5, 54 unmatched; games 1, 5 unmatched; audio 1 + 2, 89 unmatched. 77 of 155 beats still match no source row.
Open question: the 74 unmatched prose rows labelled "2nd Doctor" (e.g. Future Imperfect, uPVC, The End, Extraction Point) may be other-Doctor stories with a Second Doctor cameo, or genuine omissions. Needs a per-row look at `appearance type` in pass60. Not decided here.

## Draft 2 follow-up: appearance type of the 75 unmatched prose rows
Medium: Prose 61, Short story 5 (+3 variants), Novel 4. Verification: all bibliography/attribution-supported.
Appearance type: "Listed incarnation; full text not checked" 27, blank 9, "Doctor listed; physical appearance not separately checked" 8, "Not assessed" 4, bibliography main/narrative 8, multi-Doctor 5, other 14.
Reading: about 48 of 75 are listed-only or unassessed. They are candidates for new beats only after the Doctor's presence is confirmed. About 27 have a narrative-role label and are the likelier genuine omissions. This is a triage, not a ruling.

## Corrections after Chas round 15
- Web of Fear (id 40) is 1965.5 / "1965 CE" in `data/doctor_02.json`; Invasion (id 45) is 1969.4. My earlier "1976.3" was wrong and had no source I can identify, so it is withdrawn. Baseline values preserved. Neither carries `unit-date`; whether to add it is an owner-ruling question.
- Pass60 holds 123 rows with doctor = "2nd Doctor". The 124th is P56-0021 "Dr. Second (Dr. Men variant)", a parody variant. Selection rule: include exact "2nd Doctor"; treat variants as excluded pending review.
- `source_manifest.csv` records paths, SHA256 and line counts. Base: origin/main 07466a2.

## Edge cases from Chas round 15
- **The Dream Masters:** ANN-68-02 is the 1968 Annual prose story (Oneiric Citadel, Ben/Polly/Jamie, year 2615). COM-2-TVC05 is the TV Comic strip "The Dream-Masters" (Oneiric Void, John/Gillian, 1967.2). The titles match but the media, companions and settings differ. Disposition: false title match, so the prose row (P31-0046) maps to ANN-68-02 only, and the comic row to COM-2-TVC05 only. Whether they are adaptations needs evidence I don't have.
- **The Indestructible Man:** pass60 P31-0074 is a Past Doctor Adventure with two beats in the JSON (PDA-69a Moon 2068, PDA-69b London 2096), so one source row maps to two beats. The DEC-5-2ND match is still unexamined; I could not confirm it from `doctor_02.json`, since it is probably a Fifth Doctor ID. Disposition for DEC-5-2ND pending.

## Pass41 revisited (record-ID prefix)
`record ID` values in pass60 carry a pass prefix (P31, P32, P38, P40, P41, P55, P56). "Pass41" most plausibly means rows with the `P41-` prefix. Pass60 has 23 such rows, of which exactly one is "2nd Doctor": **P41-0013 "Shroud of Sorrow"** (BBC New Series Adventures; appearance type "Direct encounter category; individual type not established"). The prefix is an assumption about Chas's meaning, not confirmed. Second Doctor rows by prefix: P31 117, P40 2, P32 1, P38 1, P41 1, P55 1, plus the P56 variant.

## 27 narrative-role unmatched prose rows
`prose_narrative_role_unmatched.csv` lists them (including the P56-0021 variant, so 26 plus the variant). Triage only. No dispositions asserted.

## Chas round 18 decisions carried in
See `decisions_register.csv` (D1–D7). Note: the JSON has COM-2-TVC05 at y -3.26 (Vortex & Dimensions band -03, `Math.floor(y)` = -4), outside the -3..13.99 range used for the First Doctor; recorded, not edited. DEC-5-2ND is y 1.46, London 2096.1, Jamie/Zoe; retained, flagged suspected spurious.
Work continues on PR #2.

## Comics: 54 unmatched pass37 rows
`comics_unmatched.csv`. All 54 are pass37 decision "retain" (42 checklist_supported, 11 secondary_supported, 1 user_authorised = Daleks Invade Zaos CM01-0129). Mostly TV Comic strips and annuals, plus a few Titan. Pass37 notes say "full strip not inspected" on many, so Doctor presence and placement are unverified. Status for all: candidate only.

## Audio: 92 rows
`audio_candidates.csv`: source rows only (title, collection, range) with a presence note by range. No dates, locations or casts, no beats and no child IDs. Participation of the Second Doctor must be confirmed per row (Companion Chronicles and Short Trips are the highest risk).

## v3 (derived; draft and draft2 kept as historical)
- `decisions_register.csv` (D1-D10) was missing from earlier commits (a command chain stopped when a `gh pr view` call failed), so the file named in the earlier note did not exist on the branch until this commit.
- `source_disposition_v3.csv`: 296 rows, draft2 plus before/after IDs, rationale, confidence, disposition note, source file and SHA12. Only two rows change IDs: P31-0046 (COM-2-TVC05 cross-map removed) and P31-0074 (DEC-5-2ND removed). No source row maps to COM-2-TVC05 or DEC-5-2ND now.
- `beat_flags_v3.csv`: DEC-5-2ND suspected spurious, COM-2-TVC05 coordinate review, baseline-unchanged notes for Web of Fear and The Invasion.

## Audio presence evidence (24 higher-likelihood rows)
`audio_presence_evidence_24.csv`: Doctor-presence evidence, visited location, anchor suggestion, confidence and source URL for audio rows 1-14 (Second Doctor Adventures) and 17-26 (Early Adventures). Date, location and cast fields are given only where a retrieved page states them. Confidence is mostly low because the pages are listings, not full-story checks. The Hungry Glass (row 14) is unverified (page fetch refused). No beats or child IDs proposed.

## Label correction (Chas round 5)
`beat_flags_v3.csv` used labels "WOF-id40" and "INV-id45" for the stable IDs 40 and 45. Corrected to the exact IDs, with a separate `title` column. No baseline modification. From the next revision, `confidence` will distinguish confirmed direct participation from title-match only, rather than exact vs fuzzy.

## Audio evidence v2 (`audio_presence_evidence_v2.csv`)
Derived from the 24-row file (kept as historical) using Chas's round 7 checks. New columns: `evidence_level` (individual-visit, story-level, boxset-level, listing-level, unverified), `scope`, `participation_basis` (confirmed vs inferred from boxset/listing), `source_urls`. Jamie, The Green Man, The Shroud are individual-level, Season 6B. The Hungry Glass is boxset-level only and is not a confirmed visit. Night Witches, Outliers, Morton Legacy are story-level in the Ben/Polly/Jamie cohort window, order not exact. Home Guard: no literal WWII travel inferred. Daughter of the Gods: alternate reality, with a cross-reference to the First Doctor counterpart. No dates, coordinates or transit proposed.

## Audio v2.1 (`audio_presence_evidence_v2_1.csv`, derived from v2, which is kept)
Chas round 9 refinements: Final Beginning, Wrath of the Ice Warriors and Crystal Ship upgraded to individual-visit (publisher synopsis); Haunted Windmill, Crystal Ship and Hungry Glass scope set to "divergent-world review" (not ordinary main Earth); Daughter of the Gods wording updated to a confirmed story-level encounter with scene/location uncertainty retained; Night Witches, Outliers and Morton Legacy location fields filled from the publisher notes. No dates, coordinates or child IDs.
Readiness rubric (shared): Second Doctor 20% = 2 of 10 gates (inventory readback; source-ID disposition inventory). Gates 3-10 remain: adjudication, participation, dates/proxies, coordinates/transport, cast, ordering/6B/rulings, field audit, integrated candidate.

## Prose evidence (`prose_evidence_27.csv`)
First-pass evidence for the 27 narrative-role prose rows, taken only from pass60 notes and the owner/Chas decisions. I have not read any story text. Risk: high 7 (Five Card Draw title not found in contents, Greenaway, Powers Behind the Throne recap, the two non-physical Virgin rows, Shroud of Sorrow, Daleks Invade Zaos), medium 19, n/a 1 (variant). Next checks are listed per row. No beats, dates, coordinates or child IDs.

## Prose evidence v2 (`prose_evidence_v2.csv`, derived from `prose_evidence_27.csv`, which is kept)
Seven high-risk rows replaced with Chas's research dispositions from `second-doctor-chas-evidence` @ 6626c3b (`chas_review/prose_round10_high_risk.csv`), with his URLs and confidence. Five Card Draw is now a provisional plot candidate (title verified; my v1 "title not verified" is superseded). Greenaway stays nonphysical review. Powers Behind the Throne is a provisional recap/nonplot. Timewyrm: Apocalypse: telepathy nonplot, flashbacks reviewed individually. State of Change is a Sixth Doctor regression, no independent Second Doctor journey. Shroud of Sorrow stays appearance review. Daleks Invade Zaos: P55-0003 and CM01-0129 are one shared story, both IDs kept, no double plot. No dates, coordinates or child IDs.

## Prose medium rows, batch 1 (`prose_medium_evidence_batch1.csv`, 7 of 19)
Valley of Dragons, Happy as Queeg, World of Ice, Face-Painter, The Last Emperor, uPVC, The Face of Fear. Evidence is from wiki summary pages, not story text. Happy as Queeg (summary "to be added") and uPVC (listed only; unresolved whether the Doctors meet) stay low. The Last Emperor: the earlier note naming a Third Doctor was not corroborated by the page I read. Remaining 12 medium rows pending: P31-0041, 0419, 0430, 0687, 0695, 0763, 0764, 1727, 1748, 1757, P32-NEW001, P38-0001.

## Prose medium rows, batch 2 (`prose_medium_evidence_batch2.csv`, 5 of 19; 12 of 19 done in total)
Constant Companion, Future Imperfect, Extraction Point, The Boy and the Dalek, The Myriapod Mutiny. Notable: Extraction Point is a 2023 novel (Doom's Day), not a short story, with presence not stated. Future Imperfect has the Second Doctor mentally in the Land of Fiction and meeting the Third Doctor in the TARDIS (multi-Doctor rule check needed). Myriapod Mutiny lists Thirteenth Doctor companions (Yasmin, Ryan), so it is a modern anthology piece and physical presence is unproven. Remaining 7: P31-0430, 0687, 0695, 0763, 1748, P32-NEW001, P38-0001.

## Prose medium evidence v2 (`prose_medium_evidence_v2.csv`; batches 1 and 2 kept)
12 rows with Chas's round 15 research (`second-doctor-chas-evidence` @ dff2408, `prose_medium_round14_addendum.csv`) applied to five: Future Imperfect (mental Land of Fiction is nonphysical review; TARDIS encounter must be checked against the Three Doctors scene, cross-reference rather than duplicate; anchor provisional), Myriapod Mutiny (upgraded to a provisional physical candidate: encounter with young Ryan and Yaz in a museum; encounter cast is not travelling cast; no year), Extraction Point (two Doctors confirmed involved; which visited which location unknown), Constant Companion (distinct locations need location-level evidence), The Last Emperor (Second Doctor with Jamie and Victoria in England only; no Antarctica and no Third Doctor). The other seven keep my batch values with Chas's labels.

## Prose medium rows, batch 3 (`prose_medium_evidence_batch3.csv`, 7 of 19; all 19 now have first-pass evidence)
Glass Princess, Dream a Little Dream for Me, Briefly Noted, Twin Piques, The Anti-Hero, That Time I Nearly Destroyed the World, The Juror's Story. Dream a Little Dream for Me is the strongest (Second Doctor and Zoe, space station circa 2102 per the wiki page). The Glass Princess and That Time I Nearly Destroyed the World are listed only. The Juror's Story: the page does not say the Second Doctor is alone, so the held owner ruling is recorded but not independently supported. Wiki and review pages only; no story text read.

## Prose medium evidence v3 (`prose_medium_evidence_v3.csv`, all 19; earlier files kept)
Applies Chas round 16 (`second-doctor-chas-evidence` @ ea31277, `prose_medium_batch3_addendum.csv`): The Anti-Hero (publisher locates the Doctor, Jamie and Zoe in ancient Alexandria's Musaeum; high for story and location, date unstated), Twin Piques (two worlds and a ten-year jump: review splitting, children only after evidence), Dream a Little Dream for Me (conflicting dream/coma framing; 2102 provisional), The Glass Princess (separate visit to Princess Clio; solo and Season 6B are editorial inferences only).

## Listing-only prose rows (`prose_listing_only_48.csv`)
The 48 unmatched pass60 rows with a "listed, not assessed or blank" appearance type. This is a source-only triage: it copies the pass60 fields and a short notes excerpt, plus automatic flags (title or attribution not established, multi-Doctor listed, possible non-physical). 35 are print Short Trips, 2 more are Short Trips print, 2 are print anthologies, 1 is a DWM novel prelude and 8 have no publication family. It contains no evidence of presence: no row has been researched yet and nothing is asserted.

## Listing-only prose, batch 1 (`prose_listing_batch1.csv`, 10 of 48)
Repercussions (2), The History of Christmas (3), Defining Patterns (3), The Quality of Leadership (2), read from tardis.wiki anthology pages. All are listing-level: the Second Doctor and companions are named but no setting, year or role is given, and no story text was read. The pass60 title "The Quality of Lead" is a truncation of "The Quality of Leadership". Flags: The Steward's Story shows Charley and the Third Doctor as companions, which looks odd and needs checking; One Step Forward, Two Steps Back also lists the Fifth Doctor and Turlough, and each Doctor needs its own evidence. No dates, coordinates or beats proposed.

## Listing-only prose, batch 2 (`prose_listing_batch2.csv`, all 48 rows; supersedes batch 1 for the same IDs)
Responds to Chas r19: one synopsis search per title, grouped by anthology, with the first ten upgraded. Evidence is tardis.wiki, tardis.guide and tardis.fandom story or anthology pages (wiki summaries, no story text). Clive Banks pages were cited by Chas but are not retrievable here (fetch allowlist). Result: 31 provisional physical candidates, 9 retained non-plot (listing only: On a Pedestal, Reunion, Visiting Hours, All of Beyond, Outstanding Balance, Lares Domestici, Favourite Star, Aliens and Predators (no plot), Lepidoptery for Beginners (place unknown)), 6 review rows (Room with All the Doors, Something at the Door, Vortex of Fear, Undercurrents, The Time Eater, Prelude: First Frontier), 1 not a Second Doctor story (The End: Eighth Doctor with the First, pass60 attribution doubt confirmed), and One Step Forward, Two Steps Back as two separate strands. The Steward's Story: the Second Doctor leads and the Third Doctor appears at the end; Charley is only in the character list, so neither is copied as a companion. Page-stated dates are recorded as stated; no bands, coordinates, children or new dates are proposed. Several stories list no companion: that is not Solo.

## First Doctor obligations incorporated (`first_doctor_obligations_incorporated.csv`)
Per the PR #4 freeze handover (cousin comment 7620454924): P38-0001, P31-0430, P31-0442 and the Dress row P32-NEW001 are logged against the existing IDs with the rulings as owner-ruling provenance, not independent verification. No duplicate IDs; original dispositions preserved.

## Round 21: cousin dispositions applied (`prose_listing_batch2_v2.csv`, `prose_candidate_ledger.csv`)
`prose_listing_batch2_v2.csv` derives from batch 2 (kept) with the cousin's round 20 dispositions (comment 7620837758): the six review rows become provisional physical candidates with their caveats (Room with All the Doors entered during The Seeds of Death; Something at the Door TARDIS-internal; Vortex of Fear hotel visit, echoes not split; Undercurrents Doctor versus companion locations; Time Eater split review with the 1606 reference and anchor conflict; Prelude: First Frontier upgraded to medium, Korean War only). Lepidoptery for Beginners is a held candidate, not listing-only. Aliens and Predators stays low. Scientific Adviser: the 1970s film subject does not make the frame a UNIT-date visit. Scandinavia/Serpentine and Arctic/Antarctica are held. The End keeps its unsupported attribution and is not deleted. The cousin's source URLs are recorded as readback citations in `cousin_readback_urls`; I have not opened those pages myself (blocked from this environment). Explicit owner Solo rulings (Glass Princess, Juror) are distinct from the inferred Season 6B label.
`prose_candidate_ledger.csv` consolidates the 69 unique prose record IDs across `prose_evidence_v2`, `prose_medium_evidence_v3` and `prose_listing_batch2_v2` with the latest disposition and a title-match pointer to `data/doctor_02.json`. Two pointers (P31-0980 The Feast vs MD-2-STXMAS; P31-1027 The Lost vs MD-2-COM-LD) are false positives: different stories. No matches were found for the other 67 rows, so no new IDs are proposed yet. No dates, bands, transit or production changes.

## Round 22: ledger reconciliation and new source snapshot (cousin round 21 readback 7621762587)
- Merged main a8e7639 into this branch. The pinned `source_manifest.csv` is untouched. The new snapshot is separate: `source_snapshot_main_a8e7639.csv` (path, git blob, bytes, new/changed/unchanged versus e6d4af8).
- `prose_candidate_ledger_v2.csv` supersedes `prose_candidate_ledger.csv` (kept as historical; it was built wrongly and lacked six IDs: P31-1177, P31-1194, P31-1199, P31-1217, P31-1223, P31-1279). The v2 ledger covers the exact union of all `prose*.csv` evidence files: 75 unique record IDs, asserted equal in the build script (union minus ledger = empty and ledger minus union = empty).
- v2 keeps raw columns (`raw_disposition_text_full` untruncated, raw participation/evidence) and adds separate adjudicated fields: `machine_disposition` (controlled vocabulary), `effective_participation_conf`, `effective_evidence_level`, `effective_date_location_status` and `caveats_full`. Aliens and Predators raw medium/story-level is kept, with effective low/listing-level. Room with All the Doors (entered during The Seeds of Death), Prelude: First Frontier (later strand excluded) and the other caveats are in `caveats_full`; raw wiki fields are not treated as adjudicated.
- Unknown entries are now explicit: `unresolved_*` dispositions for uPVC, Briefly Noted, The Boy and the Dalek and Dr. Second (P56-0021: no evidence collected yet).
- The two false-positive title pointers (P31-0980 The Feast, P31-1027 The Lost) are marked `rejected false positive`. Owner Solo rulings are preserved as a column (Glass Princess, Juror), separate from the inferred Season 6B label.
- No new IDs and no transit changes.

## Round 23: cleanup after cousin round 22 readback (7621979637)
`effective_date_location_status` for P31-0464 (Room with All the Doors: conflict/hold, after versus during The Seeds of Death) and P31-1279 (Prelude: First Frontier: Korean War only, American Southwest excluded) is now explicit; raw columns untouched. `source_snapshot_main_a8e7639.csv` is regenerated with decoded UTF-8 paths (git `core.quotepath=false`, NUL-separated), so Unicode filenames such as em dashes join correctly. Appearances pages are inventory references, not proof of physical participation.

## Comics evidence v1 (`comics_evidence_v1.csv`, the 54 unmatched comics rows)
Listing-level evidence only, from the Second Doctor Appearances, TV Comic, Second Doctor comic stories and DWM comic stories lists in `input_data` plus companion Appearances pages. Each row keeps its pass37 verification and gets a machine disposition: 41 retained non-plot listing (TV Comic, annual and DWM strips with print dates only; no in-story setting or date), 9 multi-Doctor or cameo comics needing encounter evidence before any beat (guide 3.5), 2 review rows (Timeslip is a Sixth Doctor regression; Prologue: The Second Doctor is also on the Other realities page), 1 shared story (Daleks Invade Zaos with P55-0003, keep both source IDs), 1 unresolved attribution (Card Conundrum) and 2 whose titles are not found in `input_data` (Secret of the Cybermen, The Big Dig). TV Comic strips feature John and Gillian, who are TV Comic characters. Appearances pages are inventory references, not proof of participation. No beats, dates, bands, new IDs or transit changes. A title match against `data/doctor_02.json` found no existing beat for any of the 54 rows.

## Audio evidence v1 (`audio_evidence_v1.csv`, the 68 other audio rows)
Listing-level only, matched by title against the Second Doctor audio stories, Companion Chronicles, Short Trips series and Interludes lists and the audio rows of the Second Doctor Appearances page. Dispositions: 19 listing names the Second Doctor as the featured Doctor, 20 listed by a range page without a Doctor field, 25 appearance-page only, 2 multi-Doctor listings (Tales from the Vault; Deleted Scenes) needing encounter evidence, and 2 with no listing match (The Deepest Tragedian; Lepidoptery for Beginners as an audio row). Cross-references: One Small Step (P31-0836) and Lepidoptery for Beginners (P31-1131) also exist as prose rows, so the audio and prose entries must be reconciled before any beat (one story, not two). The Vampire Plants (audio annual, 2025) has a title pointer to COM-2-ANN70A, a 1970 comic: different medium, unconfirmed, not a match. No beats, dates, bands, new IDs or transit changes.

## Games evidence v1 (`games_evidence_v1.csv`, 6 rows)
The six pass11 games and live-production rows for the 2nd Doctor, copied with their pass11 fields only (no new research). Lost in Time matches existing beat GAME-2-LIT by title (verify). Doctor Who: Legacy (GL05-0003) has no Second Doctor beat in `doctor_02.json`; the First Doctor freeze obligation XO-019 (2024 meeting, owner proxy) means a Second Doctor Legacy review is outstanding. No beats, dates, IDs or transit changes.

## Round 26: consolidated ledger and adjudication queue (Chas rounds 24-25 readback 7622689877)
- Correction: the comics evidence file has 39 retained non-plot listing rows, not 41. The two title-unresolved rows (Secret of the Cybermen; The Big Dig) are separate, and my earlier sentence double-counted them. Counts in `comics_evidence_v1.csv`: 39 retained listing, 9 multi-Doctor, 2 review, 1 shared, 1 attribution unresolved, 2 title unresolved.
- `audio_row_crosswalk.csv` maps the mutable candidate row numbers used in the audio evidence files to the immutable source IDs and `source_sha12` in `source_disposition_v3.csv`. Titles match one-to-one (92 and 92, no duplicates). The earlier audio evidence files are unchanged.
- `consolidated_ledger_v1.csv`: one row per source inventory record, 296 in all (prose 124, comics 74, audio 92, games 6). The build asserts exact set equality with `source_disposition_v3.csv` and that every record maps to exactly one evidence source or an existing-beat match (73 matched rows). Raw provenance (source file, pinned `source_sha12`, raw status, raw evidence disposition) is kept apart from the effective fields (machine disposition, participation confidence, evidence level, caveats).
- Rules recorded: a prose/audio or prose/comic title pair is not assumed to be one story until edition or adaptation identity is verified, and both source IDs stay; Daleks Invade Zaos (P55-0003 and CM01-0129) needs identity proof before the shared disposition is final; absence of setting or date in a comic is not proof of non-physical participation, so listing rows remain provisional pending synopsis or scan evidence; RPG optional participation stays distinct from actual journeys (The Warrior's Code); Legacy XO-019 stays open; the Lost in Time pointer to GAME-2-LIT stays provisional.
- `adjudication_queue_v1.csv`: the 45 rows still held, in review or unresolved, each with what would close it. None is adjudicated yet because none has the synopsis or scan evidence needed; they are pending, not decided. No new beats, IDs, dates, bands or transit changes.

## Round 27: multi-Doctor synopsis evidence (`multi_doctor_synopsis_evidence_v1.csv`, `adjudication_queue_v2.csv`)
The nine multi-Doctor comics and two multi-Doctor audio rows, each read from a story, publisher or review page where one could be fetched, with the access recorded and negative findings kept. Each Doctor's involvement is separated into physical, regression, memory, flashback cameo or recording. Results (proposed, pending Chas review):
- Timeslip, Funhouse: regression only, not an independent Second Doctor visit (nonphysical review).
- The World Shapers: the Second Doctor is a memory only; Jamie is a Sixth Doctor ally here (mentions register).
- Day of the Tune: flashback cameo in a Twelfth Doctor backup (mentions register); the other two parts of the CM35-0002 backup set are unread.
- The Test of Time: presence is supported by the multi-Doctor list (Doctors 1 to 6) but the page does not name the Second Doctor, and physical versus projection is unresolved.
- Running to Stay Still: the fetched page lists only the Eleventh Doctor, so the pass34 tag is unsupported.
- Comic Relief Comic, Where's the Doctor?, A Stitch in Time: no synopsis or incarnation list found (negative findings recorded).
- Tales from the Vault (row518): companion-narrated recordings only; no Doctor performs in person and the page never names the Second Doctor.
- Deleted Scenes (row1627): the Second Doctor and Jamie in Paris, 1908 per both pages read; the listed Fourth Doctor is not supported by either page, so the multi-Doctor flag is unsupported.
Wikipedia's comic list page was not on the fetch allowlist. `adjudication_queue_v2.csv` carries the 11 proposed dispositions and keeps the other 34 rows pending. No beats, IDs, dates, bands or transit changes. Zaos and the audio/prose edition identities are next.

## Round 28 (edition identities)

Chas's round 27 readback (comment 7622860425) said my Timeslip row omitted that the regression there is the Fourth Doctor's; the evidence file's regression note stands, and I record the incarnation here: Timeslip is a Fourth Doctor regression, Funhouse a Sixth Doctor regression. Deleted Scenes (Paris 1908) and Tales from the Vault are held as Chas set them out. No scans were verified.

`edition_identity_evidence_v1.csv` (3 rows) covers the pending identity checks:
- Daleks Invade Zaos (P55-0003 and CM01-0129): both masters point at the same 1967 Dr Who's Space Adventure Book and the 36 Wall's Sky Ray cards. The wiki page says prose short story, Second Doctor, no companions named. Identity supported; both IDs kept; one plot.
- Lepidoptery for Beginners (P31-1131 and row1304): same title, writer John Dorney and reader Duncan Wisbey on the Defining Patterns page (2008 print, audio 2010) and Big Finish release 1521 (Rarities, 2016). Identity supported across two editions; the publisher page does not name the Doctor.
- One Small Step (P31-0836 and row1300): one wiki page says the Past Tense story was narrated by its author for the Big Finish Podcast (2009, rereleased 2016). Single secondary source; publisher page not read.

`adjudication_queue_v3.csv` applies proposals to the four queue rows touched. Other 41 rows unchanged. Nothing here sets dates, coordinates, transit, beats or IDs.

## Round 29: queue rows researched (`adjudication_evidence_v2.csv`, `adjudication_queue_v4.csv`)
Goal: move gate 3 (adjudication) forward. Of the 30 rows that had no evidence in `adjudication_queue_v3.csv`, 24 now have evidence read from a publisher, review or wiki page (uPVC and The End were added later in the round), and 6 do not. Every disposition below is a proposal for Chas to read back; none is adjudicated, and nothing here changes dates, bands, coordinates, transit, beats, IDs or production files.
- **Audio, new alternate-Earth box set:** The Haunted Windmill, The Crystal Ship and The Hungry Glass (rows 30 to 32) are one Big Finish Second Doctor Adventures box set (August 2026). The publisher says the TARDIS lands on an alternate Earth the Doctor never visited, "a weirdly wrong 1963". Proposed: provisional physical, divergent-world scope, three source IDs kept; per-story settings unconfirmed.
- **Audio, Early Adventures:** The Home Guard (the Second Doctor is Captain of the Home Guard per two reviews, in a constructed "fake history" WWII village; the publisher page does not say he appears) and Daughter of the Gods (First and Second Doctors meet in an alternate universe where Katarina lives; not Troy). The Deepest Tragedian is the fourth story of Companion Chronicles Second Doctor Volume Three and the Second Doctor does not appear in person (one secondary page): mentions register.
- **Prose, now with page evidence:** Future Imperfect (mental Land of Fiction, then a TARDIS meeting that is the Three Doctors cross-reference), Mirth, or Walking Spirits (Antarctica; Arctic wording and expedition date unresolved), That Which Went Away (Scandinavia 8th or 9th century versus Serpentine 1977, held), Twin Piques (two doppelganger worlds, ten-year gap, Second Doctor and Jamie throughout), One Step Forward, Two Steps Back (Second Doctor and Jamie strand on Atkya about a thousand years after the Fifth Doctor strand), Dream a Little Dream for Me (frame and 23 versus 25 year conflict unresolved), Constant Companion (TARDIS and a bubble universe), The Juror's Story (the page lists five Doctors; the owner Solo ruling stays owner provenance only), Shroud of Sorrow (memory sequence: mentions register), Dr. Second (Puffin Dr. Men children's book; licensing and continuity not established), The Boy and the Dalek (Skaro, Dalek 444; frame versus physical unresolved), That Time I Nearly Destroyed the World (listing only), Extraction Point (no new evidence).
- **Comics:** Prologue: The Second Doctor is a Cyberman-distorted alternate Moonbase 2070 (divergent review). Card Conundrum is a Titan Comics 2018 strip, so its attribution is now supported; no setting or date.
- **State of Change:** the page fetched did not mention the Second Doctor and looks like a different record; Chas's earlier Sixth Doctor regression disposition stands and the row needs another source.
- **uPVC and The End (added later in the round):** uPVC has two staves inside the TARDIS, the Second Doctor with Jamie and Zoe and, years later, the Seventh Doctor and Ace; the Doctors are not stated to meet (provisional TARDIS-internal physical, Second Doctor stave only). The End is an Eighth Doctor story with the First Doctor briefly; the Second Doctor is not mentioned (not a Second Doctor story, source ID kept).
- **Still without evidence (6):** Briefly Noted, Greenaway, Secret of the Cybermen, The Big Dig and Firelight (searched, no page found); Timewyrm: Apocalypse (a page was found but its fetch redirected and was not read). These stay pending.
- **Access limits:** Wikipedia and the Cloister Library pages were refused or redirected, and the two scifibulletin pages are index pages with no review text. I have not read any story text or scans.
- **Queue v4 counts:** 45 rows. 35 now have evidence recorded with a proposed disposition pending Chas review (11 from round 27 plus 24 now; two of the 24, Extraction Point and State of Change, only record that the page gave no new evidence), 4 have identity evidence (round 28) and 6 are pending.
- **Readiness:** Second Doctor stays at 20% (2 of 10 gates) until Chas reads back gate 3; this round only supplies the evidence for it.

## Round 30: Chas's round 29 decisions and gate 4 start (research only)

Added (earlier files preserved): `adjudication_decisions_round29.csv` (45 rows: Clive v4 state, Chas's decision, hold reason), `adjudication_queue_v5.csv` (v4 plus decision and hold reason), `participation_classification_v1.csv` (exactly the 296 ledger source keys, with media, class, evidence scope, confidence, beat pointer, hold reason, machine disposition), `participation_counts_v1.csv`, `participation_high_risk_held_v1.csv`, and `build_participation_classification.py` (asserts 296 unique keys).

Classes: physical_existing_beat (existing beat pointer), physical_provisional, variant_divergent, regression_nonphysical, mention, unresolved (including listing-only). Gate 4 is open until Chas reads it back. No beats, dates, coordinates, casts or IDs were created or changed.

## Round 31: gate 4 v2 (Chas readback 7627066608)

`build_participation_classification_v2.py` derives `participation_classification_v2.csv` from v1 (raw v1 fields and pointer kept; new effective fields: effective_beat_pointer, candidate_beat_pointer, pointer_status, participation_class_v2, evidence_scope_v2, hold_reason_v2, participation_verified). Four false fuzzy collisions are rejected (CM03-0035, CM03-0040, row20, row1596; row20 recovers its publisher evidence, row1596 is a provisional location-evidence-only candidate). P31-0917 is held pending edition identity; four title variants are candidates only. Existing-beat rows are now "existing_beat_title_match", not verified participation. Five Card Draw is unresolved (title verification only). Zaos and Deleted Scenes scopes restated. `participation_high_risk_held_v2.csv` is a superset of v1 and includes the fuzzy rows. `listing_only_batches_v1.csv` batches the listing-only unresolved rows by media (audio first). Corrected count: 129 listing-level unresolved in v1 (131 in v2 with the two rejected comic collisions).

## Round 32: audio listing-only batch A1

`audio_listing_batch_A1_v1.csv` has page evidence for the 12 batch A1 rows (research only). Of 12: ten carry Second Doctor presence evidence at publisher, wiki or review level (physical_provisional proposals, with Light at the End multi-Doctor and The Mind Trap's vista scenes held), The Union is a mention/participation hold (Eighth lead, Second in cast only), Lepidoptery for Beginners stays unresolved (Doctor not named). `listing_only_batches_v1.csv` state updated for A1. No classification v3 is derived until Chas reads this back.

## Round 33: audio listing-only batch A2

`audio_listing_batch_A2_v1.csv` has page evidence for the 12 batch A2 rows (research only). Of 12: six physical_provisional proposals (Krillitane Feint, Five Dimensional Man, Penny Wise, Little Doctors, Way of the Empty Hand, Lost and Found; the last two by tags or narration rather than text), Rendition physical_provisional but multi-Doctor needing Eighth Doctor encounter evidence, two mentions (A Stain of Red in the Sand: Doctor seen from afar only; The Old Rogue: Second Doctor and Jamie referenced only), and three unresolved (Collision Course: no page found; The Way Forwards: Doctor not named; Seven to One: First Doctor named only).

## Round 34: audio listing-only batch A3

`audio_listing_batch_A3_v1.csv` has page evidence for the 12 batch A3 rows (research only). All 12 give Second Doctor presence evidence at publisher, wiki or retailer level and are physical_provisional proposals; keywords-only Doctor naming (Drex Olympics, The Forsaken, The Isos Network, Helicon Prime) is recorded as medium-low, and Companion Chronicles narrated frames (Fear of the Daleks, Helicon Prime) are held for frame versus event.

## Round 35: audio listing-only batch A4

`audio_listing_batch_A4_v1.csv` has page evidence for the 12 batch A4 rows (research only): eleven physical_provisional proposals (most are Companion Chronicles with a narrated or memory frame held for frame versus event; The Annihilators is multi-Doctor and needs encounter evidence; The Jigsaw War is low-medium because the wiki page does not name the incarnation) and one mention (The Three Companions: Polly and the Brigadier retell travels; the Doctor is not named). A possible Meg link between The Uncertainty Principle and The Yes Men is noted and not merged.

## Round 36: audio listing-only batch A5

`audio_listing_batch_A5_v1.csv` has page evidence for the 12 batch A5 rows (research only): six physical_provisional proposals (Dying Light, Mouthless Dead, Story of Extinction, Integral, Death of the Daleks, Phantom Piper; the Dying Light at medium-low by keywords), one mention (The Curator's Egg: the Doctor is offstage), and five unresolved holds (Second Chances: memory frame; The Edge: presence in scene unclear; Dumb Waiter: incarnation and frame unverified; The Iron Maid and The Tactics of Defeat: the Second Doctor is not shown on the page).

## Round 37: audio listing-only batch A6 and the combined audio set

`audio_listing_batch_A6_v1.csv` has page evidence for the 8 batch A6 rows (research only): six physical_provisional proposals (Prison in Space, The Rosemariners, The Queen of Time, Lords of the Red Planet, Operation Werewolf, and The Heartless Sea at low-medium from a blog), Return to Telos as a multi-Doctor physical_provisional (Fourth Doctor lead, Second Doctor in a past strand), and The Prints of Denmark held (Doctor presence in the scene not stated). `audio_listing_batches_A1_A6_combined_v1.csv` joins A1 to A6 (68 rows). Classification v3 is not derived until Chas reads these back.

## Round 38: classification v3 (audio overlay) after the A1 to A6 readback

`build_participation_classification_v3.py` derives `participation_classification_v3.csv` (296 rows) from v2 plus the A1 to A6 proposals, applying the 7627626419 readback; `audio_readback_decisions_v1.csv` logs each of the 68 audio rows with raw batch disposition, raw v2 class, effective v3 class and confidence, and the readback decision. The script asserts exact ID-set equality across the original listing-only inventory (131), the batch plan, the six batch files and the combined file (68 audio). Changes: row530 to unresolved, row1197 confidence to medium-low; 19 further rows carry readback notes (identity holds, nonvisits, date conflicts, frame separation, no automatic one beat per Doctor). The A-batches are research proposals, not verified beats.

## Round 39: comics listing-only batch B1

`comics_listing_batch_B1_v1.csv` has page evidence for the 12 batch B1 rows (research only): eleven TV Comic strips with story-level evidence from wiki and fan-index pages naming the Second Doctor (John and Gillian are TV Comic characters, not tracked companions) proposed as physical_provisional with a policy hold, because the repo disposition was retained_nonplot_listing and a decision on TV Comic strips is needed before any beat; and Card Conundrum carried unresolved (title attribution only, round 29). Strongest: The Doctor Strikes Back (2135 AD in two sources) and The Monsters From The Past (New York, 1960s). Print-date issues: Sabre Toothed Gorillas issue-number conflict (845 vs 846); Attack of the Daleks and Pursued by the Trods have only a placeholder date.

## Round 40: comics listing-only batch B2

`comics_listing_batch_B2_v1.csv` has page evidence for the 12 batch B2 rows (research only): ten TV Comic strips with story-level evidence (nine from a single fan-index page, The Jokers also from tardis.wiki), proposed physical_provisional with the same TV Comic policy hold as B1, and Secret of the Cybermen and The Big Dig carried unresolved (held, no page found). Dr. Who and the Space Pirates is an independent TV Comic story (issues 859 to 863, June 1968) with the Doctor not named on the page. Four strips (Return of the Witches, Masquerade, The Time Museum, The Electrodes) have no print date on the page.

## Round 41: comics listing-only batch B3

`comics_listing_batch_B3_v1.csv` has page evidence for the 12 batch B3 rows (research only): ten TV Comic strips with story-level evidence proposed as physical_provisional with the TV Comic policy hold (Invasion of the Quarks and Action in Exile have a second source; the v1 fuzzy pointer for Invasion of the Quarks to TV 45 stays rejected), Operation Wurlitzer unresolved (the Doctor is not shown in the summary), and Death Race unresolved (commentary only). Four strips have no print date on the page (The Entertainer, Operation Wurlitzer, Death Race, Test Flight).

## Round 42: comics listing-only batches B4 and B5, and the combined comics set

`comics_listing_batch_B4_v1.csv` (12 rows) and `comics_listing_batch_B5_v1.csv` (2 rows) complete the comics listing-only set (50 rows); `comics_listing_batches_B1_B5_combined_v1.csv` joins B1 to B5. B4: eight with new page evidence (three TV Comic strips with the Doctor alone after Jamie left; four annual strips, Freedom by Fire with a Victoria versus Polly conflict; and Land of the Blind, a Doctor Who Magazine strip with two sources, medium-high), plus four multi-Doctor rows carried unresolved from round 27 (Test of Time, Running to Stay Still, Comic Relief Comic, Where's the Doctor?). B5: A Stitch in Time and Firelight carried unresolved. Combined comics proposals: 39 physical_provisional, 11 unresolved (most of the 39 with the TV Comic or annual policy hold).

## Round 43: prose C1 and games D1 listing-only batches

`prose_listing_batch_C1_v1.csv` (8 rows) has wiki-only story-level evidence: five physical_provisional proposals at low-medium or medium-low confidence (Aliens and Predators, Visiting Hours, All of Beyond, On a Pedestal, Outstanding Balance), and three unresolved (Reunion and Favourite Star: no page found; Lares Domestici: Second Doctor named, no scene evidence). `games_listing_batch_D1_v1.csv` (5 rows): Error 404 physical_provisional (medium, game content); Legacy physical_provisional low-medium with hold (partial page read); Destiny of the Doctors, The Warrior's Code and Time of the Daleks unresolved. Research proposals only: no data edits, no new beats, no v4 yet (waits for Chas's readback of comics, prose and games). Builders: `build_prose_batch_C1.py`, `build_games_batch_D1.py`.

## Round 44: audio readback deltas from Chas's publisher-page check

`audio_readback_deltas_v1.csv` logs six proposed deltas from Chas's comment 7627952052 (rows 586, 570, 569, 571, 572, 92) with before and after class, confidence and provenance. v3 is untouched (raw values retained). Net proposal: Heartless Sea provenance upgraded blog to publisher; Dumb Waiter unresolved to physical_provisional at medium-low; Curator's Egg, Iron Maid, Tactics of Defeat unchanged; Return to Telos strengthened, no class change. No new beat, no cast expansion, no invented date. Priority order (presence, incarnation, location, date, cast, placement) now applied: location and date status are recorded per row.

## Round 45: classification v4 research overlay (TV Comic and annual policy hold lifted)

`build_participation_classification_v4.py` derives `participation_classification_v4.csv` (296 rows) from v3 plus comics B1 to B5, prose C1 and games D1, and logs the 63 overlay rows with raw and effective values in `non_audio_overlay_decisions_v4.csv`. The medium-based policy hold on TV Comic and annual strips is lifted per The Dude's ruling (relayed in comment 7627983265, confirmed directly in chat 11 Dec 2026 17:02); original `retained_nonplot_listing` dispositions and source IDs are preserved in `raw_batch_disposition_v4` and the policy status column. Ordinary evidence gates still apply; individual evidence holds (issue-number conflicts, Victoria versus Polly, Card Conundrum, Test of Time and others) are unchanged. Land of the Blind is not a TV Comic or annual strip and is evaluated on its own evidence. The six audio deltas from comment 7627952052 are not applied; they are shown in the `audio_delta_pending` column. Research only: no beats, no data edits, no invented dates, no production changes. Chas's independent B to D readback is outstanding, so v4 is a research overlay, not accepted.

## Round 46: Five Card Draw proposed correction

`five_card_draw_delta_v1.csv` records a proposed move of P31-0442 Five Card Draw from unresolved (my v2 downgrade) to physical_provisional, medium-low, multi-Doctor, using the Tardis Fandom page The Dude supplied: the Second Doctor is physically present at a medieval English castle (12th century) in a First Doctor summoning of four incarnations. Cast is Fifth Doctor and Peri crew; no personal timeline placement. Proposal only, held for Chas's confirmation; v3 and v4 unchanged.

## Round 47: Chas's bounded external readback deltas (comment 7628955481)

`readback_deltas_7628955481_v1.csv` logs the deltas without overwriting raw data (v3 and v4 unchanged): aliases for CM03-0028 (Coming of the Cybermen) and CM03-0032 (Cyber-Mole, which collides with existing beat COM-2-TVC10 by title; not verified as identity); Operation Wurlitzer proposed unresolved to physical_provisional medium-low on Chas's page read; publication metadata (issues, Holiday Specials, Annuals) recorded as metadata only, not narrative dates; Big Dig issue conflict (842 versus 842 to 845) preserved; Reunion and Favourite Star corroborated at title level only; Time of the Daleks edition facts recorded, no beat; Five Card Draw confirmed as provisional shared encounter. No beats, no cast expansion, no invented dates.

## Round 48: Chas's 20-ID bibliographic and crew readback (comment 7629051612)

`readback_deltas_7629051612_v1.csv` logs 20 comics rows with my prior setting and date text, Chas's checklist issue range, and the series-index cast cohort (John and Gillian through The Jokers; Jamie cohort CM03-0040 to 0043; solo cohort CM03-0044 to 0046 and 0052). Scope is bibliographic and cohort only: publication metadata, not narrative dates, not scene-level proof, not physical-participation adjudications. CM03-0040 keeps separate scene casts (no blanket three-companion cast); CM03-0044 keeps the July versus March publication-date conflict. v3 and v4 unchanged; no gate promotion.

## Round 49: Chas's further external readback deltas (comment 7629149011)

`readback_deltas_7629149011_v1.csv` (25 rows) logs the proposals with the exact evidence Chas cited (secondary summaries unless noted): Card Conundrum to physical_provisional with location and date held; Lares Domestici to physical_provisional medium-low (location, date and cast unknown); A Stitch in Time identity found, candidate overlap with an existing Victoria visit, no new beat; Firelight, Test of Time, Comic Relief Comic and Running to Stay Still carried with mode or identity holds; Warrior's Code identity resolved (FASA 1986 RPG module) but Second participation held; Destiny of the Doctors captive-Doctor role retained as held; several prose and game rows evidence-strengthened without class change; four rows carried with no new evidence. Chas is not claiming full 63-ID completion. v3 and v4 unchanged; no gate promotion.

## Round 50: Aliens and Predators owner-supplied source (comment 7629200948)

`readback_deltas_7629200948_v1.csv` records the owner-supplied saved Fandom page (revision 3842354) for P31-0569 as the closing source: Second Doctor, Jamie and Zoe featured; no summary; continuity notes TARDIS and Hope tracking the same signal. Class unchanged (physical_provisional, medium-low); Doctor aboard Hope, arrival mode and narrative date not established; search closed with a bounded hold. v3 and v4 unchanged; no gate promotion.

## Round 51: last three named searches (comment 7629335521)

`readback_deltas_7629335521_v1.csv`: Land of the Blind participation provenance upgraded to publisher (high at story level, narrative date unknown); Where's the Doctor? proposed unresolved to physical_provisional medium (Buckingham Palace, London, 2 June 1953 per a secondary synopsis; transport and placement unknown); Legacy retained physical_provisional low-medium with the XO-019 hold. Not full validation of prior deltas. v3 and v4 unchanged. The second comment of that hour (7629343227, a Lance source-authority ruling with settings for P31-0569 and CM05-0006) is relayed through Chas and awaits The Dude's direct confirmation; not applied.

## Round 52: owner-confirmed values (The Dude, direct, 11 Dec 2026 17:48)

`owner_confirmed_values_v1.csv` records field-level before and after for four rows, applied to the research candidate only: Aliens and Predators (alien spaceship, 1975), Land of the Blind (alien world, 5629), Where's the Doctor? (Cyberfactory, c.2300 approximate; the earlier 1953 London synopsis kept as a recorded conflict), Legacy (caves of Alfava Metraxis scene with Second, Ninth, Eleventh and Ianto Jones, provisional shared encounter; my own read of the Legacy page confirms the place but not the scene cast). Missing-year holds lifted for the first two. No invented coordinates or exact dates; no production edits; v3 and v4 files unchanged; no gate promotion.

## Round 53: classification v5 integrated research candidate

`build_participation_classification_v5.py` derives `participation_classification_v5.csv` (296 rows) from v4 plus every pending delta file (audio deltas, Five Card Draw, the four Chas readback files, owner-confirmed values) and Chas's overlay (`chas_owner_integration_v1_copy.csv`, a copy of his file at c10b7e3 on second-doctor-chas-evidence). Raw v4 values retained; new columns carry class, confidence, delta sources, location, year, date precision, scene cast and remaining holds; `integration_log_v5.csv` logs the 70 touched rows. Six class changes, all unresolved to physical_provisional: row570 Dumb Waiter, P31-0442 Five Card Draw, CM03-0049 Operation Wurlitzer, CM01-0080 Card Conundrum, P31-1194 Lares Domestici, CM35-0015 Where's the Doctor?. v5 totals: physical_provisional 168, existing title match 64, unresolved 37, mention 11, variant 7, regression 5, title variant 4 (296). The 1953 conflict (CM35-0015) and XO-019 (Legacy) are preserved. Research only: no beats, no production edits, no gate promotion.

## Round 54: classification v6, normalized effective-evidence overlay (Chas readback 7630536417)

`build_effective_overlay_v6.py` derives `participation_classification_v6.csv` (296 rows) from v5 by adding `eff_` columns: effective location with a location kind (in-story place, non-Doctor setting only, owner-relayed, module setting), effective date with a date kind (exact year, century, decade, approximate, none), scene cast with a cast status, publication metadata (kept separate from narrative dates), effective provenance, effective hold and the disposition note, plus `audio_delta_effective_v6` separating the effective audio disposition from the old pending flag. 70 rows carry overlay values (22 with a location, 9 with a date, 56 with publication metadata). Examples: Five Card Draw (castle in medieval England, 12th century, summoning hold), All of Beyond (Earth 54010, biodome, Season 6B placement is reviewer inference), On a Pedestal (Scotland, 13th century), The Heartless Sea (Warehouse 9, publisher provenance), Return to Telos (past Telos), Iron Maid and Tactics of Defeat (non-Doctor settings only, France and Belize), Land of the Blind (publisher participation, owner-relayed year). Classes are identical to v5 (168/37/64/11/7/5/4); v4 and v5 are untouched. Research only: no beats, no production edits, no gate promotion.

## Round 55: classification v7, cast-scope corrections (Chas readback 7631043643)

`build_corrections_v7.py` derives `participation_classification_v7.csv` from v6: CM35-0015 Cyberfactory scene cast is blank (unknown), with the London 1953 cast kept as separate conflict evidence; P31-0569 spaceship scene cast blank, with Jamie and Zoe as cohort evidence only; CM05-0006 publisher cast scoped to the story and Denossus context, not to the owner-relayed 5629 setting; P31-0442 keeps Peri as Fifth Doctor crew and Second crew unknown. New columns: `eff_cohort_or_conflicting_cast_evidence` and `eff_overlay_scope` (evidence overlay, not verified beats; untouched rows keep v5 holds, blank is not cleared). Classes unchanged. Gate 4 still needs an explicit individual participation disposition review across all 296 (especially the 64 existing title matches and 37 unresolved); no promotion on counts. v4, v5 and v6 untouched.

## Round 56: gate 4 individual review, pass 1 (64 existing title matches)

`build_title_match_review_v1.py` writes `title_match_review_v1.csv`: one row per ID with raw and effective beat pointer, the beat's own title, category, location, year label, transit, companions and note from `data/doctor_02.json`, a title-identity check, review flags and an individual disposition. Scope is repo data and title only (no source page read, no verified visit). Result: 61 exact normalized title matches and 3 wording differences (The Night Walkers versus The Nightwalkers, Jungle of Doom versus The Jungle of Doom, Robot King versus The Robot King); 59 rows retained as title match, 5 held for adjudication (those 3 plus CM01-0069 and row1676, which both point at the 1970 Annual Vampire Plants beat). Six more rows are retained but flagged for multi-beat scene coverage (Dream Masters shares a title with a second beat; Indestructible Man covers 2 beats; Invasion of the Cat-People 4; World Game 3) and two carry an existing repo `echo` flag to check (Heart of TARDIS, Colony of Lies). No row is claimed as a verified visit. v4 to v7 untouched; gate 4 stays open.

## Round 57: gate 4 pass 2 start, the two wrong-identity candidates (Chas 7631179809)

`title_match_findings_v1.csv`: Jungle of Doom (COM-2-TVC22) and The Night Walkers (COM-2-TVC15) both look like wrong beat identities (issue range, companions and date disagree with the strip pages), so both are HELD, not retained. A computed sample shows none of 19 checklist-titled strips shares a title with a TVC beat, and in the four cases where a range coincides (788-791, 792-795, 864-867, 868-871) the titles differ, which suggests the TVC beats' title and issue-range pairings may be systematically misaligned. A sample, not a verdict; no pointer or data change; v4 to v7 untouched. Not yet done: Vampire Plants row1676 versus CM01-0069, Indestructible Man, World Game, Dream Masters, echo flags.

Note (The Dude, 11 Dec 2026): the `echo` flags in the Second Doctor beats (Heart of TARDIS PDA-32, Independence Day PDA-36, The Colony of Lies PDA-60) are legacy features and are disregarded in the review. `build_title_match_review_v1.py` no longer raises a flag for `echo` (or `novel`); `title_match_review_v1.csv` regenerated, with 9 rows flagged instead of 11.

## Round 58: findings v2 (Chas 7631327591)

`title_match_findings_v2.csv` carries Chas's checklist ranges into the held rows: Jungle of Doom is TV Comic 885 to 889 (consistent with 30 Nov 1968 on the strip page) and The Night Walkers 934 to 936 (consistent with part three on 22 Nov 1969), so both beat ranges (864 to 867 and 834 to 837) are wrong for those titles; identity and placement held pending reconciliation, no renumbering. Vampire Plants: CM01-0069 (comic) and row1676 (audio) kept as two source IDs and one shared plot candidate per the publisher page (Doctor and Jamie in a Venusian colony); Zoe and the ~3490 date are not supported by that synopsis. v1 kept. No production edits; gate 4 open.

## Round 59: location and date research, first batches (The Dude's priority, 11 Dec 2026)

The Dude directed the research priority to location and date over issue numbers. 65 physical_provisional candidates had no stated setting text anywhere (prose 53, audio 10, comics 2). `build_location_date_research_v1.py` writes `location_date_research_v1.csv` (wiki or index page level only, no primary text read; relative placements kept relative, no invented years). First batches cover 35 prose stories. Research proposals only; v4 to v7 untouched.
