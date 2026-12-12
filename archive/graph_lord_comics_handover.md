# Graph Lord v11 — Comics telemetry research handover

**Checkpoint:** 9 December 2026; bibliography Pass 37, telemetry Pass 02 (First Doctor). Next task: telemetry Pass 03. This is a handover of the current working state, not a certification of the accuracy of all earlier research.

## 1. Objective and scope

Convert the fixed Doctor Who comics bibliography into narrative space-time telemetry for Graph Lord v11. Research each retained Doctor/story record, determine in-universe dates, locations, cast, personal chronological placement and journeys, then create one or more beats according to the build guide. Work through incarnations systematically, starting with the First Doctor, then subsequent Doctors, War, Fugitive, variants and eligible Doctorless comics. Keep the bibliography separate from telemetry.

The user has set a provisional **90% research coverage target**, subject to revision as research progresses. This is separate from the earlier approximate 90% editorial estimate of bibliography completeness. Neither is a statistically established confidence interval. Do not count merely staged records as researched or fully mapped.

**Do not seek new comic titles, expand the catalogue or remove existing retained records.** The user previously limited additions to `doctor_appearances_all.csv`; Pass 37 is now the fixed input. Research external sources for the *contents* of those stories, not to discover additional stories. Flag suspected catalogue problems in research notes without altering the bibliography. No need to reopen the earlier 37-pass bibliography exercise.

## 2. Authoritative input files

| File | Purpose |
|---|---|
| `build_guide.md` | Graph Lord schema and editorial standards; sections 3.1, 3.2, 5.1–5.3, 6.1 especially relevant. User correction below overrides the BCE typo. |
| `cast_list.csv` | Authoritative character/filter names; columns name, role_or_group, filter_location, dataset_key_or_id, notes (plus two empty trailing columns). 182 data rows; use actual keys, not guessed synonyms. |
| `doctor_who_comics_pass37_master.csv` | Fixed bibliography: 1,308 retained Doctor/story records. |
| `doctor_who_comics_pass37_full_audit.csv` | Research history: 1,521 records, including 213 exclusions. Never treat excluded rows as new research targets. |
| `comics_telemetry_pass02_first_doctor.csv` | Latest cumulative First Doctor telemetry: 73 rows covering 71 distinct bibliography IDs, including placeholders and provisional beats. |
| `comics_telemetry_pass02_coverage.csv` | One row per First Doctor catalogue record, field-level research coverage. |
| `comics_telemetry_pass02_changes.csv` | 22 telemetry rows changed in Pass 02, for provenance. |

These files were inspected at handover; the row counts above were checked directly. Original files are preserved unchanged. Prior source URLs and status labels are historical research claims, not independently reverified in this handover. In particular, do not assume a general appearances index proves plot details, dates or character participation. Verify when possible.

Bibliography columns: `record_id, Doctor, story title, publisher, decision, verification, notes, source_url, change`. IDs are persistent. A Doctor/story record is not necessarily a unique narrative: genuine multi-Doctor stories have multiple records. Preserve same-title distinct publications.

## 3. Prior bibliography rules (historical context, not an instruction to reopen the catalogue)

Licensed comics, original narratives at story level, not reprints or collections as additional stories. Multi-Doctor eligibility controlled by the previously supplied Tardis Wiki multi-Doctor list: no manifestation-only or unlisted extra incarnations. Backup strips require Doctor, companion, named villain (e.g. Rassilon) or Absalom Daak; Paternoster Gang count as companions. Dalek publications require Doctor or Davros, with Absalom Daak exception. Doctorless eligible stories use the principal character in bibliography Doctor column. Include 16 Give-a-Show Projector narratives and Wall's Sky Ray Daleks Invade Zaos as one adventure; exclude nonnarrative Weetabix cards. Earlier same-title/same-Doctor cross-media exclusions and recent untitled-strip exclusions remain historical decisions. Latest instruction supersedes any further catalogue pruning. Two potential narratives were deferred at Pass 37: untitled 1994 Yearbook and Tales of the Dark Times; do not add now.

## 4. Telemetry schema

Use build guide §5.1 example and §5.2 fields together. Current CSV columns (preserve these):

`id, record_id, doctor, series, era, title, location, year, yearLabel, y, transit, companions, event, note, category, flags, branchId, branchFromId, source_url, date_confidence, location_confidence, cast_confidence, beat_status, research_status`

- `id`: unique stable beat ID, existing pattern `COM-CM01-0001-01`; `record_id`: stable original bibliography ID. Additional beats use sequential suffixes; preserve existing IDs where possible, document revisions.
- `doctor` / `series`: exact build guide filter keys and cast reference; one Doctor per beat. Doctorless records use appropriate series (guide examples Sarah Jane Smith, Harry Sullivan, K9 (Australian Series), Spin-Offs). Do not invent unsupported filter keys for Curator or other characters; inspect cast list and flag mapping ambiguities.
- `era`: descriptive personal-timeline era, e.g. `Classic • John and Gillian`.
- `title`: preserve base story title, optionally append numbered beat/location subtitle.
- `location`: specific narrative setting; `y`: numeric coordinate in prescribed band. Integer band values suffice until consistent finer coordinates are established. Never use arbitrary zero for unknown.
- `year`: numeric in-universe astronomical/decimal year; `yearLabel`: human-readable approximate date/period. Blank year is acceptable in research CSV, not a final plot-ready beat.
- `transit`: allowed values `origin`, `vortex`, `local`, `summons`, `scoop`, `eddy`, `variant`; leave unknown until supported. Do not automatically infer travel method.
- `companions`: comma-separated canonical names from cast_list, relevant recurring characters where present in that beat; don't automatically copy cast into every beat or invent companions. Distinguish unknown cast from confirmed solo. Keep other qualifying Doctors on separate beats/worldlines.
- `event`: concise original synopsis of what happens at the beat; `note`: context, uncertainty, dating rationale, editorial decisions.
- `category`: `comic` for the comic narrative; `flags`: JSON array string in CSV (e.g. `[]`), allowed `regen`, `variant`, `echo`, `novel`, `audio`, `mini` only as appropriate.
- `branchId`, `branchFromId`: optional divergent trajectory linkage; do not invent links to absent datasets. Mainline continuous era beats should not use echo flags merely because multi-Doctor.
- Research-only fields (`record_id`, source URLs, confidence/status): keep in staging; final JSON must conform to actual app schema. Source URLs should support specific facts; record which fields they support in notes. Separate explicit source facts, inference and editorial assumptions.

## 5. Spatial bands (build guide §3.2)

| Band | Label | Meaning/examples |
|---:|---|---|
| -03 | Vortex & Dimensions | Time Vortex, TARDIS interior, Land of Fiction, Anti-Matter Universe, Dark Times, Medusa Cascade |
| -02 | Pocket Universes | E-Space, Bubble Universe, Confession Dial, Doll's House, Solitract |
| -01 | Parallel Earths | Inferno Earth, Pete's World, Year That Never Was, Turn Left, 73 Yards, Wish World, Unbound |
| 00 | Totter's Lane | 76 Totter's Lane, Coal Hill School, Shoreditch |
| 01 | Greater London | Westminster, Powell Estate, Tower of London, Heathrow, Ealing |
| 02 | Home Counties | UNIT HQ Kent/Surrey, Brendon School, Pease Pottage, Colchester, ATMOS Factory |
| 03 | England | Leadworth, Sheffield, Bristol, Liverpool, Manchester, York, Cornwall, Stonehenge, Stockbridge |
| 04 | United Kingdom | Scotland, Wales (Cardiff etc.) |
| 05 | Europe | Paris, Rome, Pompeii, Venice, Berlin, Seville, Amsterdam, Vienna |
| 06 | Earth (Global) | Americas, Africa, Asia, Australia, Antarctica, oceans, prehistoric Earth |
| 07 | Earth Orbit | Nerva, Satellite Five, Starship Titanic, orbital fleets |
| 08 | The Moon | Lunar bases, Apollo 11, lunar egg |
| 09 | Inner Solar Sys | Mars, Venus, Mercury |
| 10 | Outer Solar Sys | Titan, Saturn rings, Pluto, Neptune orbit, W3 |
| 11 | Human Empire | Starship UK, New Earth, Demon's Run, Stormcage, colony ships, deep space |
| 12 | Alien Worlds | Skaro, Telos, Peladon, Karn, Mondas, Androzani, Trenzalore, Midnight, Vortis, Marinus |
| 13 | Gallifrey | Capitol, Panopticon, Matrix, Eye of Harmony, Arcadia, Death Zone, Shada, Lungbarrow |

`Math.floor(y)` must select the correct band. The field range in guide says -3.9 to 13.9 but values below -3 floor to -4, which is not a listed band: use -3 or greater unless app behavior is checked. Unknown locations stay blank. Do not force unknown ocean to Earth without evidence; the specific Underwater Robot correction below is user-authorised.

## 6. Dating rules (user updates override guide)

**End of universe = 18 billion CE, positive `18000000000`, not BCE.** Original guide has a typo; maintain this as an editorial plotting convention, including reducing dates beyond that endpoint where required. Preserve original narrative date in notes if compressed. Guide FULL axis is -15e9 to 1e14; do not change app scale presets merely because of the editorial cap. No need for precise month/day if unknown. Never substitute publication date for narrative date unless explicitly a justified contemporary-setting estimate.

**Gallifrey:** at Doctor age ~400 during the first 1963 story, Gallifrey year is 1963. Formula: `1963 + (approximate Doctor age - 400)`. At ~700 in The Deadly Assassin, Gallifrey is 2263. At ~900, 2463. This is a user-defined convention, not canonical dating. Following The Day of the Doctor, Gallifrey's relocation to the end of the universe overrides the ordinary age relation (use ~18 billion CE where that setting applies; distinguish earlier visits and temporal exceptions). Do not assign an age without a rationale.

**Carry-forward:** when a story has no temporal indicators, consider whether the Doctor only travelled in space from the previous adventure. Inherit the preceding anchored date in *personal chronology* if reasonable, not blindly the preceding CSV or publication row. TARDIS travel can be purely spatial and still require a new beat. Explicit temporal evidence overrides inheritance. If predecessor uncertain or no anchor, leave unknown. Document anchor record/beat, chain of inference and rationale. Label convention-derived dates approximately (e.g. `~2500 CE`) and do not present as confirmed.

Dating preference: explicit date; identifiable historical event/person; established fictional chronology; technological/narrative clues; Gallifrey age convention where appropriate; carry-forward if reasonable; otherwise unknown. Use distinct confidence labels (confirmed/supported, inferred/estimated, editorial convention, unknown). Preserve original research labels when unchanged. Avoid arbitrary future years for alien worlds. Fictional historical divergences override real history where established (e.g. Moon Landing's fictional 1970 mission was reported in earlier research; verify rather than assume).

## 7. Beat splitting (§5.3)

One story and one Doctor per beat. Every travel by TARDIS, time tunnel or vortex manipulator creates a new beat regardless of distance or time change. Otherwise split only if Doctor personally travels between spatial bands, distinct time periods (at least a month unless time travel), or distinct planets/celestial bodies/dimensions, even if both bodies occupy same band. Do not split ordinary sublocations in same band and time, regions on same planet and time, companion-only journeys, or merely mentioned locations. Guide suggests separate `untelevised` beats for mentioned locations; these are outside fixed comic research scope unless specifically requested, so note mentions rather than silently creating new catalogue entries. No automatic beat per comic issue. Apply equivalent travel rules to principal character for Doctorless stories (previously proposed working convention). Multi-Doctor stories have separate sequential beats for each retained incarnation. Personal chronology, not publication order or absolute calendar order, drives worldline sequence.

## 8. First Doctor checkpoint and immediate corrections

Pass 02 coverage CSV actually contains 71 records:

| Metric | Count | Percentage |
|---|---:|---:|
| Staged | 71 | 100% |
| Narrative researched at least partially | 23 | 32.4% |
| Provisional full date/location/cast research status | 4 | 5.6% |
| Date coverage flag true | 5 | 7.0% |
| Location coverage flag true | 20 | 28.2% |
| Cast coverage flag true | 31 | 43.7% |
| Beat splitting complete flag true | 0 | 0% |
| Cast only | 8 | 11.3% |
| Pending | 40 | 56.3% |

73 telemetry rows include 40 pending placeholders, 8 cast-only rows, 19 partial rows and 6 provisional researched rows (the latter correspond to 4 bibliography records). Coverage flags are inherited, not evidence validation; re-evaluate all beats before calling a story fully researched. Target 90% of 71 means at least 64 records. User has not required every date to be explicitly canonical: justified estimates count separately.

**User decisions after Pass 02, not yet written into CSVs:**

| Record ID | Story | Required change in Pass 03 |
|---|---|---|
| CM03-0004 | In Reverse | Keep single beat, no extra reverse-time beats. Update note to user decision; date remains unknown until anchored. |
| CM03-0009 | A Christmas Story | Christmas-land is another dimension. Set location `Christmas-land — other dimension`, y=-3, record user-confirmed classification; remove contradictory unresolved-band note. |
| CM01-0006 | The Underwater Robot | Set location `Earth — deep ocean / underwater robot`, y=6, record user-confirmed Earth setting; remove contrary unknown-planet note. |

Update coverage after applying these corrections; no claim of new temporal evidence. Review the previous cast assignments against exact cast names (John Who, Gillian Who). Prior working choice: plot John/Gillian comics' depicted locations rather than blanket Land of Fiction/dream classification; note competing interpretations, revisit if evidence warrants. Existing initial mappings are provisional and may contain errors. Do not copy unsupported details from old assistant summaries as established facts.

## 9. Recommended next pass and ongoing workflow

1. Load and validate exact attached files. Apply three user corrections above first. Keep Pass 02 unchanged, output cumulative Pass 03 First Doctor telemetry plus coverage and changes.
2. Determine First Doctor personal timeline anchors, especially John/Gillian sequence; publication order may be a provisional clue only. Research remaining early TV Comic stories, then 16 Give-a-Show Projector stories, modern and multi-Doctor appearances. Use story-level synopses, original strips where available, and reputable secondary sources for actual settings and events. External research is allowed for contents of retained titles. No searches for more catalogue titles.
3. For each researched record, establish cast, actual locations, dates and travel sequence; apply dating and spatial rules, then split as justified. Document unknowns, source accessibility and confidence. Check earlier provisional rows as part of this effort. Use actual retrieved evidence, not invented source claims. If only a snippet supports a limited fact, mark it as such. No promises of future or background work; deliver a substantive batch and actual files in each pass.
4. Maintain cumulative telemetry CSV (one row per candidate/actual beat, one placeholder per unresearched story), coverage CSV (one per record), and changes CSV. Keep original master/full audit immutable. UTF-8 CSV; stable IDs, no accidental row loss. Track field-level coverage by unique record_id; require all necessary beats to satisfy a field before marking story-level coverage, not just one populated beat. Report confirmed vs estimated dates, usable y, cast, completed splitting, personal chronology, fully plot-ready and unresolved counts. Denominator remains fixed per Doctor. Consider adding explicit timeline placement/confidence fields, documented in schema, without silently breaking existing columns.
5. Validate against cast list and build guide before export. Check numeric year/y ranges, unique beat IDs, source record IDs, category/flag/transit values, branch references, exact cast keys and no combined Doctor beats. Ensure no placeholders with missing required coordinates enter final JSON. Arrange beats by personal chronology. Export only when requested/ready to doctor_XX.json or spinoffs.json (War with doctor_09, Fugitive with doctor_13, variants as guide specifies). Existing Graph Lord datasets were not supplied, so integration/order against other media and branch links cannot yet be validated.
6. Keep a brief updated handover at each Doctor checkpoint. Prefer tangible research progress over repeating plans. The user can revise the 90% target as research proceeds.

## 10. Starting message for the next chat

“Continue the Graph Lord comics telemetry project from the attached handover and files. Start with First Doctor telemetry Pass 03, apply the three pending corrections and the dating conventions, then continue researching the fixed Pass 37 catalogue. Do not add or remove comics. Work in cumulative passes with CSVs, source notes and coverage metrics, aiming for the provisional 90% coverage target.”
