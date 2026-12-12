# Graph Lord — Zoom function build guide

Status: experimental prototype v1, 12 December 2026. Chas. Review branch only; The Dude authorises merges. This document describes the current implementation, its data contracts, limitations, regression tests and next development steps. It is separate from the main build guide; the existing data and editorial rules in docs/build_guide.md remain authoritative.

## 1. Purpose and scope

Plot is the overview of the Doctor's personal trajectory. Zoom is an animated, close-following presentation of the same beats: the Doctor remains in the centre of the viewport as time and space scroll past, trails grow behind the travelling nodes, the background changes with the spatial band and arrival readouts identify the story, place and date. It is not a second chronology database and does not invent physical visits.

This version implements the core of phases 1–3 (camera, playback, character trails, existing independent waypoints, procedural band backgrounds). Individual portrait/sprite graphics and definitive TARDIS movement data are deferred. The existing temporal domain FULL/CORE/CLASSIC/MODERN controls are unchanged and distinct from the new ZOOM journey button.

## 2. Using the prototype

1. Open index.html as usual. For the initial acceptance test, select First Doctor, enable TV only, turn variants off and clear any companion filter. The route starts at the first matching plotted mainline beat, not necessarily the first broadcast story when all media are enabled.
2. Click ZOOM beside Plot (also available in the compact controls). It starts automatically unless the system requests reduced motion.
3. Observe the current story, location, date, band, transit type and beat count. The camera remains centred on the Doctor while the graph moves around them. Each arrival has a short hold before the next journey.
4. Press Pause/Play to freeze or resume. The overlay previous/next controls and existing desktop/compact previous/next buttons both pause automatic playback and animate a single step. In flight, Next completes the current forward leg and Previous reverses it; at a stop, they advance or reverse one beat. At the end, Play restarts.
5. Exit Zoom (or Escape) returns to the regular graph. Clicking Plot, static Plot, Pulse or 3D exits Zoom before running that control. A route-changing filter or a data import closes Zoom; reopen to use the new route. Reduced-motion mode starts paused and uses immediate manual transitions.

The existing speed slider controls travel duration (bounded to keep very short and very long legs usable); the arrival hold is also speed-scaled.

## 3. Architecture and files

- index.html: isolated window.GraphLordZoom module, two buttons and one import invalidation hook. The module mounts a Canvas 2D overlay inside canvasWrapper, with its own controls and readout. It is inline so the existing single-file/offline HTML workflow does not gain an external script dependency. No external artwork, fonts or network dependency is added by Zoom.
- tools/test_zoom.js: dependency-free Node test of the model and simulated DOM/Canvas/requestAnimationFrame playback using data/doctor_01.json.
- docs/zoom_build_guide.md: this document.

The existing telemetryCanvas, Plot route drawing, timeline domains and controls remain the normal graph. Zoom has its own session and animation frame, stops competing Plot/Pulse/3D auto playback when opened, and does not change the regular graph's selected beat, visible count or focal coordinates. Exit does not restart previously stopped playback. No JSON, master CSV, cast catalogue, transit values, CSS themes or production packaging rules are changed.

### 3.1 Route

Use the existing getFilteredBeats() result in stored personal order. Select only mainline Doctor rows, excluding branch, echo, variant, companion-only, nonphysical and non-plot rows. Do not sort by calendar year. Restrict cross-incarnation continuity to a marked regeneration leading to the next recognised incarnation; otherwise treat the series change as a discontinuity, not a time journey. Fugitive and alternate/incarnation-unknown routes are not silently joined to the canonical sequence. Multi-Doctor and variant-specific Zoom routes are future work.

Filtering can skip intervening beats: the resulting animation is a filtered presentation, not a new evidence claim. This prototype follows the selected sequence, not the complete independent timeline of every actor.

### 3.2 Camera and temporal coordinates

Convert year with the existing symlogTransform; retain the existing normalised y. A leg interpolates these coordinates with smoothstep easing. The viewport maps the moving camera position to the centre (x = 50%, y = 48% to leave room for controls). Adaptive X and Y scales are interpolated logarithmically between beat-specific scales; this keeps billion-year jumps and month-scale trips navigable. No changes to stored years, y or personal order. Relative layout and durations are schematic, not real elapsed time or distance. The latest 120 completed legs are rendered for performance, plus the in-progress leg. Reverse playback retracts the current trail.

### 3.3 Actor model and evidence

Build immutable per-beat snapshots from friends and foes, or from the legacy companions string where the split is not available. These represent named cast at a beat, not necessarily who was travelling in the TARDIS. Legacy names are a provisional visual fallback; Solo/Unknown are not nodes. Missing cast information does not prove a character departed: park the last known node with an uncertainty marker, do not draw unsubstantiated movement. Two consecutive known presences can be connected for visual presentation; screen lane offsets distinguish coincident actors and have no spatial meaning. First appearances fade in near the destination; an explicit farewell marker can put a departing actor at the farewell beat even when the cast at that beat omits the actor. At the TV origin 1a, Susan and TARDIS are visible initially and Ian/Barbara fade in, per The Dude's example; this is a presentation-only rule, not a change to the historical dataset.

Detached actors stay at their last known point unless an existing COMPANION_WORLDLINES entry has a unique matching position and a subsequent ordered waypoint. Never infer independent movement by sorting dates. Independent routes are displayed as schematic dashed segments, not a verified travel mechanism. A returning actor with no evidenced intermediate journey fades in at the new known encounter rather than drawing a fictional route.

TARDIS position is a distinct blue box. The current datasets do not track every TARDIS movement. Initial position and vortex-following positions are visual inferences; explicit movement/arrival/aboard text and local-carry text can provide a stronger lead. With ordinary local/space travel and no evidence of TARDIS movement, retain its last inferred position. Reappearance after separation does not prove the intervening journey. The legend marks the TARDIS as inferred where unknown. In Marco Polo, the current 4b note establishes overland travel by the Doctor's party but does not explicitly describe movement of the TARDIS; therefore it stays at the earlier inferred position in the prototype. If a later source establishes it travelled with the caravan, the model can follow that evidence without changing this UI rule. Do not imply TARDIS presence on a scoop, teleport or non-TARDIS trip merely because the Doctor travels.

Friends share green, foes red, TARDIS its own blue, and the Doctor uses the existing incarnation palette independently of theme/rainbow settings. All cast trails are labelled; screen offsets and faded parked nodes separate travellers from people last seen. More than twelve concurrent cast lanes may overlap in crowded scenes; a label collision resolver and actor toggles are follow-up improvements.

### 3.4 Transit styles

Zoom deliberately uses a distinct destination-transit mapping, rather than the regular Plot's category-based dashes. It does not migrate or reinterpret the stored transit field. The same style applies to the known co-travelling actor trail on that leg.

| Transit | Zoom line |
|---|---|
| vortex | long dashes |
| local (including overland) | solid |
| space | dash-dot |
| stationary | short dots |
| scoop | short dashes |
| eddy | dash-dot-dot |
| variant | short dashes (reserved) |
| branch / independent | evenly dashed |
| unknown | sparse dots |

The label displays the incoming transit type. Unknown remains unknown, and the app's existing legacy transit normalisation is respected.

### 3.5 Spatial themes

Use floor(y) in the current 17-band table. For legacy values below -3, clamp the visual background selection to the vortex band only; do not alter the underlying coordinate or resolve the outstanding build-guide ambiguity. Themes are procedural low-contrast Canvas motifs and individual palettes. The outgoing and incoming band backgrounds crossfade during travel; the destination band name becomes the arrival label.

| Band | Motif |
|---|---|
| -3 | vortex rings |
| -2 | pocket-universe rings |
| -1 | parallel-city silhouettes |
| 0 | Totter's Lane brickwork |
| 1 | London skyline |
| 2 | countryside fields |
| 3 | English hills |
| 4 | UK mountain silhouettes |
| 5 | European architecture |
| 6 | terrestrial planet |
| 7 | orbit |
| 8 | lunar palette |
| 9 | inner solar system |
| 10 | outer solar system |
| 11 | futuristic skyline |
| 12 | alien-world palette |
| 13 | Gallifrey palette |

These are distinct palette/pattern combinations, not literal scene illustrations. Future artwork should be optional, locally hosted and licensed, with a procedural fallback; portraits must not become a requirement for playback.

## 4. Validation

Run:
    node tools/test_zoom.js
    python3 tools/test_graph.py

The first is a dependency-free model and simulated DOM/Canvas/RAF check. It reads actual index.html and the current First Doctor JSON. The second is the existing app regression suite; run it in the normal repository environment with its browser dependencies. Do not claim browser layout validation from a fake canvas.

Prototype review: compiled all inline JavaScript with the JS Function constructor and executed the same test function against the fetched branch HTML and real First Doctor data in a JS isolate: 21 checks passed, 50 TV-only mainline beats. Verified automatic advance, pause, manual next and shared compact previous, exit cancellation, filter invalidation, reduced motion, variant/echo exclusion, local vs vortex transit, Susan's explicit farewell and parked position, Vicki's joining, no travel on unknown cast, anchored independent movement, inferred TARDIS parking, band mapping and regeneration/discontinuity rules. The first simulated reduced-motion test used a two-row fixture whose second row was a filtered variant; corrected the test fixture to use the full TV route. The final 21-check run passed.

Manual browser acceptance:
- First Doctor + TV only: 1a An Unearthly Child origin, 1b Paleolithic (the real data includes this additional beat), 2 The Daleks, 3 Edge of Destruction, 4/4b Marco Polo. Check labels, camera, chronological direction, trail and band changes against the dataset, not a simplified example.
- Continue through 10a/10b Dalek Invasion of Earth: Susan parks at the farewell point; next known scene 11 The Rescue brings Vicki in. If Susan has no anchored independent branch she stays where last seen (may move off screen).
- Resize desktop/mobile, collapse controls, change filter and reload data while paused/playing, reverse in flight, verify the regular Plot still works after exiting.
- Verify high-DPI canvas, text overlap, contrast, keyboard access, reduced motion, cross-doctor boundaries and no browser console errors.
- Run existing regression suite and inspect actual browser screenshots before merge.

Not yet executed: real browser rendering, tools/test_graph.py and performance benchmark on all loaded datasets. Mock tests do not establish visual quality. No readiness change to the Doctor research.

## 5. Follow-up work

First complete browser acceptance and tune camera/arrival pacing with The Dude. Then improve crowded actor label layout, actor visibility toggles, independent worldline anchoring and TARDIS evidence handling. Add reusable band-specific illustrations and optional portrait/ship sprites with stable identities; distinct TARDIS designs can be chosen from evidenced model/era metadata when available. Consider route selection for a chosen Doctor, selected starting beat, variant or companion-only journeys and richer regeneration transitions, without requiring JSON migration. Integrate only after owner review.
