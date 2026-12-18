# Graph Lord · App build guide

[General guide and file list](build_guide_general.md) · [Editor guide](build_guide_editor.md) · [Quick start](../README.MD)

The console reads story data and draws journeys. A selection, filter, camera move or manual file import affects the current browser session only. Keep editing and publishing in the separate desk.

## Run the console

From the folder containing [index.html](../index.html), run one of these commands and open [the local console](http://127.0.0.1:8000/). Stop with Ctrl+C.

| System | Command |
|---|---|
| Windows PowerShell | `py -3 -m http.server 8000 --bind 127.0.0.1` |
| macOS or Linux | `python3 -m http.server 8000 --bind 127.0.0.1` |

The page uses Canvas, JavaScript and Web Audio. It requests Tailwind and Google Fonts over the network. The built-in Fifth Doctor theme provides a fallback. Test the layout with the CDN blocked as well as loaded. There is no frontend compilation step.

### Load and verify assets

**Check the plotted beat count and character images before judging the interface.** Browsers can block local requests when opening the HTML file directly.

1. The server loads numbered Doctor JSON files, spin-offs and variants. Use `?data=doctor_01` to isolate one dataset. Check the subtitle and Jump list. A missing single-file request should produce a visible error.
2. To replace the loaded set, open **🐞 → LOAD JSON**. Select all wanted `doctor_*.json` files together, plus `spinoffs.json` and `variants_apocrypha.json` as needed. Ctrl-click on Windows or Linux and Command-click on Mac. Skip archives and manifests. A successful batch replaces the prior set. Check the imported count and any unreadable files.
3. Reopen **🐞 → LOAD PORTRAITS**. Unzip the images first. Select PNG, JPEG, WebP or GIF files up to 10 MiB each. A filename such as `Susan Foreman.webp` matches the character after extension, case, punctuation and accent normalisation. Look for the portrait on a matching **Zoom** beat. Dots remain the fallback.
4. For automatic loads, put images in `assets/portraits/`. Its `manifest.json` is a plain filename array such as `["Susan Foreman.webp","5th Doctor.png"]`. Decode sequentially, crop to static 128 × 128 thumbnails and redraw once per batch. Manual images take precedence for the session.
5. Load [allthemes.css](../allthemes.css) with **🐞 → LOAD CSS** if necessary. A successful load closes only the drawer. Keep the bug button available and prevent a hidden drawer from intercepting Audio or other switches. A failed batch must leave a way to retry.

## Console layout

| Area | Behaviour to preserve |
|---|---|
| Header | Title and bug at left, centred two-line last-control text in reserved space, Doctor selector stable, theme drum at top right. Long messages and slider feedback must not push the selector. |
| Eleventh theme | Give the last-control text its own light amber `#ffda80` colour and remove its shadow for legibility. |
| Control panel | Keep the media switches, variants, Temporal orbit, Max Focus dial, companion and foe filters and search together. |
| Viewscreen | Give the plot the horizontal space freed by stacking the shortened Space Focus and Magnify sliders in a single left rail. |
| Bottom rail | Pair half-width Time Focus and Z Focus. Keep the housing shallow without shrinking the handles. Use a large glowing, themed RESET in the lower-left intersection. |
| Inspector | Show the beat fraction as `01/01`, the Doctor, story, date, place, cast and travel details. Clicking the title highlights related beats. |
| Edge tabs | Click or drag to fold controls and, on wide layouts, telemetry. Keep playback accessible with controls folded. |

Keep the old Centre switch, spatial band menu, X/Z toggle, Temporal Orbit and Spatial Anchor sliders and Full/Core/Classic/Modern button bank out of the console. Band selection belongs to the editor. The single **Temporal orbit** button is the text-label exception among the compact switches.

## Selecting and filtering

- Open on the First Doctor if available, while retaining Fugitive earlier in the underlying route. Show footnotes with other media by default.
- **ALL** covers every loaded incarnation. **W** selects War. Repeated presses on 9, 10, 13 or 14 cycle the corresponding alternative views, including Shalka, Meta-Crisis, Fugitive and post-bi-generation.
- **Sixteen has no dedicated button.** Use ALL, search or Jump. The loader tries `doctor_01.json` through `doctor_16.json` and adds numbered filenames from the `datasets` array of `data/manifest.json`. A future `doctor_17.json` can also be imported manually. Preserve the ordinal label, fallback colour, route and regeneration handling. Named incarnations require explicit identities and succession rules.
- Media and variant switches cycle visible, highlighted and hidden. Keep screen minis distinct from written shorts. Apply legacy conversion only where appropriate. Crew filters use the recorded cast.
- Search from two characters across titles, places, people, monsters and dates, including year ranges. Jump and previous/next navigation act on the visible sequence. Verify that a selected beat remains identifiable by stable ID.

## Coordinates and camera

X uses a signed logarithmic transform centred on November 1963. For `d = year − 1963.896`, use `sign(d) × log10(1 + abs(d) / 50)`. Normalise to the current domain before applying focus. Treat a BCE year as negative. A changed date window changes the view only.

| Temporal orbit press | Start | End |
|---|---|---|
| Modern | 1950 CE | 2050 CE |
| Present | 2000 CE | 2030 CE |
| Classic | 1960 CE | 1990 CE |
| Humanian era | 2000 BCE | 4000 CE |
| Humanian past | 1000 BCE | 1950 CE |
| Humanian future | 2050 CE | 5000 CE |
| Rassilonian era | 1,000,000 BCE | 8000 CE |

Y uses the [shared spatial bands](build_guide_general.md#spatial-coordinates). Normal view has display limits of −4 and 14.2. Z expresses personal sequence. Normalise the personal index, warp around its anchor and project the depth with the camera rotation. Z adjustment enables 3D independently of Time Focus.

- **Max Focus** boosts normal time, space and depth. Drag vertically, scroll or use the keyboard. Double-click resets the dial. Z uses `12^t` times the boost in normal mode. In Zoom the dial becomes **Embiggen**, so Z reports `12^t` alone.
- **Magnify** enlarges the normal image up to 80×. Keep scanlines on the screen and phosphor glow aligned with the moving camera. Apply the same viewport transformation to hit testing.
- **Speed and Z** use Magnify-style levers. For normalised travel `t` and usable length `L` in pixels, knob scale is `1 + 0.5 × min(1, max(0,L)/240) × sin²(πt)`. A 24 px knob gains at most 1 px of diameter per 20 px of travel length, capped at 12 px. Measure again after resizing. Test against `getLeverAppearance`.
- **3D pad** supports simultaneous tilt and turn while held. Drag farther for faster motion. Hold Shift for roll in place of turn. Release, cancellation and Reset must stop held movement. Arrows step individual axes and the centre toggles automatic spin.
- **Reset** restores the full date range, focus, camera, anchors and rotation without modifying a beat.

## Playback and Zoom

Plot follows the current anchors. Static Plot holds them. Pulse draws a glowing trail. Speed sets pace. Fade, rainbow, curves, line width and the automatic/all/none label cycle control presentation. Keep straight and smooth paths available. Synthesised pitch follows travel, timbre follows category and theme, and harmony reflects crew and events. The Fifteenth theme adds Espresso and Jukebox.

Zoom starts from the selected visible Doctor beat. Keep the controls shared with normal view. Escape or a second Zoom press exits. Restore the previous selection, curve preference and normal speed limit. Zoom raises the speed ceiling from 3× to 15×, disables Magnify and repurposes the dial to enlarge nodes. Changes to focus and 3D must not restart the journey.

Use separate positions for the Doctor, TARDIS and cast. Unknown cast does not establish a departure. A farewell parks a character until an independent path has a unique matching year **and** spatial coordinate. Never choose the next point by year alone. Keep compact arrival labels and preserve full source labels in data.

Keep same-story legs at half personal spacing and other legs at full spacing. Use explicit story IDs before title matching within the same Doctor and medium. Follow a regeneration link only to the immediate successor, including Eight → War → Nine. For timeline branches such as `eighth-A`, return to the divergence point before resuming the trunk. Omit unrelated branches, echoes and non-plot rows from the journey.

## Checks before release

Run `python tests/test_graph.py`, `python tests/test_console_controls.py` and `node tests/test_zoom.js` from the root. Use the platform’s Python 3 command. Browser tests need Playwright and Chromium. The Node harness simulates drawing and timing.

1. Check normal and Zoom views at 1920, 1440, 1280 and 700 px. Verify wrapping, readable theme 11, stable header controls, accessible Audio and a working debug drawer.
2. Exercise all seven orbits, independent X and Z, the three levers, diagonal drag, release, Reset while held and scanlines under magnification.
3. Test a single dataset, a batch, failed imports, portrait overrides, a missing Sixteen file and later numbered Doctors. Confirm that no Sixteen button appears.
4. Derive Susan’s departure from beat `10b`. Test successful continuation and rejection of each one-coordinate mismatch. Use the current selected beat and compact arrival text in the harness.
