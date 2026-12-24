# Graph Lord · General build guide

[App](build_guide_app.md) · [Editor](build_guide_editor.md) · [Quick start](../README.MD) · [Archived original guide](build_guide_archived.md)

Use this guide for shared files, data, evidence, chronology and release checks. **Read only the guides needed for the task.** The original guide is archived; the research guide and technical addendum are opt-in.

## AI reading route — start here

| Task | Read | Stop rule |
|---|---|---|
| Console UI, rendering, controls, sound, Zoom | [App guide](build_guide_app.md) + this general guide | Do not read unrelated guides unless the task crosses into them. |
| Beat desk, timeline editor, corrections, preview or local deployment | [Editor guide](build_guide_editor.md) + this general guide | Do not read the app guide except to validate the viewer; skip both optional references. |
| Ordinary data fixes, chronology, regeneration, Doctor attribution, spatial placement or mentions | This general guide + the relevant app/editor guide only if needed | The chronology, confusing-story, multi-Doctor, extra-solar and mentions rules are already here. |
| Deep research, evidence-gate assessment, historical investigation or unresolved conflict | This guide, then [optional research guide](build_guide_research.md) | **Do not open the research guide unless explicitly instructed or deep timeline/chronology research requires it.** |
| Extended technical implementation or historical regression | Relevant guide, then [optional technical addendum](build_guide_addendum.md) | Do not open the addendum for routine work. |
| Audit an old decision or recover a superseded implementation | Relevant guide, then [archived original guide](build_guide_archived.md) if necessary | The archive is reference material, not authority over newer rulings. |

Read current owner rulings, branch state and applicable code before acting; guides do not substitute for approval. If two instructions conflict, **do not silently choose**: identify the conflict and ask the owner before changing protected data or shipping a migration.

## Decision status and authority

**A documented design is not deployment permission.** Interpret decision language by the following explicit statuses; if a passage lacks a status or source, treat its authorization as **unverified**, not approved.

| Status | Meaning | Permitted action |
|---|---|---|
| **OWNER-APPROVED RULE** | An explicit, attributable owner decision with scope and date/reference. | Follow within that scope, subject to branch and release restrictions. |
| **PROPOSED IMPLEMENTATION** | A design or technical approach awaiting owner agreement. | Discuss, prototype or test on an authorized work branch; do not promote as an approved data ruling. |
| **IMPLEMENTED — RELEASE NOT APPROVED** | Code or migration exists or passes tests, but promotion/deployment approval is outstanding. | Review and test in isolation; do not deploy, merge or modify protected production/catalogue data on that basis. |
| **HISTORICAL / SUPERSEDED** | Earlier research, implementation or assumption kept for audit and provenance. | Consult for context; do not reapply over newer confirmed decisions. |
| **UNVERIFIED / CONFLICTING** | Attribution, authority or precedence cannot be established. | Preserve existing records, flag the issue and seek an explicit owner ruling. |

For new decisions record **status, owner/source, date, affected IDs/files, scope, supersedes/reference, and approval still needed**. Distinguish **approval of desired editor behaviour**, **approval of implementation/migration**, and **approval to deploy/merge**; none implies the others. A successful preview, clean audit, owner feature request or historical note is not production authorization. Do not edit frozen master catalogues, published JSON or main, merge branches, or carry out destructive changes without the required explicit owner approval.


## Essential files

Paths are relative to the project root. **For editing and rebuilding, use the whole branch.** A working viewer alone does not contain the inputs needed to rebuild the story data.

| File or set | App | Editor | Why it matters |
|---|---|---|---|
| [index.html](../index.html) | Required | — | Console HTML, JavaScript, canvas, synthesiser and default style. |
| [allthemes.css](../allthemes.css) | Full themes | — | Additional console skins. The desk has its own embedded styling. |
| `data/doctor_01.json` through `data/doctor_15.json` | Full pre-revision timeline | Required for this starting snapshot | The app can load one file. The editor needs the complete set for cross-Doctor sources, moves and endpoints. War shares 09 and Fugitive shares 13. |
| `data/doctor_16.json` | Sixteen | Required after the migrated set is deployed | Generated from existing sources during the first revision. The editor can show Sixteen before the file exists on disk. Keep the migrated set together. |
| `data/spinoffs.json` and `data/variants_apocrypha.json` | Corresponding routes | Backup if present | Separate datasets, outside the desk’s ordinary edit scope. |
| `data/manifest.json` | Discovery | — | Optional for 01–16. Add later numbered filenames to its `datasets` array for automatic discovery. Manual import also works. |
| `assets/portraits/manifest.json` and named image files | Automatic portraits | — | A plain array of filenames. Manual image import bypasses this manifest. |
| [editor/index.html](../editor/index.html) | — | Required | Desk interface served by the local Python process. |
| [editor/app.py](../editor/app.py) | — | Required | Server and correction handling. Also imported by the builder. |
| [editor/chronology.py](../editor/chronology.py) and [editor/timeline.py](../editor/timeline.py) | — | Required | Shared by desk and builder for migration, ordering, validation and output. |
| [editor/deployment.py](../editor/deployment.py) | — | Required at startup | Imported by the service even if Deploy is never pressed. |
| [editor/Start.cmd](../editor/Start.cmd) | — | Optional | Windows shortcut. Direct Python launch works without it. |
| `docs/eyespider_combined_list/beat_corrections_v1.csv` | — | Required | Existing correction history and new edits. Read access for startup and write access for saves. |
| `docs/eyespider_combined_list/pass2_cast_v1.csv` | — | Conditional | Preserves supplied cast and identifies protected fields. Keep it for a faithful rebuild. |
| `docs/eyespider_combined_list/present_day_interp_v1.csv` | — | Optional | Enables proposed years when present. |
| [build_v2.py](../exchanges/all_doctors_first_pass/eyespider/scripts/build_v2.py) and the inputs below | — | Preview and deployment | Regenerates datasets independently of the desk’s current view. |
| `data/archive/` | — | Created on deployment | Destination for verified backups. It is different from the original input directory `data/archive_v1/`. |

The editor uses Python 3.9+ and its standard library. Git is needed for branch checks in a Git working copy. The app runs in a modern browser. Python can serve it locally. Tailwind and Google Fonts affect the console presentation. Neither Playwright nor Node is a runtime dependency.

### Preview and reproducible rebuild inputs

Keep these directories at their repository locations. The builder resolves its Python imports relative to its script and reads the staged inputs relative to `GL_REPO`. The desk copies inputs into a temporary directory. **The standalone script writes to `GL_REPO/data/` and writes a placement report under the staged docs directory.** Use the isolated preview or an explicitly disposable root. Do not rely on historical machine paths in the script header.

| Path | Required for |
|---|---|
| `data/archive_v1/doctor_01.json` through `doctor_15.json` and `data/archive_v1/spinoffs.json` | Original source beats, carry-over, provenance and disposition audit. Keep these independent of the live output files. |
| `exchanges/all_doctors_first_pass/doctor_*_first_pass_v*.csv` | First-pass enrichment. Keep the highest numeric version for each available code, including FD and WD. Older versions are historical. |
| `docs/eyespider_combined_list/` | Master inputs, corrections and enrichment tables listed below. |
| `editor/` Python modules in the first table | Builder imports as well as editor execution. |

All filenames in the next table are in `docs/eyespider_combined_list/`. **Direct inputs** are opened unconditionally. **Conditional inputs** are read when present. Omitting them can change results or break downstream ID checks even if the process starts.

| Use | Files |
|---|---|
| Direct inputs for catalogue identity | `master_story_list_v0.1.0.csv`, `master_beats_v0.1.0.csv` |
| Direct inputs for historical dispositions | `removed_json_beats_provenance_v1.csv`, `dropped_old_beats_v1.csv` |
| Direct inputs for additions and edits | `foes_additions_v1.csv`, `added_beats_v1.json`, `beat_corrections_v1.csv` |
| Conditional exclusions and splits | `dropped_new_beats_v1.csv`, `split_beats_v1.json` |
| Conditional personal ordering | `first_doctor_interlude_moves_v1.csv`, `eighth_timeline_v1.csv` |
| Conditional date and place evidence | `pass2_fills_v1.csv`, supplemental `pass2_fills_chas_v1.csv` when the base file exists, `pass2_nosource_v1.csv`, `ahistory_dates_applied_v1.csv` |
| Conditional cast and scene evidence | `pass2_cast_v1.csv`, `scene_analysis_v1.csv`, `pass6_monsters_v1.csv`, `pass6_cast_additions_v1.csv`, `pass6_exclusions_v1.csv`, `cast_removals_v1.csv` |

The placement report `placement_clusters_v1.csv` is generated output. Tests, documentation, private story texts and sealed evaluation material are not runtime inputs. Do not bundle private texts or evaluation answers with either application.

## Shared data contract

A story is the work. A beat is a stop in one personal timeline. A character may appear in the scene without owning that timeline. Keep three independent coordinates and their evidence.

| Dimension | Representation | Interpretation |
|---|---|---|
| Calendar | `year`, `yearLabel`, `v2.yearFrom`, `v2.yearTo` | Numeric plotting year, human-readable label and optional range. The midpoint is inferred and the endpoints remain available. |
| Space | `location` and `y` | Named location and fractional coordinate within a semantic band. |
| Personal sequence | `mainlineOrder`, `v2.timelineBase`, `v2.timelineIndex` | Relative order within the Doctor’s sequence and the incarnation’s rank. New insertions may change display positions. |
| Source catalogue | `v2.masterRow` and `v2.masterOrder` | Provenance and fallback ordering. Keep independent of screen coordinates and personal moves. |
| Identity | `id`, `storyId` when known, `v2.sourceIds` | Use durable IDs for corrections, links and audits. Preserve the source of a split or proxy. |
| Confidence | `v2.dateRating`, `v2.placeRating`, `v2.orderRating`, `v2.castRating` | Independent high, medium, low, unknown or none values. Unknown (or blank) means not yet rated; none (The Dude, 22 Dec 2026) means rated: looked at once, no supporting evidence found. It does not mean the stored value is wrong. Cast covers friends, foes and monsters. Legacy evidence descriptions remain available. A migrated none (an interpolated, inferred or placeholder value already assessed as unsupported) is not a claim that a fresh lookup took place. The date and place ratings are derived at build time from the legacy `dateConfidence` and `locationConfidence` labels through `docs/eyespider_combined_list/confidence_map_v1.csv`. A rating set in the editor or by a correction row is kept (including none and unknown) and carries no migration note; `v2.dateRatingBasis` and `v2.placeRatingBasis` appear only on migrated values and record the legacy label used, not a fresh lookup. An unmapped label stops the build. |

Keep source labels, precision and status separate. A story-text anchor, Tardis Wiki, AHistory, an owner ruling and inference have different evidential weight. A date does not establish a place or a personal slot. Do not manufacture precision from the numeric value used to draw the graph.

### Spatial coordinates

Use the integer floor for the band and the fraction for position. Keep older values below −3 visible in the Vortex band without rewriting them. Avoid treating distance within a band as an absolute physical scale.

| Band | Meaning |
|---|---|
| −3 | Vortex and dimensions, including TARDIS-only travel |
| −2 | Pocket universes such as E-Space |
| −1 | Parallel Earths |
| 0 | Totter’s Lane and nearby Shoreditch |
| 1 | Greater London |
| 2 | Home Counties |
| 3 | England |
| 4 | Wider UK and British Isles |
| 5 | Europe |
| 6 | Global Earth |
| 7 | Earth orbit |
| 8 | Moon |
| 9 | Inner solar system |
| 10 | Outer solar system |
| 11 | Human or known space |
| 12 | Alien worlds |
| 13 | Gallifrey and associated locations |

Use a consistent coordinate for a known place. In geographical bands, lower values generally sit nearer the preceding band. For other worlds, use established locations and evidence of human reach. An unknown world can remain unclassified. Treat any inferred lower date limit as a proxy and retain stronger direct evidence.

### Story and beat boundaries

- Split for actual time travel, travel by TARDIS or equivalent, changes of planet, dimension or spatial band, and distinct periods. A new street in the same period and band usually stays in the same beat.
- Separate the Doctor’s movement from a companion’s independent route. A mention alone belongs in the mentions register. A companion-only event cannot establish the Doctor’s presence.
- Keep screen stories separate from adaptations with the same title. Preserve explicit branch relationships, including the shared opening and alternate Eighth Doctor timelines. Never use title matching alone to merge records.
- Preserve transit information and existing records. Carry a correction through the controlled builder rather than editing published JSON or master catalogues directly.

## Timeline rules

### Build contract

1. Identify beats by stable ID. Keep catalogue order, the Doctor’s personal sequence and calendar time independent. Inserting another story can change a display number without changing the relative order of protected TV episodes.
2. Use string IDs for canonical Doctors. The current sequence is `fugitive`, `1`–`8`, `war`, `9`–`16`. Extend the registry for future named or numbered incarnations. New numbered Doctors do not require their own buttons. Both applications open on First by default. Keep Fugitive earlier in the data and show footnotes alongside other media.
3. Use **The Movie** for the Eighth Doctor’s debut, retaining scene suffixes and original titles for reference. Match the specific screen story and incarnation. A shared title alone is insufficient to identify an adaptation.
4. Apply the owner’s changes below before replaying saved editor decisions. Keep the original IDs for moved beats and retain the source of each new beat. Retire an incorrect row from active output without recycling its ID.
5. **Bulk flags are initial defaults.** Subsequent builds must preserve manual corrections, including explicitly cleared flags. Rebuilding must never restore a retired beat, duplicate a generated beat or overwrite an owner correction. Replay saved changes in order, including false and cleared values. A second build with unchanged inputs must give the same result.

### Beat changes

| ID | Action |
|---|---|
| `V2-FIRSTD-0002` | Move to First’s opening position. Rename **The Doctor is Loomed**, main Doctor 1. Add the note “Fight me IRL”. Keep the House of Lungbarrow date of approximately 2300 CE unverified. |
| `V2-FIRSTD-0003` | Retire the Clara-only *Listen* footnote. |
| `256c` | Move the *Listen* barn scene from Twelve to First. Clara and the young First Doctor appear. Start it immediately after Loomed. The intervening years allow insertions. Leave this flashback movable within First’s boundaries. |
| `GL-02-03` | Derive **The War Games (2nd/3rd Doctor Regeneration)** from Gallifrey Trial `49b`. Keep the trial itself. |
| `GL-WAR-09` | Derive the footnote **The Day of the Doctor (War/9th Doctor Regeneration)** from `168d`. The source remains in Eleven’s TV story. The footnote carries the regeneration and belongs to War. |
| `GL-11-CALL` | Represent Eleven’s *Deep Breath* phone call separately using `252a2` as the Trenzalore reference. Leave Twelve’s opening beat intact. |
| `304b/c`, `304b/c-2` | Associate the UNIT scene of *The Giggle* with Fourteen and the *Church on Ruby Road* scene with Fifteen. Preserve the previous Doctor as provenance. |
| `GL-15-16` | Derive **The Reality War (15th/16th Doctor Regeneration)** from `317d` as Sixteen’s opening TV beat. The main Doctor is Fifteen. |
| `GL-16-RETURN` | Use the same source for Sixteen’s closing footnote **Doctor Who Will Return**. It is an undated boundary proxy. |

### Shared fields

| Field | Meaning |
|---|---|
| `v2.multiDoctorStory` | Applies to the linked story. It makes no claim that everyone appears in every scene. |
| `v2.mainDoctor` | Story owner, with separate ownership for a regeneration proxy where listed. Assign for multi-Doctor and regeneration stories. Default or unresolved ownership uses the current Doctor when calculating movement. |
| `v2.multiDoctorBeat`, `v2.doctorsPresent` | Record encounters and known scene participants independently. Unknown presence differs from a confirmed empty list. |
| `v2.variantDoctor` | A non-canonical incarnation appears. A variant alongside a canonical Doctor does not cancel the canonical Doctor’s constraints. |
| `v2.fixedAnchor`, `v2.boundary` | Protect the beat. Each Doctor has at most one start and one end. Shared events count once per role. An ordinary order-protected TV beat needs no boundary flag. |
| `regen`, `flashback`, `flashforward` | Individual entries in the beat’s flags list. Tag only the relevant incarnation and scene for regeneration. |

Seed flashbacks for First’s *Listen* barn and Twelve’s *Extremis*. Seed a flashforward for Eleven’s *Deep Breath* call. Initially mark both directions on the Sixth Doctor’s *The Mysterious Planet*, *Mindwarp* and *Terror of the Vervoids* material. These broad assignments await manual scene review. Clearing a false positive must stick.

### Multi-Doctor screen stories

| Story | Main | Participating Doctors |
|---|---|---|
| The Three Doctors | 3 | 1–3 |
| The Five Doctors | 5 | 1–5 |
| The Two Doctors | 6 | 2, 6 |
| Dimensions in Time | 7 | 1–7 |
| Time Crash | 10 | 5, 10 |
| The Day of the Doctor | 11 | 1–12 and War |
| Fugitive of the Judoon | 13 | 13, Fugitive |
| Twice Upon a Time | 12 | 1, 12 |
| The Giggle | 14 | 14, 15 |
| The Reality War | 15 | 13, 15 |

### Regeneration ownership

| Event | Main | Regeneration appearances |
|---|---|---|
| The Tenth Planet | 1 | 1, 2 |
| The War Games regeneration | 2 | 2, 3 |
| Planet of the Spiders | 3 | 3, 4 |
| Logopolis | 4 | 4, 5 |
| The Caves of Androzani | 5 | 5, 6 |
| Time and the Rani | 7 | 6, 7 |
| The Movie | 8 | 7, 8 |
| The Night of the Doctor | 8 | 8, War |
| The Day of the Doctor regeneration footnote | War | War, 9 |
| The Parting of the Ways | 9 | 9, 10 |
| The End of Time | 10 | 10, 11 |
| The Time of the Doctor | 11 | 11, 12 |
| Twice Upon a Time | 12 | 1, 12, 13 |
| The Power of the Doctor | 13 | 13, 14 |
| The Giggle | 14 | 14, 15 |
| The Reality War | 15 | 15, 16 |

### Fixed boundaries by beat

| Doctor | Start | End |
|---|---|---|
| Fugitive | Open | The Doctor is Loomed · V2-FIRSTD-0002 |
| 1 | The Doctor is Loomed · V2-FIRSTD-0002 | The Tenth Planet · 28b |
| 2 | The Power of the Daleks · 29 | The War Games · GL-02-03 |
| 3 | Spearhead from Space · 53 | Planet of the Spiders · 76c-unit2 |
| 4 | Robot · 77a | Logopolis · 117d |
| 5 | Castrovalva · 118 | The Caves of Androzani · 137 |
| 6 | The Twin Dilemma · 138 | Time and the Rani · 146 |
| 7 | Time and the Rani · 147 | The Movie · 162 |
| 8 | The Movie · 162b-8 | The Night of the Doctor · 165 |
| War | The Night of the Doctor · 166 | The Day of the Doctor · GL-WAR-09 |
| 9 | The Day of the Doctor · GL-WAR-09 | The Parting of the Ways · 179b2 |
| 10 | The Parting of the Ways · V2-TENTHD-0549 | The End of Time · 215c |
| 11 | The Eleventh Hour · 216a1 | The Time of the Doctor · 252b |
| 12 | Deep Breath · 253b | Twice Upon a Time · 282b2 |
| 13 | The Woman Who Fell to Earth · 284 | The Power of the Doctor · 305e |
| 14 | The Star Beast · 302a | The Giggle · 304b/c |
| 15 | The Church on Ruby Road · 304a/r10Fift | The Reality War · 317d |
| 16 | The Reality War · GL-15-16 | Doctor Who Will Return · GL-16-RETURN |

### Movement rules in priority order

Apply the first matching row. “Outside” means crossing the ordinary start or end of that incarnation’s sequence. Keep the stable ID and Doctor assignment during a move.

| Condition | Reorder | Outside |
|---|---|---|
| Fixed anchor, including boundary proxies | No | No |
| Confirmed no canonical Doctor present | Yes | Yes |
| Different main Doctor plus multi-Doctor story, regeneration, flashback or flashforward | Yes | Yes |
| Flashback or flashforward with current or default main Doctor | Yes | No |
| Other full-length TV or main Doctor regeneration | No | No |
| Other material | Yes | No |

Full-length TV holds high order confidence. Preserve the sequence while allowing new stories between episodes. A seamless link closes its gap to new placements. Retain existing records in such gaps for review. Never infer a seamless link from adjacent placement alone.

### Implementation details and exceptions

A missing `v2.mainDoctor` falls back to the current Doctor for movement only. Use string keys so `"1"`, `"war"` and `"fugitive"` share one representation. Register future canonical incarnations before using them as owners. The app can display future numbered files before the editor knows how to build their boundaries.

The default multi-Doctor designation is `v2.multiDoctorStory`. Promote historical `multi-doctor` markers at story scope and retain prior positive designations. Use explicit screen families or matching catalogue identities. Never infer scene participants from story membership. Explicitly empty `v2.doctorsPresent` means confirmed absence. Unset means unknown. A variant alone and a variant alongside a canonical Doctor have different movement rights.

`GL-02-03` and `GL-WAR-09` serve both participants through shared visibility. Preserve one record per shared event. Fifteen’s outgoing event is *The Reality War*. *The Power of the Doctor* belongs to Thirteen and Fourteen. The *Listen* barn follows Loomed initially, with no seamless lock.

Protect the relative order of full TV stories without turning all of them into fixed endpoints. Honour `v2.fullLengthTV` where specified. The fallback uses media, IDs, split sources and recognised stories. Check ambiguous extras manually. The final *An Unearthly Child* beat `1b` and *The Daleks* `2` close their gap to new automatic placements. Preserve existing occupants for review.

## Evidence and evaluation

1. Start with owner rulings and direct story anchors. Record the stable beat ID and a traceable source for each claim. Keep mixed settings separate. Preserve uncertainty around conflicting accounts.
2. For a dating or placement question, compare date ranges, locations and personal slots independently. Give a compact matrix with candidate, evidence for, evidence against, independent case count, confidence and the observation that would distinguish the alternatives.
3. Count a source family once. Group related adaptations and duplicate records before selecting comparators or evaluation partitions. Do not turn a plotted midpoint, neighbour estimate or previous model guess into independent confirmation.
4. Use only verified, unsealed evidence for proposals. Give numerical probabilities only when the comparison set and method support calibration. Otherwise rank candidates qualitatively and allow mixed or unresolved outcomes. Keep the recommendation provisional.
5. Record gold-list evidence separately from provisional placements. High confidence in TV order does not certify a calendar date, location or cast. Keep related families together and preserve the sealed test. Do not tune against it, expose private text or publish evaluation answers.

## Build and release checks

- Use a non-main working branch. Verify stable IDs, unique endpoints and source references. The timeline revision adds five IDs and retires one active row. Repeating the build must not repeat the migration.
- Run `python tests/test_multi_doctor_story.py` and the tests in both companion guides. In a temporary copy, clear a seeded flag, save, preview, reopen and rebuild. Check the cleared value and compare file contents.
- Require zero audit problems and investigate mismatches separately. A clean structural audit does not verify the historical claims.
- Check all shared boundaries, the First Doctor default, duplicate title handling, mixed settings and a missing optional Sixteen file on an older checkout. Confirm that a full preview can be loaded in the viewer before any local replacement.
- Keep generated datasets and backups separate from the source archive. A guide-only change should produce no JSON, corrections or catalogue diff.

## Timeline decisions and open approvals · 17 December 2026

The owner requested the following editor behaviour. The migration runs in the builder on a copy and leaves the frozen master catalogues intact. **Release decision pending** — the request for editor functionality does not establish a general exception to the catalogue freeze. Confirm the builder-only route before promoting these records. Carry this entry into the combined rulings log when integrating the spin-off branch.

| Decision | Scope and lineage |
|---|---|
| First Doctor | Keep V2-FIRSTD-0002 as The Doctor is Loomed. The owner retired the Clara-only V2-FIRSTD-0003 from this timeline. Move 256c to First, initially second and still movable. Retain the source history. |
| Regeneration proxies | Keep 49b and 168d. Derive GL-02-03 and GL-WAR-09 separately. Use 317d for GL-15-16 and GL-16-RETURN. The latter is an undated terminal marker. |
| Implementation choice to confirm | GL-11-CALL separates Eleven’s Deep Breath phone call using 252a2. The owner requested a flashforward. The separate ID is my implementation choice. |
| Related work | Reconcile 304b/c and 304b/c-2 with the Giggle branch before combining migrations. Do not duplicate carried scenes. |
| Analysis compatibility | On timeline revision 1, mainlineOrder is a display position. Its presence no longer proves independent ordering evidence. To find earlier assigned slots, check v2.priorPersonalOrder for a non-null value, including zero. On old datasets use mainlineOrder. Neither establishes a date or place. |

The Zoom test checks the original 1a → 1b route and the migrated 1a → 1a/r78Firs → 1b route separately. Both catalogue occurrences of part one have the same prior slot. Preserve both IDs and check every half step before the full step into The Daleks. A repeated title elsewhere is a review lead. It does not justify automatically regrouping flashforwards, cameos or boundaries.


---

## Existing rulings — status register (18 December 2026)

**These labels classify the text, not the deployed state.** Owner attributions come from the existing guide and have not been independently reconfirmed. A documented owner research ruling does not authorize production edits, migration, deployment or merge. Mixed sections can contain approved conventions alongside uncertain individual claims: apply status **per claim**, not to the entire section.

| Decision | Status | Limits |
|---|---|---|
| §3.2.2 extra-solar rules | OWNER-APPROVED RULE for expressly attributed owner definitions; UNVERIFIED for inferred individual placements | Heuristics are not verified dates or production permission. |
| §3.5 multi-Doctor participation | OWNER-APPROVED RULE (documented editorial standard) | Doctor and cast presence still require scene-level evidence. |
| §7.1 First Doctor reconstruction | UNVERIFIED / CONFLICTING for speculative dates and sequence | Possibly, presumably and assume are not verified placements. |
| §7.2 Second Doctor Season 6B | OWNER-APPROVED RULE for dated 11 Dec owner rulings; UNVERIFIED for exact sequence | Block and companion windows do not establish calendar dates. |
| §7.3 Third Doctor UNIT convention | OWNER-APPROVED RULE for attributed conventions; HISTORICAL / SUPERSEDED for overridden 1980s intention | Companion years are bearings only; inferred groupings stay labelled. |
| §7.6 Sixth Doctor Mel chronology | UNVERIFIED / CONFLICTING where no explicit owner attribution exists | Working narrative reconstruction, not automatic production authority. |
| §7.8 Eighth Doctor A/B timeline | OWNER-APPROVED RULE (documented build convention); UNVERIFIED for expressly uncertain exceptions | Legacy branch alias remains until approved migration; uncertain stories stay uncertain. |
| §7.50 extra-solar general date heuristic | UNVERIFIED / CONFLICTING as a precise date | Broad bearing only; stronger evidence overrides. |
| §7.51 confusing-story rulings | OWNER-APPROVED RULE for expressly dated The Dude decisions; UNVERIFIED for undated attribution | Preserve each case's stated inference, proxy and source limits. |
| §8.4 mentions register | OWNER-APPROVED RULE (documented editorial standard); PROPOSED IMPLEMENTATION for promotion without evidence | A mention is not a physical visit. |
| 17 Dec owner-requested timeline behaviour and proxies | OWNER-APPROVED RULE for requested behaviour; IMPLEMENTED — RELEASE NOT APPROVED for migration | Release decision pending; no automatic freeze exception. |
| GL-11-CALL derived ID | PROPOSED IMPLEMENTATION | Flashforward requested; separate ID explicitly an implementation choice. |
| The Giggle branch reconciliation | UNVERIFIED / CONFLICTING | Reconcile branches before migrating; avoid duplicate scenes. |
| Older conflicting dates and assumptions | HISTORICAL / SUPERSEDED where later owner rulings override | Preserve audit history, do not restore superseded values. |

**Verification required:** Treat disputed attribution as **UNVERIFIED / CONFLICTING** pending an explicit owner decision. Record new approvals with date, source, affected IDs, scope and remaining release approvals. This register is a documentation audit, not a new owner ruling.

## Research chronology and specialist rulings (original guide)

These sections reproduce owner rulings and specialist research rules from the original `build_guide.md`. Apply alongside the newer timeline build contract above; where rules conflict, verify the latest explicit owner ruling before changing data. Further historical investigations and detailed procedures are in [the opt-in research guide](build_guide_research.md).

### 3.2.2 Placing extra-solar stories in time and space

These rules cover stories set outside the solar system (bands 11–12, plus dimensional and parallel settings). They add to the spatial band rules (3.2.1) and the dating rules (3.1).

#### 1. Decide the species before the year

Classify the main population of the setting as **human**, **alien** or **unknown**.

| Class | Year treatment |
|---|---|
| Human | Apply the distance floor (rule 4). |
| Alien | No floor. Use a stated period or clue; otherwise chain from the previous story's year. |
| Unknown | Use the earliest reading that fits. Do not floor by default. Add `species?` to the note. |

Assume people are human unless the evidence says otherwise.

**What "human" and "alien" mean here (The Dude, 12 Dec 2026).** The labels describe how far out a place is, not only its species. "Human" means known space; "alien" means the far-out, wild settings.
* **Human (known space).** Humans have a permanent, deliberate presence (a colony, mine, base or even a shop), or the place is within reach of, and deals with, a human or human-led organisation (the Earth empires, the Galactic Federation), or its people are close enough to humans to breed with them or take part in human institutions. Mars is human. Peladon is human: its people are not human but are close enough, and it deals with the Federation.
* **Alien (unknown space).** Other galaxies and dimensions (but pocket universes have their own class, below), worlds with no human link, and places where humans are present only by accident or are cut off from their own time and space. Metebelis III is alien: the Green Death visit is plainly alien, and the human settlers in Planet of the Spiders arrived by accident through a time warp.
* **Classes beyond human and alien (The Dude, 14 Dec 2026).** Some places are neither. A planet's class is one of `human`, `alien`, `unknown`, `pocket universe` or `gallifrey`. A `pocket universe` planet (the E-Space planets: Alzarius, Ballustra, Isenfel, Veridis, the Vampire planet) is placed in band -02 and a `gallifrey` place in band 13, whatever its people are like; Alzarius, whose people descend from a human crew, is a pocket universe planet and not a human one. Gallifrey places follow the Gallifrey dating rule (Gallifrey time follows the Doctor's age, section 3.1 "Gallifrey Conventions"), not a distance floor. Pocket universe places have no dating rule of their own: humans found in a pocket universe are almost always there by accident, so their presence says nothing about the space-travel ability of their era and never sets a floor. Look instead for a reference to a human empire (the Human Empire, the Great and Bountiful Human Empire, the Earth Empire, the Earth Federation, the Galactic Federation) in the story text or the wiki page: such a reference is a useful dating clue and is checked for every pocket universe story. Checked 14 Dec 2026 across the E-Space wiki pages (27) and the two E-Space novels held (Blood Harvest, Infinite Requiem): no such reference found, so the E-Space stories are dated from their own text or from the nearest sourced date. Other special cases are added here as The Dude rules on them.
* **A planet has one class.** A planet can in rare cases change class between stories, but those cases are disregarded. If a planet is classed alien once, it is alien always. Record the class per planet, not per story.
* **Keep "unknown" when the evidence is thin.** Do not guess: use `unknown` where neither of the above is shown (the "assume human" default above is for dating, not for this table).
* **Wiki planet pages as evidence (The Dude, 14 Dec 2026).** `docs/eyespider_combined_list/planet_clues_v1.csv` (built by `planets_wiki.py` from the wiki dumps) gives each planet page's clue. Strong "human" clue: the page is in the "Human colonies" category, or the infobox `natives` field names humans. Weak clues, which never change a class alone: intro text about colonisation or about an alien species, and the "Uninhabited planets" category. Sol System and real-world categories are not evidence of a human population. Read the stories tied to the planet and the page's own history before ruling, because a colony category can cover a world whose visit was long before or after the colonists. Where a clue disagrees with the planets list, the planets list stands until The Dude rules; log each ruling in `planets_list_changes_v1.csv` (planet, Doctor, old type, new type, reason).
* **Pocket universes (E-Space).** A planet or story in E-Space has the class `pocket universe` and is placed in band -02. The E-Space trilogy (Full Circle, State of Decay, Warriors' Gate) and its neighbours (Blood Harvest, The Invasion of E-Space) are the pattern: check the wiki infobox `location` and the "E-Space planets" category before placing any planet. The Vampire planet is a pocket universe planet and in band -02 for this reason. Planets in the "E-Space planets" category take y = -2 minus a name-hash fraction (about -2.1 to -2.8); "E-Space" alone is -2.5.

#### 2. Evidence for "human" (strongest first)

1. The story or synopsis says the people are human, or Earth colonists.
2. Earth cultural references, such as 20th-century paintings, karaoke or Earth brands.
3. Earth-style names and institutions.
4. Human-only titles such as a monarchy are weak evidence and never count alone.

#### 3. Evidence for "alien"

1. A named non-human species is central to the setting.
2. The setting is another galaxy or another dimension.
3. The wiki describes the world as alien-inhabited. Having a wiki page is not enough: many human colony worlds have pages too. Judge by what the page says about the inhabitants.
4. Alien-sounding names are weak evidence and never count alone.

An explicit statement in the story or synopsis outranks a wiki description.

The default for an alien setting, like the other defaults in this section, applies only where the evidence hierarchy and the distance floors (section 4) give nothing better. A date stated in the story overrides it.

#### 4. Floor by distance, not one flat 2100

- Human, in another star system: year 2100 or later.
- Human, far outside the Milky Way (the Large Magellanic Cloud, Andromeda and beyond): year 3000 or later.
- A stated period always wins over the floor. If the floor moves a year, say so in the note.

#### 5. Reading vague period words

| Phrase | Year to use |
|---|---|
| "near future" | 2100–2200 |
| "the future" | 2200–2500 |
| "far future" | 3000s |
| "distant future" | 5000s |
| "very far future" | 10,000 or later |

These apply to human settings. For aliens, use the chain rule instead.

#### 6. Anchor to neighbours

- "Not far from X" sets both the band fraction and the year: cluster the fractions near X's.
- Stories that share a setting or series share a base position, with their places clustered within about ±0.02. Examples are the Stockbridge stories and the Concordium stories.

#### 6a. Band 11 fractions

- When a human-space place has a specific year and nothing else shows where it is, the later the year, the higher in the band (The Dude, 24 Dec 2026): 11.05 at 2100 or earlier, 11.90 at 12,000, on a log scale. Method: `docs/research/human_band_by_year_v1.py`.

#### 7. Band 12 fractions

- Use the remote fractions (0.85 and above) only for narratively remote places: other galaxies, distinct realms and "edge of the universe" settings.
- Keep ordinary colony and trade worlds below 0.85.

#### 8. Parallel and alternative worlds

- "Alternative Earth" and "other dimension" settings go in the parallel and pocket bands (−1 to 0 for parallel Earths).
- Ships and stations orbiting such a world share its cluster.
- The visit takes the Doctor's home-time year. The floor does not apply.

#### 9. Mark the confidence

Record each guess so it can be audited. Add a short tag to the note:

- `species?` when the species was inferred or unknown.
- `year-chained` when the year was taken from the previous story.
- `year-floored` when the 2100 or 3000 floor was applied.
- `year-placeholder` when the setting itself is unconfirmed.

---

### 3.5 Multi-Doctor Story Rules

These rules say how to turn a multi-Doctor story into beats under the rules in section 5.3. The worked example is *The Five Doctors*. The rules apply to every multi-Doctor story.

#### 1. Which stories count

- The primary guide is the Tardis wiki "List of multi-Doctor stories". If, in the course of other investigations, a story that is not on the list might be a multi-Doctor story, investigate it further. There is no need to check every story for this.
- Exclude the "Manifestation" section.
- *Zagreus* is an Eighth Doctor story only. The other Doctors, the Brigadier and the rest are holographic or memory avatars created by the TARDIS and the Doctor's mind, and are killed by Rassilon's sword in the end. Romana II, Leela, K9, Braxiatel and Rassilon are real. In general, a Doctor who appears only as an avatar, projection, hallucination or voiceover in the lead Doctor's mind or TARDIS does not count as a Doctor in the story.
- *Past Lives*, *The Artist at the End of Time*, *A Genius for War* and *Two's Company* are degeneration stories. They collapse to War Doctor rows.
- *The Lost Magic* is Twelfth Doctor only. *Master* (#49) is Seventh Doctor only.
- Sections such as Imposters, Lookalikes, Same incarnation and Memory do not make a story multi-Doctor.
- Each Doctor who really appears gets at least one entry in their own file.

#### 2. One Doctor per beat

- A beat has no more than one Doctor. Two Doctors in the same place means two beats at the same location and date, one per Doctor.
- Beats are split by the usual rules in section 5.3: a new spatial band, a new period of one month or more, or a new planet or dimension. Any TARDIS or vortex travel is a new beat.
- A time scoop counts as travel, so being scooped starts a new beat.

#### 3. Companion-only beats

- Notable solo moments for companions or other characters are beats too (for example Susan alone, or Sarah Jane and K9 alone in the story *The Five Doctors*).
- These beats have no Doctor. As in the main list, the main character goes in the Doctor column, and the beat is flagged as a companion timeline.
- Only notable solo moments get a beat. A character travelling to a meeting point is not enough, such as the Brigadier going to UNIT HQ from an unknown place just prior to the story *The Five Doctors*.

#### 4. The friends and foes columns

- The single `companions` column is replaced by two columns: `friends` and `foes`. Together they list only characters physically with that Doctor in that beat. They are not the story's whole cast.
- Every character in `cast_list.csv` is tracked, whether or not they are a true companion. Each character is assigned to one side by who they are, not by how they behave in one story: allies, companions and K9 are friends; villains and adversaries are foes. The Master is always a foe, even when being friendly. K9 is always a friend.
- Vehicles and other characters that fit neither side are assigned a side in `cast_list.csv` by the owner (see 8.8).
- **Adding companion-type friends to `cast_list.csv`:** the guideline for adding a companion-type friend is that the character travelled with the Doctor over the course of two or more stories (not necessarily in the TARDIS: Bret Vyon travelled on a hijacked Dalek ship). There are many exceptions, decided case by case. Sara Kingdom and Bret Vyon appear in one story and are counted. Liz Shaw never travelled in the TARDIS and has always been considered a companion. A character who is present in several stories but never travels with the Doctor (for example Sida) is not added, and a guest in only one or two stories (for example Robert in *Home Truths* and *The Drowned World*, where he is a framing character) is not added. They stay in the story notes.
- This guideline is for adding names. It does not limit the friends and foes already in `cast_list.csv` (the Brigadier, recurring allies, K9, the Master and other recurring foes): they are tracked wherever they are physically with that Doctor in that beat, even if they never travel.
- Only characters in `cast_list.csv` are tracked. The Dude decides additions, exclusions and sides, not per-story behaviour.
- Companions stay with their traditional Doctor unless the story shows them travelling with someone else. Once they travel together, they stay together for the rest of the story. Example: the Brigadier joins the Second Doctor in *The Five Doctors*. Unless they are explicitly separated. Example: The third Doctor and Sarah Jane are with Bessie in the story *The Five Doctors*, but by the time they meet up with the fifth Doctor, Bessie has been left behind.
- **Cast across the beats of one story (The Dude, 12 Dec 2026).** The Doctor's travels matter most. It is acceptable not to have a beat for every other cast member.
  - A story with one time and one location: the story's cast is taken as the cast of the whole story. This is an inference, labelled INFERRED, owner-accepted and not verified.
  - A story that moves between times or places: do not leave the cast blank. Carry the story's cast across all of that Doctor's beats in the story unless contradictory information appears. The same label applies.
  - The carry applies only to story characters who are evidenced for that story. Actor credits and the cast of a whole anthology are not story characters. An explicit absence, a frame story where a character is not in the scene, or any contradicting evidence overrides the carry, and is recorded on the row.
  - The carry stays inside one story and one Doctor. It never copies a cast to another story or to another Doctor's beats.
- **Four things kept apart in research:** actor credit, character presence in the story, a physical shared scene with the Doctor, and companion membership (travelling with the Doctor over the course of stories). A known companion line-up is not a scene cast. A blank cast means unknown, never Solo. `Solo` needs positive evidence (5.2) and an owner ruling where the story is multi-Doctor (7.51).
- Phantoms and avatars are not tracked, even if some sources list them (Liz, Mike Yates, Jamie and Zoe in *The Five Doctors*, and the Brigadier and the other Doctors in *Zagreus*).
- Separate the names with a comma and a space. Use the cast list's dataset key (for example Brigadier, The Master, Jo Grant).

#### 5. Lead Doctor and antagonists

- The lead Doctor is generally the latest Doctor in the story. Cross-check this against the range the story belongs to, and mark the choice as inferred when it is a guess.
- Foes and other non-friend characters are tagged with the lead Doctor's beats, unless the story clearly places them with another Doctor. This default applies only where the character is physically with that Doctor in that beat. A beat with no physical co-presence is not populated from it. Record story-level attribution separately, in `note` or the research CSV.

#### 6. Untelevised or unseen follow-up

- If a story implies a return trip that is not shown (returning a companion home, going back to a location), it gets its own beat, marked untelevised.
- After such a return the Doctor travels on solo, unless the story says otherwise. `Solo` still needs positive evidence under 5.2, and an inferred return alone does not satisfy it.
- A divergent timeline is a branch. Beats in the branch carry a branch id, and the branch's own stories follow it.

#### 7. Dating and ordering

- Order beats by in-universe date, not by story order. The story order is kept in `seq` and in the notes. This is for dating and for calendar-sorted review views only. The stored personal sequence and the production array keep the Doctor's personal order (6.1, 8.1) and are never re-sorted by date.
- Gallifrey beats that happen at the same time share a date. Order them by how they overlap in the story.
- Gallifrey time follows the Doctor's age (about 2263 for the Fourth Doctor, 1963 for the First Doctor at about 400).
- If the setting is uncertain, the previous beat's year for the same Doctor can be used as an absolute last resort, only when no other dating evidence exists, and the note is tagged `year-chained`.
- Multi-Doctor stories for the Second Doctor mostly go in the Season 6B block, which follows *The War Games* and precedes his regeneration. See build_guide.md *Section 7.2 - The Second Doctor* for detailed reasoning.
- Multi-Doctor stories for the First Doctor mostly go during his excursion partway through the story *The Massacre* see build_guide.md *Section 7.1 - The First Doctor* for detailed reasoning.

#### 8. Worked example: *The Five Doctors*

| Beat | Who | Where and when | Notes |
|---|---|---|---|
| a | Susan | Future London (uncertain) | Companion-only. Time scooped |
| b | First Doctor | Earth, during *The Massacre* | Time scooped |
| c | First Doctor, Susan | Gallifrey, Death Zone | |
| d | First Doctor, Susan | Susan's previous location | Untelevised return. The Doctor travels on solo |
| e | Second Doctor, Brigadier | UNIT HQ, 1983 | They meet there. Time scooped |
| f | Second Doctor, Brigadier | Gallifrey, Death Zone | |
| g | Second Doctor, Brigadier | UNIT HQ, 1983 | Untelevised return. The Doctor travels on solo |
| h | Sarah Jane, K9 Mark III | Probably Ealing, 1983 | Companion-only. Sarah Jane time scooped, K9 left behind |
| i | Third Doctor, Bessie | UK, UNIT era | Time scooped |
| j | Third Doctor, Sarah Jane, Bessie | Gallifrey, Death Zone | Bessie is left behind at some point |
| k | Third Doctor, Sarah Jane | Gallifrey, Death Zone | |
| l | Third Doctor, Sarah Jane | Sarah Jane's home, 1983 | Untelevised return. What happens to Bessie is unknown |
| m | Fourth Doctor, Romana II | Cambridge, 1979, during *Shada* | Time scooped |
| n | Fourth Doctor, Romana II | Time Eddy in the vortex | Between 1979 and Gallifrey time |
| o | Fourth Doctor, Romana II | Cambridge, 1979 | Untelevised return, creating a divergent timeline. The Eighth Doctor has *Shada* with Romana II and K9 Mark II in it |
| p | Fifth Doctor, Tegan, Turlough | Eye of Orion, alien world | The Doctor takes ill and goes to Gallifrey |
| q | Fifth Doctor, Tegan, Turlough, Borusa | Gallifrey, Panopticon | |
| r | Fifth Doctor, Tegan, Turlough, Borusa, The Master, Rassilon | Gallifrey, Death Zone | |

- Date order: b, i, m, o, e, h, g, l, a, d, p, n, then the Gallifrey beats.
- The Gallifrey beats (c, f, j, k, q, r) are roughly concurrent. j lines up with q, k lines up with r, and c and f span j and k as well as q and r.
- The Fifth Doctor leads, so The Master, Borusa and Rassilon are tagged with his beat.

#### 9. Defaults when the source is thin

- Give each Doctor whose direct presence is supported one beat at the shared location and date. A Doctor whose presence is only listed is marked "presence unconfirmed" and is not plotted until it is supported (8.2).
- Take the lead from the latest Doctor and the story's range.
- Mark everything inferred and tag the note `lead?` or `structure?`.
- Add a note saying which source would settle it.

#### 10. Evidence of presence
- Each Doctor's presence is judged on its own evidence. The criterion is explicit, direct, individual presence, not a meeting: two Doctors can appear in separate strands without meeting, and that is still participation.
- A source that lists two Doctors without saying whether they meet neither establishes nor rules out either Doctor's presence. Do not assume a meeting, and do not assume that separate strands mean absence.
- Never manufacture a visit.
- Within one incarnation, never duplicate a scene already embedded in that Doctor's own beat; cross-reference it instead. This never suppresses another Doctor's independently supported beat.
- Games take the latest Doctor unless the narrative has the Doctors meet.
- Holograms are excluded unless the recording time is indicated.
- Separate mental projections, telepathy and recaps from physical flashbacks that are genuinely new.

---

---

### 7.1 The First Doctor

* Five Doctors, Solo Stories, John & Gillian, Day of the Doctor - During the story "The Massacre" The first Doctor is separated from Stephen. When he's on his own in Paris, he's picked up by the time scoop and transported to the Death Zone on Gallifrey, he takes part in the story The Five Doctors, meeting Susan. At the end of the story, Rassilon creates several echoes of the fifth Doctors Tardis and the first Doctor uses this to take Susan back to where she was when she was scooped up (presumably 22nd century London) He now has a mostly working Tardis. This is a suitable gap for his solo adventures to happen. He then picks up John and Gillian, travels with them for a while before leaving them off again. Possibly some other multi-doctor happen during this period. He takes part in Day of the Doctor, but that's enough to wear out this tardis echo and he returns to Paris where he continues on with the story "The Massacre"

* The Three Doctors - The events of "The Three Doctors" from the first Doctors perspective take place before all of this though, as that's his first encounter with the second and third Doctors. Possibly this is just after "The time meddler" If he's still carrying the component he stole from the Monks Tardis, that might be what caused the time eddy that disrupted the time scoop.

* Steven Taylor - Due to conflicting sources, assume birth date of 2750
Steven Taylor encountered one of the Rocket Men when he was 21 (before he met the Doctor). The story "Return of the Rocket Men" is set a few years later from that Rocket mans perspective, so that should give a better idea for dating that and other rocket men stories.
* Vicki Pallister - Due to conflicting sources, assume birth date of 2480

---

### 7.2 The Second Doctor

* Season 6b - When the second Doctor is put on trial at the end of The War Games, he is sent to work for the CIA for an extended period before being regenerated this period includes the novel "World Game", most of the second Doctors multi doctor stories and some untelevised adventures

* UNIT dating - *The Web of Fear* (id 40, currently 1965.5) and *The Invasion* (id 45, currently 1969.4) use UNIT dating (see 7.3), and should carry the `unit-date` flag. The replacement dates have not been established yet, so the current dates stand until they are researched and approved.
* **Which stories go in Season 6B (The Dude, 11 Dec 2026).** All remaining multi-Doctor stories with the Second Doctor present go in the Season 6B block, including those where he travels without a companion (for example *The Juror's Story*). This is a placement into the block, not an exact order inside it, and it is an owner ruling, not independent chronology. A source that only tags a story Season 6B supports the block but not the sequence, and does not show whether he travels alone.
  * Not multi-Doctor, so not Season 6B: an anthology of separate untitled stories where each story features a different Doctor in different times and places (*Where's the Doctor?*); a story that is one plot held under two source IDs (*Daleks Invade Zaos*); a crossover where the Second Doctor's own scene and the frame are not established (*Dumb Waiter*).
  * A multi-Doctor story where a Doctor appears only as an avatar, projection or voiceover does not count (3.5 section 1).
* **Cohort windows (personal order only).** When a source names which companions travel with the Second Doctor, the story goes in the matching window of his own timeline. A window constrains personal order only. It says nothing about the calendar year, and the order inside a window is not exact and is never re-sorted by date. Transition serials are not exact boundaries, and print dates are bearings only.

  | Window | Companions | Span (TV run) |
  | :--- | :--- | :--- |
  | A | Ben and Polly | *The Power of the Daleks* (5 Nov to 10 Dec 1966) to *The Highlanders* (17 Dec 1966 to 7 Jan 1967); Jamie joins at the end |
  | B | Ben, Polly and Jamie | to *The Faceless Ones* (8 Apr to 13 May 1967); Ben and Polly leave |
  | C | Jamie alone | *The Evil of the Daleks* (20 May to 1 Jul 1967); Victoria joins at the end |
  | D | Jamie and Victoria | to *Fury from the Deep* (16 Mar to 20 Apr 1968); Victoria leaves |
  | E | Jamie and Zoe | *The Wheel in Space* (27 Apr to 1 Jun 1968; Zoe joins at the end) to *The War Games* (19 Apr to 21 Jun 1969) |
  | F | Season 6B block | after *The War Games*, before the regeneration |

* **Stories with no named companion.** These go in the band "Second Doctor era, unspecific (any window)". It is an owner-approved assumption and not a finding. Companions named only in a TV Comic strip's print date or in the source's era text are bearings, not scene evidence. This replaces the earlier note that the slot for unplaced solo stories was undecided. Do not assume it follows the First Doctor's *Massacre* pattern.

The events of the three Doctors
Miami Beach, 1983 - As seen in "The Name of the Doctor"
the five Doctors - UNIT HQ, 1983 - Meets the Brigadier and they get picked up in a time scoop
the five Doctors - Death Zone Gallifrey
the five Doctors - Leaves the death zone in a tardis echo and returns the brigadier home
untelevised - Picks Victoria up from the Harrisons
untelevised - Picks Jamie up from somewhere (he's had his memory restored by the time lords)
untelevised - Drops Victoria off for graphology lessons
the events of the two doctors
The events of Day of the Doctor (this is probably the last thing he does before regenerating)

---

### 7.3 The Third Doctor

The classic series UNIT stories were mostly intended to be set in the 1980s, but there are too many issues to support that intention.

* UNIT dating - the 1980s intention is overridden. Use the early to mid 1970s pattern for UNIT stories, and put "(UNIT dating)" in `yearLabel`.
* Flag every affected beat `unit-date`, so the dates are easy to find and change later if this decision is revisited.
* *Mawdryn Undead* is left as 1977 and 1983, even though that is a clear contradiction. There's clearly some timey-wimey shenannigans happening. As for Jo Grants clothes, she's just really retro.

* Nearby settings before *The Three Doctors* (The Dude, 12 Dec 2026). When the evidence supports a single in-story period, locations within the same England band may be treated as nearby for beat grouping. This is especially plausible during the Third Doctor's early exile, when he cannot operate the TARDIS. Label the grouping INFERRED and retain the original locations and any contradictory evidence.
* Companion bearings for dating (The Dude, 12 Dec 2026). Liz Shaw suggests a very early UNIT era, 1970 in the stored beats, and Jo Grant suggests roughly 1971 to 1973. Both are bearings, not proof: Liz Shaw occasionally (rarely) turns up in later-era stories. They apply to contemporary UNIT-era Earth settings only, not to time-travel destinations or personal chronology, and an explicit story date overrides them. The "(UNIT dating)" label and `unit-date` flag above apply only where the UNIT convention is actually used.

* The ultimate adventure - This is a case of the same events happening to two different doctors (see also The Lodger, Human Nature) Usually in this case, the later Doctor takes precedence and the earlier adventure becomes a divergent timeline. So in this particular case, the sixth Doctor is canonical and the 3rd Doctor is divergent

* Seven keys to doomsday - At the start of this story, an alternate 3rd Doctor (possibly from the alternate adventure timeline) dies and regenerates into an alternate 4th Doctor as played by Trevor Martin

* Interference - After the 3rd Doctor arrives on the planet Dust, Faction Paradox manipulate events so that the 3rd Doctor is killed, creating an alternate timeline. As this story is set just before Planet of the Spiders, he regenerates into an alternate 4th Doctor played by Tom Baker. This Doctor takes part in the events of Planet of the Spiders with the only difference being that he survives the Metebelis radiation due to residual regeneration energy healing his body. This means that, unlike the dying 3rd doctor in the original timeline, he does not spend ten years in the vortex, trying to get back to earth. The rest of the fourth Doctors timeline proceeds as before.

---

### 7.6 The Sixth Doctor

* Mel
A lot of things happen out of order towards the end of the sixth doctor TV stories. Here's how it looks 

Trial of a timelord - 
  The mysterious planet - the scenes on the planet (which turns out to be earth)
  Mindwarp - the scenes on Thoros-beta
  The doctor is taken out of time by the time lords, leaving Peri on Thoros Beta, then we have the courtroom scenes from mysterious planet and Mindwarp
  Terror of the vervoids - Just the courtroom scenes
  The ultimate foe - at the start of the story Mel and Glitz arrive on the time lord station. From their perspective, this is just after Dragonfire.
    The rest of this story is set on the station
    At the end of the story, the Doctor leaves with Mel
Untelevised adventure - The Doctor returns Mel to Pease Pottage in the 1980s
The sixth Doctor has many other adventures, including solo adventures or with evelyn or other companions
Untelevised adventure - The Doctor returns to Pease Pottage some time before his previous visit to pick up the younger Mel
An unknown number of stories happen
Terror of the vervoids - The main narrative happens here. Seems like Mel knows the Doctor well, this is not their first adventure together
An unknown number of stories happen
The sixth doctor regenerates into the seventh
The seventh Doctor travels with Mel for a while longer before leaving her with Glitz on Iceworld
Some time after that, Mel and Glitz travel back to the time lord station

---

### 7.8 The eighth Doctor

#### Eighth Doctor: Two Timelines (G.U.T.T.E.D.)

The Eighth Doctor's continuity splits into two timelines. Only the Eighth Doctor needs this; other Doctors do not note timeline A or B.

#### The timelines

**Timeline A**: The TV movie, The Eight Doctors, Dying Days, Vampire Science, the rest of the BBC Eighth Doctor Adventures, ending with The Gallifrey Chronicles. (Fear Itself was published later but takes place earlier.)

**Timeline B**: The TV movie, The Eight Doctors, Dying Days, Shada, the Big Finish audio series, Night of the Doctor.

##### Timeline A
- Gallifrey is erased from all history. The Doctor loses his memory and lives on Earth for about 100 years.
- In Sometime Never he gives a crystalline being called Soul a time machine and much of his memory. Soul and the Doctor's adoptive granddaughter Zezzanne crash in Totter's Lane in early 1963. Soul believes he is the First Doctor and Zezzanne becomes "Susan". This is how the Doctor exists at all.
- In The Gallifrey Chronicles the Doctor plans to restore Gallifrey. The attempt creates two divergent endings, both ending with a regeneration:
  - Plan fails: Shalka Doctor, then the Web of Caves Doctor, probably Muldwych, the Emperor and the Relic.
  - Plan succeeds: Gallifrey is restored; the Curse of Fatal Death Doctors follow.
- Timeline A versions: the broadcast An Unearthly Child, the Third Doctor version of The Ultimate Adventure, the Third Doctor dying on Dust, the Fourth Doctor version of Shada, the Seventh Doctor version of Human Nature.

##### Timeline B
- Follows the known timeline more or less. Soul starts to notice something wrong, and after reliving Shada his Eighth incarnation makes different choices, leading to the Big Finish audios. The Time War still happens and Gallifrey is destroyed, but not erased.
- Timeline B versions: the pilot version of An Unearthly Child, a First Doctor with one heart, the Third Doctor surviving Dust (no Faction Paradox interference) and dying on Metebelis III, the Fourth Doctor taken out of time in Shada, the Sixth Doctor version of The Ultimate Adventure.

#### Build rules

1. **Trunk and branch.** Timeline B is the trunk (no branch ID). Timeline A beats use `branchId = eighth-A`, branching from the TV movie anchor. `8th-eda` in 3.4 and 5.2 is the legacy value in the stored data. Both are valid aliases until a migration is approved, and none is made here.
2. **Default.** Big Finish audio is Timeline B, with the exceptions in rules 3 and 5.
3. **Novel-line companions.** Any story featuring a novel-line companion (Fitz, Anji, Trix, Sam, Izzy, Compassion) goes in Timeline A, unless it also refers to the Time War (or similar), in which case it stays in B. Fitz's Story is a known example.
4. **Publication date** is only a fallback when there are no other clues: before 2005 is most likely A, after 2005 most likely B. Companions and references (such as the Time War) take priority. Charley and C'rizz stories from 2001-2004 stay in B.
5. **Out of scope** for the audio rule only (not audio), and still researched with other media: Sometime Never, The Gallifrey Chronicles, Scream of the Shalka, The Curse of Fatal Death. The shared prefix (TV movie, The Eight Doctors, Dying Days) is not audio either.
6. **Pre-1963 Gallifrey stories** (for example The Beginning, Susan's departure) are unaffected. Soul's crash only matters in Timeline A.
7. **Death Comes to Time** appears in only one timeline, probably B but unclear. Leave it where it is and add a note.
8. **The Eight Doctors:** the Eighth Doctor visits his past selves; they do not visit him, so the earlier Doctors' stories need no extra beats.
9. **Other Doctors' files:** the Third Doctor version of The Ultimate Adventure is a branch from the Sixth Doctor version, which is on the trunk. This matches the A/B split. No A/B tagging is needed outside the Eighth Doctor's continuity.
10. **Review.** Keep unclear cases flagged in notes, and send the Timeline A list for review once the Eighth Doctor file is built.

---

### 7.50 General
* If a story features humans outside earths solar system, it's almost certainly 22nd century or later, unless the story states a date or the distance floors in 3.2.2 give something better. EG The Bounty of Ceres (human mining colony), Etheria (starts with an ambush by space pirates)

---

### 7.51 Special Cases (confusing stories)
Stories whose placement keeps raising the same question are recorded here with the ruling, so the question is not asked again. Add an entry only on The Dude's ruling. Each entry below is a ruling by The Dude, dated as shown.

* ***Once and Future*** (The Dude, 12 Dec 2026). Attribute the main run to the War Doctor. His degeneration cycle changes the form he takes. For *Two's Company*, retain the Sixth-body description and Colin Baker credit as source evidence, with story attribution to War. *The Union* is a multi-Doctor exception. Record supported incarnations individually. The coda, *The Final Act*, features War and Fugitive.

* ***The Annihilators*** (The Dude, 12 Dec 2026). Use one proposed beat per Doctor in Lewgate, England. Group Lewgate Docks and the unnamed city morgue into one assumed period and treat the morgue as being in Lewgate. The location and period grouping are owner-accepted inferences. The year remains unknown. For the Second Doctor, carry Jamie. For the Third, carry Liz Shaw and the Brigadier. Label the cast INFERRED under §3.5, record any scene evidence that overrides the carry, and retain the original locations and both source IDs (Second `row49`, Third `row50`).

* ***That Time I Nearly Destroyed the World Whilst Looking for a Dress*** (Short Trips: Past Tense). It is only a beat for the older Polly. The First, Second and Fifth Doctors and their companions appear in scenes that belong to stories already accounted for (for example the 1930s guest house scene with the First Doctor is from *Bide-a-Wee*), and Polly has no significant interaction with any of them. These appearances are not beats for those Doctors, and the Doctors are not given beats for this story. Some sources and older dataset rows spell the title "Looking for My Keys", which is a misquote.

* ***Where's the Doctor?*** (a comic anthology). It is a set of untitled stories, each featuring a different Doctor in different times and places, so it is not a shared multi-Doctor story and the Second Doctor's own untitled story is not placed in Season 6B (The Dude, 11 Dec 2026). The owner-relayed setting (Cyberfactory, about 2300) is kept as owner evidence, and the earlier conflicting 1953 synopsis is kept as a recorded conflict.
* ***The Juror's Story*** (Short Trips: Repercussions). It is multi-Doctor (the page lists five Doctors), but the Second Doctor is not travelling with a companion. It goes in the Season 6B block, and `Solo` is the owner ruling for this story (The Dude, 11 Dec 2026). The Susan listing is not a scene cast.
* ***Card Conundrum*** (a comic). Nothing establishes a setting or a date. The Dude authorised a placeholder, labelled PLACEHOLDER with the location class `placeholder_unnamed_setting`, so that the beat can be ordered and drawn (11 Dec 2026). It is never read as evidence of a place or time.
* ***Error 404*** (a game). It is set after 1996 (The Dude, 11 Dec 2026). The release year is only a display proxy, kept separate from that lower bound.
* ***Light at the End***. Its location is likely the same as for the other Doctors' parts of the story, so neighbouring Doctors' beats are used as a bearing (The Dude, 11 Dec 2026). The bearing is labelled and not verified.

* ***The Three Doctors*** (First Doctor beat `MD-1-S10`) and ***Shada*** (Fourth Doctor, the time eddy beat `MD-4-S20`). When a Doctor is trapped in a time eddy he is on his own, whoever his travelling companions were before or after. So the eddy beat is `Solo`, even where the Doctor was with a companion when he was scooped (Romana II in *Shada*). `Solo` here is positive owner evidence. Applied so far only to `data/doctor_01.json` (First Doctor, `tools/doctor_01_overrides.csv`); the Fourth Doctor data and the other production files are not changed and wait for the Fourth Doctor work.

---

### 8.4 Mentions Register (places, events, people and species)
A mention in dialogue or text is a clue, not a placement. If the Fourth Doctor says he once went to the planet Clom, there may be an untelevised adventure somewhere on his timeline, or on an earlier incarnation's, or "Clom" may be the name of a televised location that was never named on screen. A simple mention does not say which, so it is stored and revisited rather than plotted.

The same applies to mentions of people and alien races the Doctor says he has met. A mention is not evidence of a meeting on the Doctor's timeline. The earlier meeting may be an untelevised adventure, or the person or species may have already appeared on screen or in another story under another name, or unnamed.

* **Storage:** one row per mention in a research CSV (header template in `docs/mentions_register_template.csv`). A mention is never plotted and has no beat ID.
* **Fields:**
  * `mention_id` (stable) and `mention_type` (`place`, `event`, `person`, `species` or `other`).
  * `mentioning_source_id`, `mentioning_story` and `mentioning_doctor`.
  * `mention_wording` (a short paraphrase, not a long quote), `mentioned_subject` and `source_ref` (URL or pinned file).
  * `candidate_resolutions`: `untelevised beat on this Doctor`, `untelevised beat on an earlier incarnation`, `already-seen location, person or species under another name or unnamed`, `unresolved`. More than one can be listed.
  * `evidence_for` and `evidence_against`, as they accumulate, with references, and a `confidence` (`none`, `low`, `medium`, `high`).
  * `status`: `open`, `promoted` (a beat now exists) or `closed` (resolved as a name for an existing location or beat), plus `resolved_beat_id` and `last_reviewed`.
* **An unseen event with a beat (`v2.mentionedIn`, The Dude, 24 Dec 2026):** when an event is only referred to in a story, its beat is named after the event ("Untelevised: defeat of the Krotons"), has category `untelevised` and a story ID of its own, and `v2.mentionedIn` holds the `storyId`, `title` and `doctor` of the story that mentions it. It never carries that story's title, story ID, place or date, so the Doctor is not shown as being in it. A flashback, prologue or cameo that the story does show stays a beat of that story.
* **A scene in another story (`v2.sceneRole`, The Dude, 24 Dec 2026):** `narrative` means the character takes part in the story, so the category is the story's own medium. `flashback` means a memory, retelling or prologue outside the narrative: it keeps the story's title and ID but its category is `untelevised`, whatever medium shows it.
* **Promotion:** only under the evidence standard in 8.2 and the beat rules in 5.3. Promotion adds a new beat and leaves the register row in place, marked `promoted`.
