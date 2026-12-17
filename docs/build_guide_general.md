# Graph Lord · General build guide

[App](build_guide_app.md) · [Editor](build_guide_editor.md) · [Quick start](../README.MD) · [Original build guide](build_guide.md)

Use this guide for files, data, evidence, chronology and release checks shared across the project. The app guide covers presentation and playback. The editor guide covers authoring and local deployment. The original guide remains available for historical research, individual Doctor rulings and earlier implementation notes.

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
| Confidence | `v2.dateRating`, `v2.placeRating`, `v2.orderRating`, `v2.castRating` | Independent high, medium, low or unknown values. Cast covers friends, foes and monsters. Legacy evidence descriptions remain available. |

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
