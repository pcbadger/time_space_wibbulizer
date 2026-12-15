# Graph Lord — Zoom function build guide

Status: experimental prototype v10, 12 December 2026. Chas. Review branch only; The Dude authorises merges. This document describes the current implementation, its data contracts, limitations, regression tests and next development steps. It is separate from the main build guide; the existing data and editorial rules in docs/build_guide.md remain authoritative.

## 1. Purpose and scope

Plot is the overview of the Doctor's personal trajectory. Zoom is an animated, close-following presentation of the same beats: the Doctor remains in the centre of the viewport as time and space scroll past, trails grow behind the travelling nodes, the background changes with the spatial band and arrival readouts identify the story, place and date. It is not a second chronology database and does not invent physical visits.

This version implements the core of phases 1–3 (camera, playback, character trails, existing independent waypoints, procedural band backgrounds). Individual portrait/sprite graphics and definitive TARDIS movement data are deferred. The existing temporal domain FULL/CORE/CLASSIC/MODERN controls are unchanged and distinct from the new ZOOM journey button.

## 2. Using the prototype

1. Open index.html as usual. For the initial acceptance test, select First Doctor, enable TV only, turn variants off and clear any companion filter. The route starts at the first matching plotted mainline beat, not necessarily the first broadcast story when all media are enabled.
2. Click 🧐 beside Plot (also available in the compact controls). It starts automatically unless the system requests reduced motion.
3. Observe the current story, band, transit type and beat count. The camera remains centred on the Doctor while the graph moves around them. On arrival a small label next to the Doctor shows only location and date; it fades before the next journey, or after approximately 1.1 seconds (or the longer dwell) if paused. The normal telemetry inspector shows the selected arrival.
4. Use the existing Plot button (temporarily a Pause/Play button while Zoom is active) to freeze or resume. Existing desktop/compact previous/next buttons pause automatic playback and animate a single step. There is no duplicate control panel. In flight, Next completes the current forward leg and Previous reverses it; at a stop, they advance or reverse one beat. At the end, Play restarts.
5. Click 🧐 again (or Escape) to return to the regular graph. Clicking static Plot or Pulse exits Zoom before running that control. The existing 🎲 3D button instead toggles combined Zoom + 3D in place. The normal Plot control resumes its original action outside Zoom. A route-changing filter or a data import closes Zoom; reopen to use the new route. Reduced-motion mode starts paused and uses immediate manual transitions.

The existing speed slider controls travel duration; longer legs take longer at the same speed setting, with smooth acceleration and deceleration. The arrival hold is also speed-scaled.

## 3. Architecture and files

- index.html: isolated window.GraphLordZoom module, two buttons and one import invalidation hook. The module mounts a Canvas 2D overlay inside canvasWrapper, with its own readout but shared telemetry playback controls. It is inline so the existing single-file/offline HTML workflow does not gain an external script dependency. No external artwork, fonts or network dependency is added by Zoom.
- tests/test_zoom.js: dependency-free Node test of the model and simulated DOM/Canvas/requestAnimationFrame playback using data/doctor_01.json.
- docs/zoom_build_guide.md: this document.

The existing telemetryCanvas, Plot route drawing, timeline domains and controls remain the normal graph. Zoom has its own session and animation frame, stops competing Plot/Pulse/3D auto playback when opened, and leaves the regular graph's visible count and focal coordinates unchanged. The telemetry inspector follows each arrival; exit restores the previous selected beat when it remains in the filtered route, and restores the normal step counter and Plot buttons. Exit does not restart previously stopped playback. No JSON, master CSV, cast catalogue, transit values, CSS themes or production packaging rules are changed.

### 3.1 Route

Use the existing getFilteredBeats() result in stored personal order. Select only mainline Doctor rows, excluding branch, echo, variant, companion-only, nonphysical and non-plot rows. Do not sort by calendar year. Restrict cross-incarnation continuity to a marked regeneration leading to the next recognised incarnation; otherwise treat the series change as a discontinuity, not a time journey. Fugitive and alternate/incarnation-unknown routes are not silently joined to the canonical sequence. Multi-Doctor and variant-specific Zoom routes are future work.

Filtering can skip intervening beats: the resulting animation is a filtered presentation, not a new evidence claim. This prototype follows the selected sequence, not the complete independent timeline of every actor.

### 3.2 Camera and temporal coordinates

Use raw numeric year and existing normalised y. The owner requested on 12 December at 17:31 that the magnification never change between beats: no symlog, focal warp, adaptive zoom or refitting at arrivals. The base affine projection is fixed throughout Zoom, including reverse travel and viewport resize: 1 CSS pixel per year on X and 60 CSS pixels per spatial band on Y. V4 allows manual focus changes only through the existing focus sliders, never automatic zoom. The Doctor stays at x=50%, y=48% of the viewport. Evenly spaced world-anchored guides scroll behind the camera (100-year intervals and one-band intervals); band motifs continue to crossfade.

Travel timing rather than magnification accommodates large distances. In screen units, d = hypot(deltaYear × 1, deltaBand × 60). For playback speed r, travel time in milliseconds is clamp((700 + 550 × log10(1 + d/120)) / sqrt(max(0.12,r)), 450, 12000). The logarithm is used only to determine duration, never to transform coordinates. Progress uses quintic smootherstep, 6t^5−15t^4+10t^3, with zero velocity and acceleration at both ends. At unchanged focus settings the same scale and duration apply in both directions; changing the speed slider changes timing, not size. Travel duration uses base screen units and is independent of manual focus. Reduced-motion mode still steps immediately. The 12-second ceiling avoids excessive waiting on cosmic jumps. Very large jumps may still appear fast, and journeys differing by fractions of a year or band may be visually small at a fixed magnification; these are inherent tradeoffs, not permission to change the dataset. The chosen scale and timing constants are prototype tuning decisions and can be adjusted after owner feedback.

No changes to stored years, y or personal order. Relative durations are schematic, not actual travel time. The latest 120 completed legs are rendered for performance, plus the in-progress leg. Reverse playback retracts the current trail. The ordinary overview graph retains its existing compression.

### 3.2.1 Live counters and shared controls (v4)

Owner request 18:08 UK, 12 December 2026. Both Zoom buttons use 🧐 (pressed state and exit tooltip distinguish active mode). Bottom-left readouts follow the interpolated camera coordinate: YEAR displays whole years with BCE/CE; MILES FROM TOTTER'S LANE displays 0 at origin, ¯\_(ツ)_/¯ for negative bands, 🚀 at band 11 (Human Empire), 😵‍💫 at band 12 (alien space), and ⏰ at band 13 and above (Gallifrey), and rounded approximate mileage elsewhere. The miles are illustrative, not measured geographic coordinates: band fractions are ordinal, not real distances. Band-specific illustrative mile intervals for bands 0–10 respectively are 0–2, 2–25, 25–100, 100–350, 100–650, 100–2500, 1500–12450, 100–22000, 225000–252000, 252000–300000000, 390000000–3700000000. Interpolate within each band and prefix with ≈; adjacent ranges can overlap or jump, especially UK/Europe and Earth/orbit. These choices are provisional display estimates only, not source facts, and no mileage is written into JSON.

Curves uses the shared curveMode control. Every new Zoom session starts with curves enabled; the button switches to straight trajectories. On exit the pre-Zoom Plot curve setting and button appearance are restored. Zoom uses bounded cubic interpolation with neighbouring waypoints as tangent guides, rather than the overview's unbounded centripetal spline, to prevent cosmic-scale overshoot. Camera and Doctor trail use the same interpolant; co-travelling actor trails follow it, independent segments remain straight. Fade toggles age-based fading of friend/foe trails only (24-beat fade down to 12%); Doctor and TARDIS trails remain full opacity. Existing 120-leg history render limit is unchanged.

All three sonification settings reuse the existing telemetrySynth and sonifyBeat engine. Pitch, timbre and harmony play at arrivals and when previewed; with Curves + Pitch, continuous glide follows the moving camera's spatial coordinate. Glide stops on pause, arrival and exit. Pass conformed friends as the legacy crew string for harmony without altering the data. One-shot notes retain the existing synth envelopes. Music behaviour has been exercised with a stub synth, not listened to in a real browser.

Time Focus (X axis selected) is a manual linear multiplier 100^slider (1–100×); Space Focus uses the existing 1–60 slider as a linear multiplier. Both apply immediately, including while paused, remain fixed between user adjustments and leave the Doctor centred. The readouts show Zoom-specific multipliers while active. Node radii, node labels, actor lane offsets and the arrival label font grow with either focus slider using max(X multiplier,Y multiplier)^0.30, capped at 3× to limit crowding. The existing Line slider multiplies all travelling trail widths by its 0.5–2.5 setting, independently of focus. No automatic scaling between beats. Existing state is shared with Plot, so slider settings persist when leaving Zoom; overview focus labels are restored. Select X: TIME if the horizontal control is currently set to Z. No automatic focal warp, rescaling or orbit movement is introduced. The regular rendering hook refreshes Zoom after controls change; existing Plot rendering and data are untouched.

### 3.2.2 Optional character pictures (v5)

The new 🖼️ button beside 🧐 in both toolbars opens a multi-file local image picker. Choose PNG, JPEG, WebP or GIF files (up to 10 MB each), named after the character/node, e.g. 1st Doctor.jpg, Susan Foreman.png, Ian Chesterton.webp, Barbara Wright.jpg, TARDIS.png. Case, accents, spaces and punctuation are ignored in matching filenames to display names. Each successfully decoded image is centre-cropped to a circular portrait with the existing Doctor/friend/foe/TARDIS colour as its border. Missing images retain the ordinary node; no datasets or existing cast data change. The picture moves with its actor and grows with focus. The generic TARDIS image applies to all incarnations for now; a later manifest could distinguish TARDIS models, costume/era, or alternate character identities.

Images are read from the user's device via object URLs, revoked after decoding, and retained in memory for the current page session (including exiting/re-entering Zoom). Reloading the page requires reselecting pictures. No pictures are bundled, downloaded, uploaded or persisted; no external image service is used. Filename collisions resolve to a single portrait; this is an optional prototype rather than a permanent curated portrait library. Use pictures you have rights to use; no image assets have been sourced. The image picker and filename mapping are simulated-test covered; actual file decoding, portrait rendering, label overlap and large-image performance need browser verification.

### 3.2.3 Combined Zoom + 3D (v6)

Enable 🧐 and 🎲 in either order. Neither control requires restarting the route; toggling 3D during travel or while paused preserves the current leg, beat index, direction and playback status. Exiting Zoom returns to the existing overview in whichever 3D state was selected. The original overview projection is not modified.

The existing 3D personal braid uses calendar year (X), spatial band (Y), and personal order (Z). Zoom uses that same axis concept, but an orthographic camera-relative projection rather than the overview perspective/focal warp. Each visible beat receives a display-only Z coordinate equal to its index in the filtered route; the camera interpolates this coordinate along a leg. Z increases in personal order even when calendar time runs backwards. The starting depth scale is 32 CSS pixels per beat, with manual Z focus 12^slider (up to 384 pixels per beat). X and Y keep their existing linear Zoom focus scales. All three coordinates are translated relative to the Doctor. V7 applies the automatic chase heading (yaw, pitch and bank), then the manual X/Y/Z rotation offsets using the existing shared 3D controls. The Doctor therefore remains at the same viewport centre for every rotation and no perspective or distance-dependent magnification is applied.

The existing D-pad rotates the view; its centre control can start/stop the existing automatic rotation. Its layer is raised above the Zoom canvas only when combined mode is active, and restored on exit or return to 2D. The v7 chase camera swings from its initial neutral heading to the direction of travel. Existing rotation angles at activation form the zero point for manual offsets; subsequent D-pad presses and auto-spin rotate relative to the chase direction rather than fighting its automatic heading. The horizontal focus slider works on either X time or Z personal depth using the existing axis toggle; the space focus slider remains Y. The orbit/anchor controls do not move the centred Zoom camera. The local world-anchored 3D grid is a bounded lattice; band backgrounds, year and mileage readouts, line/fade controls, playback, arrival labels, curves, sound and optional pictures remain available. Node labels and portraits face the viewer and actor lane offsets remain screen-space offsets for readability rather than fictional separation.

Known actors inherit the beat's display depth; parked actors retain their previous depth. An existing independent branch is advanced using the current encounter step as a visual depth convention, not an independently verified personal chronology. Detached actors use their own interpolated path rather than snapping to the Doctor's curve. The existing X/Y travel-duration calculation remains unchanged, so depth focus and rotations do not alter journey times. This remains a Canvas 2D projection of 3D geometry, not WebGL or a literal 3D reconstruction of space; no hidden-surface occlusion is attempted and paths may overlap. Very long jumps at fixed magnification remain intrinsically fast.

V6 validation: 64 simulated/model checks pass, including rotation-invariant camera centre, linear personal depth, unchanged 2D projection, depth focus, depth interpolation and parked depth, toggling combined mode while playing/paused, entering Zoom with 3D already active, and restoring the D-pad layer. Existing UI D-pad/auto-spin integration and visual rendering still require actual browser verification.

### 3.2.4 Rear-facing chase camera (v7)

Owner request, 18:41 UK 12 December 2026: follow the Doctor from behind in 3D with some camera swing around corners, rather than a rigid fixed viewpoint. Combined mode now automatically uses the local tangent of the moving path. Sample the curve at progress t ± 0.025 (clamped to the leg), convert coordinate differences to scaled display-space distances, and reverse the tangent when travelling backwards. Desired yaw is atan2(dx,dz) + 0.18 radians (slight shoulder offset); desired pitch is atan2(dy,hypot(dx,dz)) + 0.24 radians, bounded to ±1.48. These offsets expose the trajectory instead of aligning it exactly edge-on. The projection remains orthographic; the behind-the-Doctor effect is a viewing-direction change, not a literal perspective camera translation, and no automatic zoom is introduced.

Damp yaw and pitch exponentially with a 330 ms time constant, using the shortest wrapped angle for yaw. Bank in response to yaw error, capped at ±0.16 radians (about 9 degrees), and let it decay towards zero once the view settles. A change of direction therefore produces a gentle lag and lean rather than a snap; a reversal can still require a substantial swing. The Doctor stays centred, and actor portraits and labels remain viewer-facing. Hold the last direction on arrival (including at the end of a route), and pick up the next direction once motion begins. On first entry use the next connected leg, falling back to the previous connected leg when necessary; discontinuities do not generate a fabricated chase direction. When paused, the view may finish settling without advancing the beat. Reduced-motion preference snaps to the desired heading without the animated swing. Existing D-pad and auto-spin remain manual offsets relative to the chase view, and can deliberately move away from the rear-facing angle.

V7 validation: 73 simulated/model checks passed, including forward/reverse tangent, bounded banking, damping and settling, shortest angle wrap, reduced-motion behaviour, rear-facing projection and fixed centre, live camera movement without magnification changes, and pause without route advancement. Actual camera feel, label overlap and browser frame rate still need testing. No changes to story order or stored data.

### 3.2.5 World-fixed 3D grid and optical flow (v8)

Owner feedback, 00:43 UK 13 December 2026: the grid appears to move with the characters rather than the characters moving through it. V7 used a small local cage (five personal-depth slices) with uniform line opacity and orthographic projection. The underlying line coordinates were already partly world-anchored, but the cage boundaries moved with the camera, its longitudinal connectors changed parity at cell boundaries, and orthographic projection provides no size or parallax cue for motion along the viewing axis. These are plausible causes of the reported impression, not a confirmed visual diagnosis.

V8 draws a globally indexed lattice: time lines at multiples of 100 years, spatial lines at integer bands, depth planes every four visible personal beats. Major-line phase is tied to the absolute integer grid indices, independent of the camera position. Calendar labels at fixed intersections (500-year, five-band, 20-beat intervals) help distinguish neighbouring parts of the grid. Geometry is generated only around the camera within a bounded radius in scaled display units; it is clipped to the view frustum and a finite grid draw distance. Grid bounds are a rendering window, not moving world coordinates. The fixed screen-centre crosshair is removed in combined mode. The band-specific motifs remain decorative screen-space backgrounds.

The v7 orthographic projection remains the rotation/translation stage, but combined mode now applies a fixed-lens perspective stage to both lattice and journey geometry, with focal length and camera-to-Doctor distance both 650 display units. The Doctor retains magnification 1 at the centre; the camera does not change its lens or follow distance during travel. Other geometry changes apparent size naturally with depth, so fixed grid intersections flow past the viewer even when travelling straight down the viewing axis. This deliberately supersedes v6/v7's orthographic-only combined projection. Ordinary 2D Zoom and the overview projection remain unchanged. Manual focus, chase damping, bank and D-pad offsets continue to work.

Clip line segments in camera space before perspective division against a 100-unit near plane and the view frustum, including extreme year differences. Grid alone has a finite far clipping distance; story trails have no additional far plane. Nodes behind the near plane are culled. Preserve contiguous visible trail subpaths so transit dashes remain meaningful. Portrait and label sizes still follow manual node focus; these are viewer-facing screen-space markers. Very rapid journeys can still produce temporal aliasing (several grid cells crossed per frame); actual browser appearance and performance need verification. No dataset changes.

V8 validation: 81 simulated/model checks pass on the 50-beat First Doctor TV route. New checks verify optical flow at world-fixed landmarks, fixed centre and magnification, behind-eye rejection, near/far clipping, a trillion-year line crossing, invariant grid identity and major phase across cell boundaries, and unchanged 2D projection. Browser visual testing, actual frame rate and full existing browser regression suite remain outstanding.

### 3.2.6 Reduced background grid density (v9)

Owner feedback, 00:53 UK 13 December 2026: the v8 grid motion and dated axes are good, but the background contains too many lines. Preserve every major line and date-label candidate, and retain approximately half the minor lines. For each axis-aligned line, the two fixed world lattice indices determine visibility: retain it if major or if their sum is even. This checkerboard selection is anchored to absolute world indices, including negative coordinates, not to the moving rendering window. No changes to lens, camera swing, motion, scale, draw distance, major-line brightness, date labels, or actor trajectories.

V9 validation: all 84 simulated/model checks pass on the 50-beat First Doctor TV route. Three new checks verify exact preservation of the major lattice, 48–52% minor-line retention over representative positive/negative/cosmic coordinates, and stable minor-line visibility across grid cell boundaries. Browser visual confirmation remains outstanding.

### 3.2.7 Lighter arrival labels, sparser grid and relative personal lifespan (v10)

Owner request, 01:07 UK 13 December 2026. The entire arrival location/date bubble now displays at 0.5 opacity rather than 1.0; its fade timing, positioning and contents are unchanged. All major gridlines and year-label candidates remain. Minor lines use the absolute world-index sum modulo four rather than modulo two: roughly half as many as v9, or one quarter as many as the original v8 minor lattice. The phase remains fixed across cell boundaries and negative coordinates. No changes to camera motion or magnification.

The previous personal Z coordinate was the visible beat index. Replace it in Zoom only with a cumulative relative-duration coordinate starting at zero. Between consecutive visible beats, add 0.5 units for the same story or 1.0 unit for different/unknown stories. At default Z focus this means 16 versus 32 display pixels of depth before projection. The import normalizer now preserves existing storyId values as strings; two nonempty IDs must agree, scoped by series and category. If either ID is absent, compare the existing title-base convention (text before the first parenthesis, trimmed, case/whitespace/apostrophe normalized) within the same series and category. Empty/untitled story names do not match. This conservative heuristic can misgroup legacy titles or miss alternate titles; explicit differing IDs are never merged by title. The normalizer does not alter any stored JSON.

Personal depth is cumulative across the selected route, not a calendar date or a measured number of years in the Doctor's life. Filter changes rebuild the relative axis from the visible route as before; hidden stories do not contribute to the spacing. Co-travelling nodes and independent branch steps inherit the current weighted depth, parked characters keep their last depth, and interpolation/reverse/chase heading use the weighted positions. No changes to playback duration, data order, overview Z-axis or story evidence. If reliable age/duration evidence becomes available later, it can replace the gap function without changing the renderer. Grid depth spacing remains in display units, not literal beats.

V10 validation: 89 simulated/model checks pass. First Doctor TV route: 50 beats, 49 legs, 20 same-story gaps at 0.5 and 29 different-story gaps at 1.0, giving total Z span 39 instead of 49. Checked explicit story-ID precedence, legacy title fallback and scoping, missing titles, actual importer preservation, weighted interpolation, half-opacity arrival labels and 23–27% original minor-line retention across representative coordinates. Actual browser rendering and lifespan accuracy remain unverified; this is a relative display proxy, not a canonical age model.

### 3.3 Actor model and evidence

Build immutable per-beat snapshots from friends and foes, or from the legacy companions string where the split is not available. These represent named cast at a beat, not necessarily who was travelling in the TARDIS. Legacy names are a provisional visual fallback; Solo/Unknown are not nodes. Missing cast information does not prove a character departed: park the last known node with an uncertainty marker, do not draw unsubstantiated movement. Two consecutive known presences can be connected for visual presentation; screen lane offsets distinguish coincident actors and have no spatial meaning. First appearances fade in near the destination; an explicit farewell marker can put a departing actor at the farewell beat even when the cast at that beat omits the actor. At the TV origin 1a, Susan and TARDIS are visible initially and Ian/Barbara fade in, per The Dude's example; this is a presentation-only rule, not a change to the historical dataset.

Detached actors stay at their last known point unless an existing COMPANION_WORLDLINES entry has a unique matching position and a subsequent ordered waypoint. Never infer independent movement by sorting dates. Independent routes are displayed as schematic dashed segments, not a verified travel mechanism. A returning actor with no evidenced intermediate journey fades in at the new known encounter rather than drawing a fictional route.

TARDIS position is a distinct blue box. The current datasets do not track every TARDIS movement. Zoom v2 assumes co-location for initial, vortex, local, stationary and blank/unknown transit unless the text explicitly indicates the TARDIS was left behind. For space, scoop, eddy and other modes, retain its last inferred position unless the beat has a TARDIS movement/arrival/aboard lead. The text cues are heuristic, not a proof of presence. Reappearance does not prove the intervening journey. In Marco Polo the TARDIS follows the overland group as a visual default, not a confirmed source claim. First Doctor dataset readback on 12 December 2026: 66 of 383 stored beats have blank transit (including variants); none of the TV rows have blank transit. Unknown transit is never rewritten in the JSON or presented as a confirmed TARDIS journey. This is a display-only convention to avoid a disappearing TARDIS throughout undocumented sequences.

Friends share green, foes red, TARDIS its own blue, and the Doctor uses the existing incarnation palette independently of theme/rainbow settings. All cast trails are labelled; tightened screen lanes use offsets of ±10 px and 12 px row spacing (TARDIS -11/-15 px), with smaller nodes. These are visual offsets, not spatial coordinates. Faded parked nodes separate travellers from people last seen. More than twelve concurrent cast lanes may overlap in crowded scenes; a label collision resolver and actor toggles are follow-up improvements.

### 3.4 Transit styles

Zoom deliberately uses a distinct destination-transit mapping, rather than the regular Plot's category-based dashes. It does not migrate or reinterpret the stored transit field. The same style applies to the known co-travelling actor trail on that leg.

| Transit | Zoom line |
|---|---|
| vortex | solid |
| local (including overland) | short dashes |
| space | dash-dot |
| stationary | short dots |
| scoop | short dashes |
| eddy | dash-dot-dot |
| variant | short dashes (reserved) |
| branch / independent | evenly dashed |
| unknown | solid (display fallback, still labelled UNKNOWN) |

The travel readout displays the incoming transit type. Unknown remains unknown in the readout and dataset, and the app's existing legacy transit normalisation is respected.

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
    node tests/test_zoom.js
    python3 tests/test_graph.py

The first is a dependency-free model and simulated DOM/Canvas/RAF check. It reads actual index.html and the current First Doctor JSON. The second is the existing app regression suite; run it in the normal repository environment with its browser dependencies. Do not claim browser layout validation from a fake canvas.

Prototype v1: 21 model and simulated playback checks passed. V2 review: compiled inline JavaScript and executed the updated test against fetched branch HTML and actual First Doctor data in a JS isolate: 31 checks passed, 50 TV-only mainline beats. Additional checks cover solid vortex/unknown and distinct local styles, blank-transit TARDIS retention, explicit separation, linear equal-year distances, finite leg scale, no duplicated playback controls, arrival-only location/date label, inspector synchronisation, expiry while paused, and telemetry restoration on exit. Existing route, joining, farewell, independent movement, pause/reverse, filter invalidation and reduced-motion checks remain. V3 review: 36 simulated checks passed against the same 50-beat TV-only route. Added fixed scale across all legs/viewport sizes, longer bounded durations, spatial contribution, slider/reverse timing, smooth acceleration/deceleration, and the TV beats 27–28 scale regression. V4 review: 45 simulated checks passed, including mileage boundaries, year formatting, manual focus, fade, curve shape/endpoints, live counters, emoji control, conformed crew audio preview and continuous glide. V5 review: 52 simulated checks passed, adding updated mileage symbols, independent default Zoom curves and restoration of Plot preferences, focus-dependent node/label scale, Line width, and portrait picker/filename mapping. Actual Web Audio output and visual rendering have not yet been tested in a browser. No chronology or dataset edits.

Manual browser acceptance:
- First Doctor + TV only: 1a An Unearthly Child origin, 1b Paleolithic (the real data includes this additional beat), 2 The Daleks, 3 Edge of Destruction, 4/4b Marco Polo. Check the nearby location/date bubble, fixed-magnification camera movement, including short and cosmic jumps, solid vortex trail, compact node spacing and band changes against the dataset, not a simplified example. The Marco Polo overland leg changes to dashed lines.
- Continue through 10a/10b Dalek Invasion of Earth: Susan parks at the farewell point; next known scene 11 The Rescue brings Vicki in. If Susan has no anchored independent branch she stays where last seen (may move off screen).
- Resize desktop/mobile, collapse controls, change filter and reload data while paused/playing, reverse in flight, verify the regular Plot still works after exiting.
- Verify high-DPI canvas, text overlap, contrast, keyboard access, reduced motion, cross-doctor boundaries and no browser console errors.
- Run existing regression suite and inspect actual browser screenshots before merge.

Not yet executed: real browser rendering, tests/test_graph.py and performance benchmark on all loaded datasets. Mock tests do not establish visual quality. No readiness change to the Doctor research.

## 5. Follow-up work

First complete browser acceptance and tune camera/arrival pacing with The Dude. Then improve crowded actor label layout, actor visibility toggles, independent worldline anchoring and TARDIS evidence handling. Add reusable band-specific illustrations and optional portrait/ship sprites with stable identities; distinct TARDIS designs can be chosen from evidenced model/era metadata when available. Consider route selection for a chosen Doctor, selected starting beat, variant or companion-only journeys and richer regeneration transitions, without requiring JSON migration. Integrate only after owner review.
