# ARCHIVED — Graph Lord original build guide

> **HISTORICAL REFERENCE ONLY. Do not use this document as the current build specification, as an instruction to deploy, or as evidence of owner approval.** Start with [the general guide](build_guide_general.md) and follow its AI reading route. For normal work, read only the relevant [app](build_guide_app.md) or [editor](build_guide_editor.md) guide. Open [research](build_guide_research.md) or the [technical addendum](build_guide_addendum.md) only when the task requires deeper historical detail. In any conflict, current explicit owner rulings and approved branch decisions take precedence.

The following text is preserved as the original historical build guide, unchanged below this warning.

---

# Graph Lord v11 — Architecture, Build & Style Guide

**Version:** v11 (`graph_lord_v11.html`)  
**Purpose:** Interactive Space-Time Telemetry Cartography & Audio-Visual Dashboard for *Doctor Who* (Doctors 1–16, War Doctor, Fugitive Doctor, Divergent Variants, and Spin-Offs).
[Doctor’s timeline and the beat editor](#doctors-timeline-and-the-beat-editor) · Owner rules for the revised build.

---

## 1. High-Level System Architecture

Graph Lord is a **zero-backend, browser-native single-page application (SPA)** engineered around a three-layer separation of concerns:

1. **Application Shell & Telemetry Engine (`index.html` / `graph_lord_v11.html`)**
   * Self-contained HTML5 + Vanilla ES2022 JavaScript + Tailwind CSS (via CDN) + HTML5 2D Canvas + Web Audio API synthesizer.
   * Implements all coordinate transforms (`symlog` temporal scaling, focal warping, spatial bands `-03` to `13`), 3D perspective rotation (`X/Y/Z` personal-timeline braid), centripetal Catmull-Rom spline interpolation, interactive HUD controls, and procedural telemetry sonification.
   * Includes the built-in default **Mode 5 (1983 Steel-Grey Console)** CSS variables and greeblie strip so the app renders immediately even when opened offline via `file://`.
2. **External Chamelionic Theme Stylesheet (`allthemes.css` / `themes/allthemes.css`)**
   * Overrides `:root` CSS custom properties and activates era-specific TARDIS console skins (`theme-1963` through `theme-2023-15th`), custom typography, borders, and inline console greeblie strips.
   * Loaded automatically via `<link id="externalThemesLink" rel="stylesheet" href="./allthemes.css">` and/or `fetch()` when served over HTTP(S), or manually via **Debug (`🐞`) $\rightarrow$ `🎨 LOAD CSS`**.
3. **Per-Doctor & Spin-Off Telemetry Datasets (`data/doctor_01.json` – `data/doctor_15.json` & `data/spinoffs.json`)**
   * Modular JSON files storing chronological waypoint arrays (`beats`) and secondary companion/variant worldlines (`companionBranches`).
   * Auto-fetched from `./data/` (`doctor_01.json` through `doctor_15.json` plus `spinoffs.json`) when hosted on a web server, or batch-loaded via **Debug (`🐞`) $\rightarrow$ `📂 LOAD JSON`** (supports multi-file selection).
4. **Archive Bundler (`build_graph_lord_archive.py`)**
   * Python 3 CLI utility that scans a directory of exported `.html`, `.css`, `.json`, `.md`, and `.csv` files, strips Markdown fences/escapes, normalizes filenames, detects both Doctor datasets (`1..15`) and the Spin-Offs dataset (`spinoffs.json`), and packages a clean deployable `graph_lord_bundle.zip`.

### Directory Layout (Deployable Build)

```text
graph_lord/
├── index.html                  # Built from graph_lord_v11.html
├── allthemes.css               # External TARDIS console skins (Modes 1–15)
├── build_graph_lord_archive.py # Automated ZIP bundler & Markdown-to-JSON cleaner
├── data/
│   ├── manifest.json           # Dataset index (doctor_01.json..doctor_15.json + spinoffs.json)
│   ├── doctor_01.json          # 1st Doctor (Pre-1963 to The Tenth Planet)
│   ├── doctor_02.json          # 2nd Doctor (Power of the Daleks to Season 6B)
│   ├── doctor_03.json          # 3rd Doctor (Spearhead to Planet of the Spiders)
│   ├── doctor_04.json          # 4th Doctor (Robot to Logopolis)
│   ├── doctor_05.json          # 5th Doctor (Castrovalva to Caves of Androzani)
│   ├── doctor_06.json          # 6th Doctor (Twin Dilemma to Time and the Rani)
│   ├── doctor_07.json          # 7th Doctor (Time and the Rani to TV Movie)
│   ├── doctor_08.json          # 8th Doctor (TV Movie, EDA Branch, Dark Eyes, Karn)
│   ├── doctor_09.json          # War Doctor & 9th Doctor (Time War to Parting of the Ways)
│   ├── doctor_10.json          # 10th Doctor & Meta-Crisis Variant (2005–2010)
│   ├── doctor_11.json          # 11th Doctor (The Eleventh Hour to Trenzalore)
│   ├── doctor_12.json          # 12th Doctor (Deep Breath to Twice Upon a Time)
│   ├── doctor_13.json          # 13th Doctor & Fugitive Doctor (Circuit Breaker + S11–13)
│   ├── doctor_14.json          # 14th Doctor & Post-Bi-Generation Variant (2022–2024)
│   ├── doctor_15.json          # 15th Doctor (The Giggle to The Reality War)
│   └── spinoffs.json           # Doctorless Spin-Offs (K9 & Co, SJA, Harry Sullivan, Aus K9)
├── tools/                      # build_doctor_01.py, new_bundle.py; app tests are in tests/ (test_graph.py, 6.5, 6.6)
└── docs/                       # Reference CSVs & catalogs (comics, prose, games, audios)
```

---

## 2. Visual Design System & Chamelionic Console Themes

### 2.1 Layout & Viewport Structure
* **Responsive Full-Viewport Shell:** On desktop (`lg:h-screen lg:overflow-hidden`), the UI locks to `100vh` with zero outer page scroll, divided into:
  1. **Top Console Header (`<header class="console-facia">`):**
     * **Row 1** holds the title, status LED, debug button, two-line last-control display, Doctor selector and theme drum. A successful JSON, CSS or portrait load closes the drawer. Click the bug again to reopen it.
     * **Row 2 (collapsible)** holds the media and variant switches, Temporal orbit, Max Focus dial, crew filters and search. Drag the dial vertically or use the wheel to boost Time, Space and Z focus. Double-click to reset the dial.
     * **Playback deck** includes stepping, playback, Zoom, trace, fade, 3D, colour, curves, sound, labels, the SPEED lever and line width. With 3D active, press and drag the circular pad diagonally to tilt and turn together. Hold Shift while dragging to roll instead of turning. Distance from the centre controls speed. Release or reset to stop.
  2. **Main Workspace (`<main class="grid-cols-1 xl:grid-cols-12">`):**
     * **Left 9 Columns (`#chartSection`):**
       * **Left rail** stacks Space Focus above Magnify. Magnify keeps scanlines on the screen and moves the glow with the camera.
       * **Central CRT / Flat-Panel Display Well (`.crt-housing > .crt-screen`):** HTML5 `<canvas id="telemetryCanvas">`, subtle scanline overlay (`.crt-scanlines`), Coral sticky-note overlay (`.coral-sticky-note`, visible only in `.theme-2005-9th`), floating hover tooltip (`#hoverTooltip`), and contextual **3D Braid D-Pad Navigator (`#threeDPopupPanel`)** when `🎲` is active.
       * **Bottom rail** pairs Time Focus with an independent Z lever. Adjusting Z enables 3D. The lower-left Reset button restores the full time range, neutral focus and camera angles and stops rotation.
     * **Right 3 Columns (`#telemetrySidebar`):**
       * **Telemetry Inspector:** Beat stepper (`◀ BEAT XX / YY ▶`), Incarnation badge, Era tag, clickable Story Title (highlights all beats sharing the same base story title), Location, Temporal X-Axis, Spatial Y-Index, Category/Transit badge, interactive **Clickable Active Crew pills**, Event callout, Cartographer's Log note, and **Jump-to-Story Dropdown**.

### 2.2 CSS Custom Properties & Theme Drum Architecture
The vertical drum picker (`#themeDrumPicker`) cycles through 11 entries (`CONSOLE_DRUM_ITEMS`). Every console skin overrides the root design tokens on `<body>`, updates `#statusLed` color/glow, restyles the drum barrel (`styleDrumForTheme(mode)`), and toggles the matching `.era-strip` container in Row 3:

| Drum | `mode` Key | Body Class | Era Aesthetic | `--chassis-bg` | `--panel-bg` | `--seam-accent` | `--crt-bg` | Active `.era-strip` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`1`** | `"1963"` | `.theme-1963` | 1st Dr White-Cream & Brass | `#d6d3cb` | `#f5f3ed` | `#b45309` | `#080c10` | `.strip-1960s` |
| **`3`** | `"1970"` | `.theme-1970` | 3rd Dr Mint-Sage UNIT Exile | `#1e3a3a` | `#a7f3d0` | `#2563eb` | `#041014` | `.strip-1960s` |
| **`4`** | `"1975"` | `.theme-1975` | 4th Dr Brushed Aluminium | `#475569` | `#cbd5e1` | `#dc2626` | `#06090e` | `.strip-1975` |
| **`42`** | `"1976-wood"` | `.theme-1976-wood` | 4th Dr Wooden Secondary Room | `#29170b` | `#5c3a21` | `#d4af37` | `#0c0805` | `.strip-wood` |
| **`5`** | `"1983"` | *(Default — no class)* | 5th Dr 1983 Steel-Grey | `#3b3e42` | `#8c9096` | `#dc2626` | `#05080c` | `.strip-1983` |
| **`8`** | `"1996-8th"` | `.theme-1996-8th` | 8th Dr Gothic-Steampunk | `#1c140d` | `#4a3520` | `#eab308` | `#070a0f` | `.strip-8th` |
| **`9`** | `"2005-9th"` | `.theme-2005-9th` | 9th/10th Dr Coral & Eggshell | `#3f3226` | `#8c735b` | `#2dd4bf` | `#060d0d` | `.strip-9th` |
| **`11`** | `"2010-11th"` | `.theme-2010-11th` | 11th Dr Copper-Coral | `#2b1408` | `#7c2d12` | `#fb923c` | `#08060c` | `.strip-11th` |
| **`12`** | `"2014-12th"` | `.theme-2014-12th` | 12th Dr Pewter Hexagonal | `#0f172a` | `#334155` | `#38bdf8` | `#030712` | `.strip-12th` |
| **`13`** | `"2018-13th"` | `.theme-2018-13th` | 13th Dr Amber & Pipework | `#120d08` | `#292018` | `#f59e0b` | `#060508` | `.strip-13th` |
| **`15`** | `"2023-15th"` | `.theme-2023-15th` | 15th Dr Clean White & Orange | `#cbd5e1` | `#f8fafc` | `#f97316` | `#090d16` | `.strip-15th` |

### 2.3 Detailed Console Theme & Greeblie Strip Specifications

Each theme's `.era-strip` sits inside `<div class="flex-1 min-w-[260px] flex items-stretch">` on the right side of Row 3 and dynamically reflects live telemetry state (`updateInspector(beat)`):

1. **Mode `5` (`"1983"`, Default Built-in) — `.strip-1983`**
   * **Aesthetic:** Brushed 1980s steel-grey console (`#8c9096` panels, `#dc2626` red seam borders, `#05080c` CRT).
   * **Greeblies:**
     * **Dual 8-Segment LED Counters (`.led-8seg`):** Red (`40`) and amber (`21`) Type-40 diagnostic digits on `#140507` recessed housings.
     * **Animated Hex-Rotor Crystal Badge:** Inline SVG hexagon (`stroke="#38bdf8"`, white core) using `@keyframes rotorPulse` (`.hex-crystal-pulse`, 3.2s bobbing loop) labeled `HEX-ROTOR • TYPE-40 MK.III`.
     * **4 Interactive Square Keycaps (`.keycap-sq`):** Red, sky-blue, lime-green, and slate tactile micro-switches (`onclick="this.classList.toggle('opacity-40')"`).
     * **Live Telemetry Readout (`#readout1983`):** Displays `{beat.yearLabel} • BAND {beat.y.toFixed(3)}`.

2. **Modes `1` (`"1963"`, `.theme-1963`) & `3` (`"1970"`, `.theme-1970`) — `.strip-1960s`**
   * **Aesthetic:**
     * `theme-1963`: Warm cream/white Formica panels (`#f5f3ed`), brass/amber trim (`#b45309`), and `'Courier Prime'` monospace canvas labels.
     * `theme-1970`: Mint-sage UNIT laboratory panels (`#a7f3d0`) over deep teal chassis (`#1e3a3a`) with cobalt blue trim (`#2563eb`).
   * **Greeblies:**
     * **4 Semi-Circular Analogue Galvanometers (`.galvo-dial`):**
       1. *Temporal Flux* (`#needleTime` + `#galvoTimeReadout`): Needle dynamically sweeps `-58°` to `+58°` proportional to `symlogTransform(beat.year) / 9.5`.
       2. *Spatial Band* (`#needleSpace` + `#galvoSpaceReadout`): Needle dynamically sweeps `-55°` to `+55°` proportional to `(beat.y + 4) / 18.2`.
       3. *Artron Drift* (`#needleArtron` + `#galvoArtronReadout`): Fixed `+24°` blue needle reading `+0.42 EV`.
       4. *Helmic Ratio* (`#needleHelmic`, visible at `2xl:`): Fixed `-18°` emerald needle reading `LOCKED`.
     * **Inline SVG Schematic Diagram (visible at `2xl:`):** Resistor, node circle, and capacitor schematic trace (`stroke="currentColor"`).
     * **3 Dome Indicator Lamps:** Amber (`.dome-lamp`), red (`.dome-lamp-red`), and green (`.dome-lamp-green`) pilot beacons.
     * **Circuit Label (`#analogueCircuitLabel`):** `MK.I DEMATERIALISATION`.

3. **Mode `4` (`"1975"`, `.theme-1975`) — `.strip-1975`**
   * **Aesthetic:** Brushed aluminium facia (`.alu-plate`, `#cbd5e1`), slate chassis (`#475569`), crimson accents (`#dc2626`).
   * **Greeblies:**
     * **K9 Mark I–V Status Module:** Vertical tartan collar strip (`.k9-collar`), dual glowing red eye-visor LEDs, 4×2 multi-color button matrix (red, amber, emerald, sky), and two-line readout (`K9 MK.I–V` / `AFFIRMATIVE`).
     * **Dual Time-Lord Orbs (`.tl-orb`) & Telemetry Bay:** Flanking circular Time-Lord medallions around a dark CRT sub-readout (`#bakerTimeReadout` in amber, `#bakerSpaceReadout` in rose).
     * **Vertical Indicator Bar (`2xl:`):** 4 vertical glowing neon bars (rose, amber, rose, sky) + `TYPE-40 MK.II • HELMIC DOME` label.

4. **Mode `42` (`"1976-wood"`, `.theme-1976-wood`) — `.strip-wood`**
   * **Aesthetic:** Season 14 Wooden Secondary Control Room — rich mahogany/walnut panels (`#5c3a21`), deep espresso chassis (`#29170b`), antique gold trim (`#d4af37`).
   * **Greeblies:**
     * **24 Multi-Colour Jewel Pushbuttons (`.wood-btn`):** Four 6-button banks in amber, emerald, red, and blue.
     * **6 Vintage Typewriter Keys (`.wood-typewriter-key`):** 3×2 grid of circular brass-rimmed typewriter keys.
     * **Rassilon / Gallifreyan Astrolabe SVG Medallion:** 4-quadrant red/blue/yellow/purple circular dial with central pink triangle, paired with `#woodTimeReadout` & `#woodSpaceReadout`.
     * **Brass Handrail Accent (`.brass-rail-bar`, `2xl:`):** Horizontal polished brass rail + `SECONDARY CONTROL ROOM` badge.

5. **Mode `8` (`"1996-8th"`, `.theme-1996-8th`) — `.strip-8th`**
   * **Aesthetic:** 1996 TV Movie Gothic-Steampunk console — warm bronze/leather panels (`#4a3520`), dark mahogany chassis (`#1c140d`), gold trim (`#eab308`), and `'Cinzel'` serif canvas typography.
   * **Greeblies:**
     * **Brass Steampunk Controls:** Two circular brass pressure dials (`.steampunk-dial`), two clickable rotary brass knobs (`.steampunk-knob`, rotate to `90°`/`140°` on click), and two clickable throw levers (`.steampunk-lever`, toggle `rotate-180` on click).
     * **Header & Readout (`#readout8th`):** `CLOISTER CONTROL ROOM • EYE OF HARMONY` + live `{yearLabel} • BAND {y}`.

6. **Mode `9` (`"2005-9th"`, `.theme-2005-9th`) — `.strip-9th` + `.coral-sticky-note`**
   * **Aesthetic:** 2005–2010 Coral & Cracked Eggshell console — warm taupe-stone panels (`#8c735b`), dark umber chassis (`#3f3226`), glowing teal rift accents (`#2dd4bf`).
   * **Greeblies:**
     * **Hexagonal Gallifreyan Rift Emblem SVG:** Teal hexagonal wireframe containing nested orbital circles and spiral rift dots.
     * **3 Interactive Coral Console Controls:**
       * `HANDBRAKE` button (`onclick="this.classList.toggle('bg-teal-900')"`).
       * `🔔 BELL` brass service bell (`onclick="this.classList.toggle('scale-105')"`).
       * `⌨ CARRIAGE` typewriter carriage return (`onclick="this.classList.toggle('translate-x-1')"`).
     * **CRT Corner Sticky Note (`.coral-sticky-note`):** Hidden in all other modes; appears pinned to the top-right corner of `.crt-housing` (`rotate-2`, `bg-amber-200/90`) with a hand-drawn Gallifreyan doodle SVG.
     * **Readout (`#readout9th`):** Live telemetry + `TYPE-40 • RIFT RELAY`.

7. **Mode `11` (`"2010-11th"`, `.theme-2010-11th`) — `.strip-11th`**
   * **Aesthetic:** 2010–2012 Copper-Coral console — burnt sienna/copper panels (`#7c2d12`), deep rust chassis (`#2b1408`), luminous orange trim (`#fb923c`).
   * **Greeblies:**
     * **Copper Induction Coil Bar (`.copper-coil-bar`):** Ribbed glowing copper coil element.
     * **3 Interactive Eccentric Controls:**
       * `📯 GRAMOPHONE` horn switch (`onclick="this.classList.toggle('bg-orange-900')"`).
       * `⌨ TYPEWRITER` brass keybank (`onclick="this.classList.toggle('scale-105')"`).
       * `⚡ ZIG-ZAG ROTOR` emerald plasma switch (`onclick="this.classList.toggle('bg-emerald-900')"`).
     * **Readout (`#readout11th`):** Live telemetry + `INDUCTION COILS`.

8. **Mode `12` (`"2014-12th"`, `.theme-2014-12th`) — `.strip-12th`**
   * **Aesthetic:** 2014–2017 Pewter Hexagonal console — cool slate-pewter panels (`#334155`), midnight-navy chassis (`#0f172a`), electric sky-blue trim (`#38bdf8`).
   * **Greeblies:**
     * Glowing amber status node (`#f59e0b`), `GALLIFREYAN CALCULUS` label, and live amber readout (`#readout12th`).

9. **Mode `13` (`"2018-13th"`, `.theme-2018-13th`) — `.strip-13th`**
   * **Aesthetic:** 2018–2022 Crystalline Amber & Pipework console — dark bronze-obsidian panels (`#292018`), deep soot chassis (`#120d08`), glowing amber trim (`#f59e0b`).
   * **Greeblies:**
     * **Dual Amber Facet Tiles (`.amber-facet-tile`):** Glowing orange-gold crystal facets.
     * **Neon Blue Plasma Tube (`.neon-blue-tube`):** Horizontal cyan-blue discharge bar.
     * **Manifold Pipework Cluster:** Bronze pipe segment (`.pipe-bronze`), corrugated conduit (`.tube-corrugated`), circular **Manifold Pressure Gauge** (red needle at `45°`), and an interactive **SVG Valve Wheel** (`onclick="this.style.transform = this.style.transform ? '' : 'rotate(135deg)'"`).
     * **Readout (`#readout13th`):** `MANIFOLD PIPEWORK` + live amber telemetry.

10. **Mode `15` (`"2023-15th"`, `.theme-2023-15th`) — `.strip-15th`**
    * **Aesthetic:** 2023+ Clean White & Orange console — bright white panels (`#f8fafc`), cool silver chassis (`#cbd5e1`), vibrant orange accents (`#f97316`), and orange trajectory lines on the canvas when Rainbow mode is off.
    * **Greeblies:**
      * **Hex-Key & Toggle Bank:** Two clickable cyan hexagonal keys (`.hex-cyan-key`), clickable red selector dial, and two vertical toggle levers (amber & sky-blue, `rotate-180` on click).
      * **Interactive Espresso Machine Button:** Toggles label between `☕ ESPRESSO READY` and `☕ BREWING...` on click.
      * **Interactive Web Audio Jukebox (`#btnJukebox15th`):** Features an animated jukebox arch icon (`#jukeboxArchIcon`, `.jukebox-arch`) and status label (`#jukeboxLabel`: `🎵 JUKEBOX: STANDBY` $\leftrightarrow$ `🎵 JUKEBOX: SPINNING`) that starts/stops the `jukeboxAudio` Web Audio synthesizer loop.
      * **Readout (`#readout15th`):** Live orange telemetry readout.

### 2.3.1 Legacy Visual Notes (superseded by v11 unless The Dude rules otherwise)
These details come from the older style guides. They are kept for traceability and do not override the colours and specifications in 2.2 and 2.3. They are not reintroduced as separate palettes.
* **Console drum:** it can be dragged, scrolled with the mouse wheel or stepped with the Up and Down arrow keys.
* **Mode 1:** emerald-tinted telemetry with scanlines off. **Modes 9 and 12:** flat-panel bezel with scanlines off. **Mode 9:** coral and cracked-eggshell patina with a greenish-teal interior backlight, and a handbrake, brass bell and typewriter carriage. **Mode 8:** chunky serif fallback (`Cinzel`, `Rockwell`, `Georgia`) over dark wood and gold trim. **Mode 42:** wood-grain texture. **Mode 15:** subtle roundel backdrop and copper under-trim.
* **Older UI details to confirm:** the alternate stylesheet name `graph_lord_themes.css`, the live band (`B`) readout on the left rail, and the `±1 DECADE` focus label.

### 2.4 Tactile Button State Machine (`.phys-btn`)
Media category buttons (`📺` through `📜`) and the Variant toggle (`⑂`) cycle through a 3-state physical switch model on each click:
1. **`state-on` (Default):** Normal steel keycap; category is plotted normally.
2. **`state-highlight` (Amber Illuminated):** Glowing amber/gold cap; matching beats are drawn at full opacity/enlarged halos while all non-highlighted categories dim to `0.16`–`0.18` alpha.
3. **`state-off` (Depressed Dark):** Recessed dark cap (`opacity: 0.45`); beats in this category are filtered out of the active plot entirely.

### 2.4.1 Emoji toggles (The Dude, 16 Dec 2026)

Most toggles are single emoji buttons, not text. The emoji names the control and its state is shown by how the emoji is drawn, so a control never needs a text label on the console:

* **Resting state** is the emoji as it is (the default or middle state).
* **Illuminated** (`.tog-lit`: full opacity with a warm glow) is the "more" or "on" end: for example all labels, or a thick line.
* **Faded** (`.tog-dim`: reduced opacity and desaturated) is the "less" or "off" end: for example no labels, or a thin line.
* A two-state toggle uses resting and illuminated, or illuminated and faded. A three-state toggle uses all three (the middle one is the default).
* The button keeps a text `title` and `aria-label` that name the control and its state, because emoji alone is not accessible. The last-control readout in the control panel header shows the same words.
* Current uses: Labels (`🏷️`: auto resting, all lit, none faded; auto shows key labels at rest and more once the view is magnified) and Line width (`✏️`: thin faded, medium resting, thick lit). New toggles follow this convention.

### 2.5 Multi-Variant Incarnation Cycle Buttons
Four Doctor buttons in Row 1 cycle through sub-filters on repeated clicks while active:
* **`9` (9th Doctor):** `canon` (Eccleston) $\rightarrow$ `all` (Eccleston + Shalka) $\rightarrow$ `shalka` (Richard E. Grant).
* **`10` (10th Doctor):** `canon` (Tennant) $\rightarrow$ `all` (Tennant + Meta-Crisis) $\rightarrow$ `metacrisis` (Pete's World variant).
* **`13` (13th Doctor):** `canon` (Whittaker) $\rightarrow$ `all` (Whittaker + Fugitive) $\rightarrow$ `fugitive` (Jo Martin).
* **`14` (14th Doctor):** `canon` (Pre-Bi-Gen) $\rightarrow$ `all` (Pre + Post-Bi-Gen) $\rightarrow$ `postbigen` (Retired Noble household variant).

### 2.6 Crew Filtering & Navigation
* **Crew filter:** selecting a companion in the `CREW:` dropdown, or clicking their name in Active Crew, filters the plotted beats to that companion's timeline. Clicking again clears the filter. Clicking the story title highlights every beat from that story.
* **Branch nodes:** active companion worldline branches draw clickable nodes along their path, including branch endpoints such as Jamie's return to 18th-century Scotland after *The War Games*. Clicking a node loads its telemetry.
* **Beat navigation** updates the spatial and temporal focus points when following a beat. The selected beat shows its incoming and outgoing travel arrows.

---

## 3. Space-Time Coordinate Mathematics & Rendering Engine

### 3.1 Temporal X-Axis (`symlogTransform` + Focal Warp)
Because *Doctor Who* spans from **15 Billion BCE** (`-15,000,000,000`) to **100 Trillion CE** (`100,000,000,000,000`) while clustering densely around the 20th–21st centuries, linear time scaling would crush 1963–2026 into a single pixel. Graph Lord solves this with a **symmetric logarithmic transform anchored to `ANCHOR_YEAR = 1963.896` (Nov 23, 1963)** with linear threshold `LIN_THRESH = 50`:

$$\text{symlog}(y) = \text{sign}(y - 1963.896) \cdot \log_{10}\!\left(1 + \frac{|y - 1963.896|}{50}\right)$$

* **Temporal orbit** changes the graph’s time axis without editing beats. Start with the full timeline. Press the button to cycle through the following ranges in order. The readout names the selection and the tooltip gives its bounds.
  * Modern (1950–2050 CE), Present (2000–2030 CE), Classic (1960–1990 CE)
  * Humanian era (2000 BCE to 4000 CE), Humanian past (1000 BCE to 1950 CE), Humanian future (2050–5000 CE)
  * Rassilonian era (1,000,000 BCE to 8000 CE)
  * The next press returns to Modern. Reset restores the full timeline.
* **Hyperbolic Focal Lens (`applyFocalWarp`):**
  Around any normalized anchor $a \in (0, 1)$ and magnification factor $k \ge 1$ (`getTimeFocusK()`), normalized coordinates $u \in [0, 1]$ on either side of $a$ are warped via:
  $$f(u) = \frac{k \cdot u}{1 + (k - 1) \cdot u}$$
  This expands local decades around `timeAnchorYear` smoothly without clipping distant cosmic endpoints off-screen.
In addition, for the sake of balance, we consider **18 Billion CE** (`18,000,000,000`) to be the "end of the universe" and the few stories set beyond this time have their dates reduced.

* Gallifrey time - Time on gallifrey is assumed to be roughly concurrent with the Doctors age. If we assume the Doctor is roughly 400 years old during the first story, set in 1963, it's 1963 on Gallifrey. When he visits Gallifrey during The Deadly assassin, he's approximately 700 years old, so it's 300 years on Gallifrey, the year 2263. This is slightly disrupted at the end of Day of the Doctor, when Gallifrey is moved to the time of the end of the universe.

* If there's nothing in a story to indicate a time period, consider the possibility that the Doctor has only travelled in space since the previous story and not in time.
* **Dating Priority:**
  * Preserve an existing plotting value unless better evidence exists.
  * Order of preference, strongest first: stated or story-internal date; dated external evidence; relative anchors to neighbouring stories (3.2.2, section 6); interpolation; and last of all a chained year (`year-chained`).
  * Interpolation is the lowest-priority dating method before chaining. The cap of about 2000 years is a maximum working adjustment, not evidence of the year. Flag interpolated years (`year-interpolated`) and placeholders (`year-placeholder`).
  * Using a neighbouring story's year (`year-chained`) is allowed, but it is the absolute lowest priority: only when there is no other dating evidence. A chained year is a plotting fallback, not evidence. It never establishes a date for another row, so chains are never built on chains.
  * Do not invent a date. If the evidence is only a proxy, say so in `note` or `sourceNote`.
  * See 8.5 for stories with little dating evidence, and 7.3 for UNIT dating.
* **Gallifrey Conventions:** `1963.0` is the First Doctor's departure convention. After that, Gallifrey time follows the Doctor's age, as above.

### 3.2 Spatial Y-Axis (`SPATIAL_BANDS`: `-03` to `13`)
Space is stratified into **17 semantic bands** (`MIN_SPACE_Y = -4.0`, `MAX_SPACE_Y = 14.2`):

| Band | Label | Domain Meaning |
| :--- | :--- | :--- |
| **`-03`** | `Vortex & Dimensions` | Time Vortex, TARDIS interior, Land of Fiction, Anti-Matter Universe, Dark Times, Medusa Cascade |
| **`-02`** | `Pocket Universes` | E-Space, Bubble Universe, Confession Dial, Doll's House, Solitract |
| **`-01`** | `Parallel Earths` | Inferno Earth, Pete's World, Year That Never Was, *Turn Left*, *73 Yards*, *Wish World*, *Unbound* |
| **`00`** | `Totter's Lane` | 76 Totter's Lane & Coal Hill School, Shoreditch (Series Origin Coordinate `0.000`) |
| **`01`** | `Greater London` | Westminster, Powell Estate, Tower of London / UNIT Black Archive, Heathrow, Ealing |
| **`02`** | `Home Counties` | UNIT HQ (Kent/Surrey), Brendon School, Pease Pottage, Colchester, ATMOS Factory |
| **`03`** | `England` | Leadworth, Sheffield, Bristol, Liverpool, Manchester, York, Cornwall, Stonehenge, Stockbridge |
| **`04`** | `United Kingdom / British isles` | Scotland (Loch Ness, Aberdeen, Culloden) Wales (Cardiff Rift, Llanfairfach, Cwmtaff) Ireland (Belfast, Dublin, Derry) |
| **`05`** | `Europe` | Paris, Versailles, Rome, Pompeii, Venice, Berlin, Seville, Amsterdam, Vienna |
| **`06`** | `Earth (Global)` | North/South America, Africa, Asia, Australia, Antarctica, Oceans, Prehistoric Earth |
| **`07`** | `Earth Orbit` | Space Station Nerva, Satellite Five / Game Station, Starship Titanic, Orbital Fleets |
| **`08`** | `The Moon` | Gravitron Base, T-Mat Lunar Base, Royal Hope Hospital (Judoon), Apollo 11, 2049 Egg |
| **`09`** | `Inner Solar Sys` | Mars (Bowie Base One, Pyramids, Ice Warriors), Venus, Mercury |
| **`10`** | `Outer Solar Sys` | Titan, Saturn's Rings, Pluto, Neptune Orbit, Space Station W3 |
| **`11`** | `Human Empire` | Starship UK, New Earth, Trenzalore, Demon's Run, Stormcage, Maldovarium, Colony Ships, Deep Space |
| **`12`** | `Alien Worlds` | Skaro, Telos, Peladon, Karn, Mondas, Androzani, Midnight, Vortis, Marinus |
| **`13`** | `Gallifrey` | The Capitol, Panopticon, Matrix, Eye of Harmony, Arcadia, Death Zone, Shada, Lungbarrow |

* **Spatial focus** uses `applyFocalWarp` around `spaceFocalBand` so all bands remain visible in context.

### 3.2.1 Placement within a spatial band

`y` is the band number plus a fraction. The band, `floor(y)`, says what kind of place it is. The fraction says where in that band.

**Basic rule:** the fraction is the distance from the previous band. A low fraction is close to the previous band and a high one is far from it. Beats in the same place share a `y`. Beats in different places get different values.

#### Bands from Earth outwards

| Band | What it covers | How to place within it |
|---|---|---|
| 00 | Totter's Lane / Shoreditch | Totter's Lane itself is lowest (about 0.1; the exact series origin `0.000` in 3.2 is the coordinate origin, not a story location). The wider Shoreditch area, such as Coal Hill School and the Globe, is about 0.3-0.6. |
| 01 | Greater London | Low values near Shoreditch and the City (about 1.05-1.3). Central London is about 1.4. Outer London, such as Wimbledon, is about 1.8. |
| 02 | Home Counties | Low values near London, higher values towards the coast, such as Sussex at about 2.6-2.7. |
| 03 | England | Southern and central England is low. Northern England is high. |
| 04 | UK and the British Isles (including Ireland and the Isle of Man) | The nearest parts to England, such as Wales, are low (about 4.3). The Isle of Man and Ireland sit in the middle to upper range. The far north and the Scottish isles are highest (about 4.7-4.8). |
| 05 | Europe | The nearest to the UK, such as Normandy, is lowest (5.1). Germany is about 5.4. The furthest from the UK, northern Russia, is about 5.9. |
| 06 | Earth (global) | The Near East and North Africa are low. The Pacific and Antarctica are high (Antarctica is about 6.9). |
| 07 | Earth orbit | Fraction by distance from Earth. |
| 08 | The Moon | Fraction by distance from Earth. |
| 09 | Inner solar system | By distance from Earth. Mars is about 9.4, the Sun 9.7, and the asteroid belt 9.9, as far as you can get while still in this band. |
| 10 | Outer solar system | Jupiter is the first planet in this band, so 10.1. Further bodies climb towards 10.9. |

At sea, place the beat by geography. A shipwrecked Armada galleon off Ireland or Scotland is about 5.1-5.15, just above Normandy.

#### Bands with no real distance

- **11 Human Empire and 12 Alien Worlds:** each location gets its own value, so different places don't pile up at one point. Anywhere the story marks as remote (for example "remote frontier planet", "edge of the sector" or "unmapped") gets 0.85 or higher. Everything else stays below 0.85.
- **13 Gallifrey:** the lowest point, 13.01, is the Panopticon in the Capital. Values climb with distance from the Capital. Time Lord stations off the planet are higher.

#### Bands below zero

- **-02 Pocket universes:** each pocket universe has its own base value. If the Doctor visits several places inside one, those places get values very close together, within about +/-0.02 of the base.
- **-03 Vortex and other dimensions:**
  - Each Doctor has a personal spot in the vortex, for beats where the TARDIS is in the vortex. The First Doctor is -2.11, the Second -2.12, and so on.
  - Every named dimension is a distinct place with its own value, different from any Doctor's vortex spot. Examples are the Toymaker's realm and the Land of Fiction.

#### If a story is vague

- If the source names only a country or region, use the middle of that region's range.
- If it names nothing, use the middle of the band (x.5).
- If the source names a fictional place and a region (for example "in the north of England"), place it at the matching end of that band's range: northern England is high in band 3, about 3.8. This is an approximate, inferred graph `y`, not a geographic coordinate. Keep the named fictional place and the regional evidence, and follow the distinct-place and stacking rules above. Never invent latitude and longitude or exact precision (The Dude, 12 Dec 2026).

#### Note

The fractions are judgement calls, not measurements. In bands 11-12, apart from the "remote" rule, values are spread out only to avoid overlap.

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

### 3.3 3D Personal-Timeline Braid (`project3DPoint`)
When **`🎲` (`state.threeDMode`)** is active:
* Each beat's sequential index $i \in [0, N-1]$ along the Doctor's personal life is mapped to a depth axis $z \in [-160, +160]$ (also supporting focal warping via `⇄ X: TIME / 🧬 Z: PERS`).
* Points $(x, y, z)$ undergo Euler rotations around `X`, `Y`, and `Z` around the plot center $(c_x, c_y)$ followed by perspective projection (`fov = 620`).
* **3D Braid Nav D-Pad (`#threeDPopupPanel`):** Allows stepping rotation angles in $10^\circ$ ($\pi/18$) increments (`▲`/`▼` X-axis, `◀`/`▶` Y-axis, `↗`/`↙` Z-axis) or toggling continuous auto-spin via the central red button.

### 3.4 Trajectory Routing & Centripetal Catmull-Rom Splines
* **Trajectory Routing:** Sequential beats within the same `series`/`doctor` connect chronologically. Beats sharing a `branchId` (e.g., `"14th-post-bigen"`, `"8th-eda"`, `"73yards"`, `"wishworld"`) fork cleanly from `branchFromId` (or `lastMainPt`) and link along their own dashed branch line without polluting the main timeline spine.
* **Catmull-Rom Splines (`〰️`):** When enabled, each segment $(p_1, p_2)$ looks up its neighboring waypoints $(p_0, p_1, p_2, p_3)$ and evaluates a **centripetal Catmull-Rom spline ($\alpha = 0.5$)** over 16 sub-steps (`evalCentripetalCatmullRom`), preventing self-intersecting cusps on sharp space-time jumps.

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

## 4. Telemetry Sonification & Audio Engine

All audio is synthesized in real time via the **Web Audio API** (`jukeboxAudio` and `telemetrySynth`) with zero external `.mp3`/`.wav` dependencies:

1. **Spatial Pitch Scale (`🎼` `soniPitch`):**
   * Maps Spatial Bands `-03` through `13` onto a 17-note **C-Lydian / Mixolydian scale** (`130.81 Hz` C3 up to `783.99 Hz` G5) plus micro-detuning (`±1.5%`) for fractional band coordinates (`y`).
   * In **Pulse Trace (`✨`) + Spline (`〰️`)** mode, `updateContinuousGlide()` runs a continuous portamento oscillator that tracks the exact interpolated `y` coordinate along the spline curve like a Radiophonic theremin.
2. **Category & Era Synth Timbre (`🎵` `soniTimbre`):**
   * Selects oscillator waveform and low-pass filter cutoff by media category (`tv` $\rightarrow$ sawtooth, `novel` $\rightarrow$ sine, `audio` $\rightarrow$ triangle, `comic`/`game` $\rightarrow$ square, `untelevised` $\rightarrow$ soft filtered sine) and modulates envelope/brightness by active TARDIS console theme.
3. **Crew Chords & Event Swells (`🎶` `soniHarmony`):**
   * `Solo` $\rightarrow$ unison root (`[1.0]`); 2 crew $\rightarrow$ power fifth (`[1.0, 1.498]`); 3+ crew $\rightarrow$ major triad (`[1.0, 1.25, 1.498]`); Regeneration (`regen`) or character death (`†`) $\rightarrow$ 4-voice octave swell (`[0.5, 1.0, 1.498, 2.0]`) with extended decay.
4. **15th Doctor Jukebox (`🎵 JUKEBOX`):**
   * Procedural 8-step bassline + theremin-style triangle lead loop available on the 15th Doctor console strip (`jukeboxAudio`).

---

## 5. Data Schema & Editorial Rules for Maintainers

### 5.1 JSON File Structure (`data/doctor_XX.json` & `data/spinoffs.json`)

The example below shows the current stored schema, which still uses the legacy `companions` column. The target vocabulary (`friends`, `foes`, `short`, `mini`) is described in 5.2 and 5.2.1. It is not yet in the production data files; `data/doctor_01.json` (6.5) and the app's ten category buttons already use it.

```json
{
  "doctorIndex": 7,
  "doctor": "7th Doctor",
  "eraRange": "Human-readable summary of covered eras & ranges",
  "beats": [
    {
      "id": "150a",
      "doctor": "7th Doctor",
      "era": "Classic • S24",
      "title": "Dragonfire (1. Iceworld — Planet Svartos)",
      "location": "Planet Svartos — Iceworld Trading Colony",
      "year": 3750,
      "yearLabel": "~3750 CE (Iceworld)",
      "y": 12.740,
      "transit": "vortex",
      "companions": "Melanie Bush, Ace",
      "event": "1. Meets Ace & Sabalom Glitz on Iceworld",
      "note": "First setting of Dragonfire on the dark side of Svartos.",
      "category": "tv",
      "flags": []
    }
  ],
  "companionBranches": [
    {
      "companion": "Ace",
      "color": "#38bdf8",
      "points": [
        { "year": 3750, "y": 12.740, "label": "Joins 7th Doctor on Iceworld" }
      ]
    }
  ]
}
```

### 5.2 Field Reference
* **`id`** *(string, required)*: Unique beat identifier (e.g., `"1a"`, `"150a"`, `"NOV-7-RE"`, `"COM-7-DWM01"`, `"SPIN-SJA-101"`).
* **`doctor` / `series`** *(string, required)*: Must match filter keys (`"1st Doctor"` … `"15th Doctor"`, `"War Doctor"`, `"Fugitive Doctor"`, `"Shalka Doctor"`, `"Meta-Crisis Doctor"`, `"14th Doctor (Post-Bi-Gen)"`). In `spinoffs.json`, use `"datasetType": "spinoffs"` at root and `"series"` (`"Sarah Jane Smith"`, `"Harry Sullivan"`, `"K9 (Australian Series)"`, `"Spin-Offs"`) on each beat.
* **`year`** *(number, required)*: Numeric astronomical/decimal year for X-axis plotting (negative for BCE, decimal fractions `.00`–`.99` for months/days, e.g. `1963.896` = Nov 23, 1963).
* **`yearLabel`** *(string, required)*: Human-readable date string shown in tooltips and Telemetry Inspector.
* **`y`** *(number, required)*: Spatial coordinate (`-3.9` to `13.9`), where `Math.floor(y)` maps to one of the 17 `SPATIAL_BANDS`.
* **`transit`** *(string)*: `"origin"`, `"vortex"`, `"local"`, `"space"`, `"stationary"`, `"scoop"`, `"eddy"`, or `"variant"`.
  * `"local"`: conventional travel on a planet.
  * `"space"`: travel between planets or in space (replaces the older `"ship"`).
  * `"stationary"`: the Doctor stays put.
  * `"scoop"`: any time the Doctor is transported against his will. The former `"summons"` is merged into it and retired.
  * Existing stored values (for example `"summons"` or `"ship"`) are not migrated by this guide, and the wider transit review (eddy, blank values) is deferred.
* **`category`** *(string, required)*: One of `"tv"`, `"spinoff"`, `"novel"`, `"audio"`, `"comic"`, `"stage"`, `"game"`, `"short"`, `"mini"`, `"untelevised"`. See 5.2.1 for what belongs in each.
  * Novels and novellas are `"novel"`. `"short"` is a short text story (anything shorter than a novella, including annual and anthology stories). `"mini"` is a short screen episode (5.2.1).
  * `"mini"` is a new category. The old `"mini"` flag and the stored category values in the production files are not migrated: the app now has a Short Stories and a Mini Episodes button and shows a stored `short` from those files as `mini` (6.5).
* **`flags`** *(array of strings)*: Optional modifiers: `"regen"`, `"variant"`, `"echo"`, `"novel"`, `"audio"`, `"mini"` (legacy, see `category`), and `"unit-date"` (the beat is dated by the UNIT convention in 7.3, so these beats can be found and changed later).
* **`branchId` / `branchFromId`** *(string, optional)*: Links a divergent timeline arc (e.g., `"14th-post-bigen"`, `"8th-eda"`, `"73yards"`, `"wishworld"`) into a continuous sub-trajectory rooted at `branchFromId`.
* **`friends`** *(string)*: Every character from `cast_list.csv` whose fixed side is friend (companions, allies, UNIT, K9) who is physically with that Doctor in that beat (see 3.5, section 4). It is not the story's whole cast.
* **`foes`** *(string)*: Every character from `cast_list.csv` whose fixed side is foe (villains, adversaries) who is physically with that Doctor in that beat. The Master is always a foe. Side is a fixed property of the character, not of their behaviour in one story (see 3.5, section 4).
  * `Solo` is used in `friends` only with positive evidence that the Doctor is alone, and never when a foe is physically present. Blank means unknown, not confirmed absence.
  * Do not copy a cast list from one story or Doctor to another without evidence from that story. Within one story, carry the cast across its beats as set out in 3.5 section 4.
  * Individual characters are tracked individually, not as pair or group labels: Ian Chesterton and Barbara Wright, Ben Jackson and Polly Wright, K9 Marks I to IV, and Madame Vastra, Jenny Flint and Strax each have their own entry, so solo or partial appearances can be recorded.
  * `companions` is the legacy single column. It stays in the stored data and the app. The production files have not been migrated; `data/doctor_01.json` carries `friends` and `foes` instead (6.5).
See cast_list.csv for a complete list of doctors, variants, companions and recurring characters. It needs a friend or foe side for each character before the split can be applied.

### 5.2.1 Category Definitions

The lists below are examples, not exhaustive. When a story fits none of them, choose by format and ask the owner if it is unclear.

* **`tv`**: Classic series (1963-1989, plus *Dimensions in Time*), the 1996 TV Movie, and the 2005 and later series.
* **`spinoff`**: *Torchwood*, *The Sarah Jane Adventures*, *K9 and Company*, *Class*, the Australian *K9* series, and BBC-approved companion or UNIT videos such as *Downtime*, *Dæmos Rising*, *P.R.O.B.E.* and *Wartime*.
* **`novel`**: Novels and novellas, including Virgin New Adventures, BBC Eighth Doctor Adventures and gamebooks (*Decide Your Destiny*, *Crisis in Time*). It excludes adaptations of stories from other media.
* **`short`**: Short text stories shorter than a novella, including *Short Trips*, and text stories in annuals and magazines.
* **`audio`**: Big Finish Productions, AudioGO, *The Ghosts of N-Space* and *The Pescatons*.
* **`comic`**: TV Comic, comic stories in annuals, IDW, Titan Comics and *Doctor Who Magazine*.
* **`stage`**: *Seven Keys to Doomsday*, *The Ultimate Adventure* and *Time Fracture*.
* **`game`**: BBC-approved computer and board games, including the FASA RPG, *Doctor Who Electronic Board Game*, *Battles in Time*, *Mines of Terror*, *Destiny of the Doctors* and *Edge of Time*.
* **`mini`**: Short screen episodes: any story that is complete in under 15 minutes. Length is the whole story, not the individual episode: a serial of short episodes counts its total running time, so *The Infinite Quest* (twelve episodes of 3-4 minutes, about 40 minutes in all) is `tv`. *Dimensions in Time* is the exception and stays `tv`. Examples: *Rain Gods*, *Dermot and the Doctor*, *Music of the Spheres*, *Attack of the Graske*, *Search Out Science*, *A Fix with Sontarans*, *Disney Time*, sketches from other shows, and the Ninth Doctor on *Blue Peter*. Animations follow the same length rule: under 15 minutes in total is `mini`, and longer is `tv` (for example *The Infinite Quest*, *Dreamland*, *Real Time* and the Eighth Doctor version of *Shada*).
* **`untelevised`**: Events the Doctor has taken part in, places he has visited and people he has met that are referenced in other stories without being shown directly, with the timeline placement inferred from context. They are drawn with dashed trajectories and hollow ring nodes. Mentioned-only items are not placed (8.4).

### 5.2.2 Variants (`variant` flag)

Noted BBC-approved variants (examples, not exhaustive): Trevor Martin (*Seven Keys to Doomsday*), Richard E. Grant (*Scream of the Shalka*), the *Curse of Fatal Death* Doctors, Big Finish *Unbound* Doctors, the Web of Caves Doctor, the Timeless Children Doctors, Morbius Doctors, the Meta-Crisis Doctor, the post-bi-generation 14th Doctor, Muldwych, Merlin and the Curator. Peter Cushing is not a variant: the films are treated as fictional companion-timeline productions, in line with the First Doctor ruling. See `cast_list.csv` for the list in use.

### 5.3 Beat-Splitting Rulebook (Editorial Standard)
When adding or auditing stories in any `doctor_XX.json` dataset:
1. No beat shall contain more than one story
1. No beat shall contain more than one Doctor
1. A companion-only beat, where a companion acts apart from the Doctor, is the exception to the rule below that restricts splitting to the Doctor's own travel. See 3.5, section 3 for the cases and for how separate character worldlines are kept.
1. Any travel by Tardis, time tunnel or vortex manipulator is a new beat, no matter how short the distance
1. **Split a story into multiple beats ONLY when the Doctor personally travels across:**
   * **Different Spatial Bands** (e.g., Band `01` London $\leftrightarrow$ Band `02` Bedfordshire in *The Dalek Invasion of Earth*, or Band `01` London $\leftrightarrow$ Band `07` Earth Orbit), **OR**
   * **Distinct Time Periods / Temporal Jumps** (e.g., 1979 $\leftrightarrow$ 1505 $\leftrightarrow$ 400M BCE in *City of Death*) ("Distinct time period" means "No less than a month" unless the journey is by time travel, **OR**
   * **Different Planets / Celestial Bodies / Dimensions** (e.g., Earth $\leftrightarrow$ Skaro, or N-Space $\leftrightarrow$ E-Space / Parallel Earth).
2. **Do NOT Split when:**
   * Sub-locations remain within the same Spatial Band & Time Period (e.g., Post Office Tower vs. Covent Garden in London).
   * Sub-locations are regions on the same Alien Planet & Time Period (e.g., different zones of Marinus or Vortis).
   * Only companions visit the secondary location while the Doctor stays put.
   * A location is merely mentioned in dialogue. A bare mention is not enough to place a beat, so record it in the mentions register (8.4).
3. **Multi-Doctor Cross-Listings** (see 3.5):
   * Every participating Doctor receives their own sequential beat in their respective `doctor_XX.json` (without `"echo"` flags when part of a continuous era such as Season 6B) so each incarnation's personal worldline remains unbroken.

---

## 6. Build, Testing & Maintenance Workflow

### 6.1 Adding New Stories or Editing Datasets
1. **Stage in Master CSVs (Optional for Bulk Ingestion):** Add new titles to the relevant reference CSV (`doctor_who_comics.csv`, `doctor_who_short_stories.csv`, `doctor_who_games.csv`, `big_finish_audio_plays.csv`, etc.) using `"Doctor, title, ..."` format, duplicating rows across each participating incarnation for multi-Doctor stories.
2. **Insert Beats into `doctor_XX.json` (or `spinoffs.json`):**
   * Place the beat in **personal chronological order** for that Doctor/series (not broadcast/publication order).
   * Assign an appropriate `y` coordinate matching `SPATIAL_BANDS` (`-3.9` to `13.9`) and a `year` numeric value.
   * Apply the Beat-Splitting Rulebook (Section 5.3).
3. **Validate JSON Syntax:** Ensure valid JSON (no trailing commas, properly escaped quotes).

### 6.2 Packaging a Deployable Archive
Run the updated bundler script (`build_graph_lord_archive.py`) from the directory containing your HTML, CSS, and JSON/MD files:

```bash
python build_graph_lord_archive.py --input . --output graph_lord_bundle.zip
```

The script automatically:
* Picks the highest-versioned Graph Lord HTML file (`v11` > `v10` > ...) and writes `index.html`.
* Strips Markdown code fences (` ```json `, ` ```html `, ` ```css `) and escaped Markdown punctuation if files were exported from a collaborative editor.
* Maps each dataset by `datasetType === "spinoffs"`, `doctorIndex` (`1..16`), or filename pattern into `data/doctor_01.json` through `data/doctor_15.json` and `data/spinoffs.json`, generating `data/manifest.json`.
* Bundles `allthemes.css` and reference `.csv`/`.md` files under `docs/`.

### 6.3 Local & Hosted Testing
* **Hosted / Local HTTP Server (Recommended):** Run `python -m http.server 8000` in the extracted bundle folder and open `http://localhost:8000`. All 16 JSON files (`doctor_01.json`..`doctor_15.json` + `spinoffs.json`) and `allthemes.css` auto-load on boot.
* **Single dataset (`?data=`):** `http://localhost:8000/index.html?data=doctor_01` loads only `data/doctor_01.json` instead of the 16 production files (6.5). The name may contain letters, digits, `_` and `-` only.
* **Offline Single-File (`file://`):** Open `index.html` directly in any modern browser, click the **Debug (`🐞`)** button in the top-right header, and use **`🎨 LOAD CSS`** and **`📂 LOAD JSON`** (select all 16 JSON files at once) to populate the console.


### 6.4 Pre-Output Checklist (for generated HTML)
* No literal triple backticks inside finished HTML files.
* No truncation stubs: never leave placeholder comments (such as `<!-- ... existing code ... -->`) in place of complete code.
* `#canvasWrapper` has an explicit minimum height (`min-h-[340px]`) and a `ResizeObserver`, alongside `DOMContentLoaded` and `window.onload`.

### 6.5 First Doctor dataset (`data/doctor_01.json`)

`data/doctor_01.json` is the First Doctor production file. On 11 Dec 2026 The Dude approved replacing the old 111-beat file (and its 10 `companionBranches` crew lines) with the 383-beat research candidate; the old file is in git history only. The candidate is the First Doctor research freeze (status 90%, frozen for now, not 100% verified or production ready), so the file is conformed data (`"datasetType": "conformed"`) but still carries that status. The other 14 Doctor files and `spinoffs.json` are unchanged.

* **Source:** `exchanges/first_doctor/guide_conformance/conformed_candidate.csv`, pinned by the research freeze. It holds 383 beats and all 383 are in the file.
* **Rebuild:** `python3 tools/build_doctor_01.py` writes the file and its two audit files; `python3 tools/build_doctor_01.py --check` fails if any of them no longer matches the CSV. Edit the CSV or the script, never `doctor_01.json` by hand.
* **Rules applied:** beats are in `personal_order`; dates, locations, flags and transit are copied as stored; `flags` becomes a list; `friends` and `foes` are filled from the candidate's proposed split; `Solo` is only set by an owner ruling; transit follows 5.2 (`ship` becomes `space`, `summons` becomes `scoop`; neither occurs here) and a blank transit stays blank and shows as UNKNOWN; every beat has `"series": "1st Doctor"`, so the Soul pilot row (`doctor` is `"Soul"`) stays in the First Doctor filter.
* **No legacy `companions` column and no empty values:** `friends` and `foes` replace `companions`, and a field that is null, blank or an empty list is left out (a missing field means blank). The 46 rows where `companions` held something the split does not (a legacy `Solo`, or extra names that are foes or non-companions) are listed in `exchanges/first_doctor/doctor_01_build/legacy_companions_not_carried.csv`.
* **Shorter notes:** research-process labels in `note`, `sourceNote` and `verification.notes` ("Pass 19:", "Exchange 11:", "Ex16:", "Chas files") are removed, repeated or purely procedural sentences ("Exchange 27 proposal applied.") are dropped, and `verification` keeps only `status` (the internal index numbers, `revisionNotes` and `originalValues` are left out). The statements themselves, owner rulings, uncertainty wording and source names and URLs are kept. The full original text stays in the CSV, and `exchanges/first_doctor/doctor_01_build/slim_notes_audit.csv` lists every changed field (id, field, before, after).
* **Smaller file:** `doctor_01.json` is written with normal indentation (about 404 KB). Research detail stays in the CSV and is not carried: source links and labels (`sourceNote`, `verification.sources`, and any URL inside a note; The Dude, 11 Dec 2026), `personalOrder` (the beats are in that order; `mainlineOrder` is kept), and the process flags `pass19-merged` and `pass19-carried` (listed in `dropped_status_fields.csv` as field `flag`). Standard sentences are shortened: "Nature of John & Gillian undecided", "Date inferred" (was "Undated alien-world default. Not a canonical date.") and "Setting inferred" (replaces the start of "Setting not confirmed from sources; placeholder placement"). ", capped at 2000 years" is removed from interpolated year labels and notes (they say just "interpolated"). `era` is shown in the inspector next to the Doctor badge; it is kept.
* **Display-only note trimming:** this is a size and readability choice, not a finding that the dropped text is false or redundant evidence. Some dropped pieces are real uncertainty or owner reasoning (for example a review questioning Barbara's absence, or an unresolved date), and the general patterns can remove such pieces. The frozen CSV and `slim_notes_audit.csv` keep everything, and nothing here upgrades any evidence level. A piece of a note (the "; " separated parts) is dropped when it only repeats the flags or fields (The Dude, 11 Dec 2026). (1) Flag rules: "Setting inferred", "year-interpolated from X towards Y", "year-chained", "Date not established by this source", "inherited numerical year remains a plotting placeholder", "Date inferred" and "Not a canonical date" go when the matching estimate, placeholder, interpolated or chained flag is on the beat. More rules of the same kind: "Year approximate", "possible multi-Doctor story" (multi-doctor flag), "Owner-confirmed cast: Solo" (friends is Solo), the Massacre-interlude placement sentences (massacre-interlude flag), "Order and exact stop inferred from …" (confidence is inferred), "Dated <yearLabel>" (repeats `yearLabel`), and "Gallifrey time follows the Doctor's age" (a convention, not a per-beat fact). The list is `FLAG_RULES` in `tools/build_doctor_01.py`; an identical piece repeated in one note is kept once. `verification.notes` is not carried at all, because it repeated flags and fields. Three more rules (The Dude, 11 Dec 2026): (a) any piece that mentions interpolating, superseding or inheriting a date or value is dropped (how a date was worked out is research, not story); (b) a piece that repeats the beat's `location` and adds at most three other words (and does not mention an owner ruling) is dropped; (c) a piece that starts with the beat's own year (for example "2134 reported by secondary chronology…") is dropped, because `year` and `yearLabel` already say it. Pieces that mention the year or place but say more (events, owner rulings) are kept. (d) `tools/doctor_01_drop_pieces.txt` lists further pieces to drop, one pattern per line (matched against a whole piece, ignoring case and a final full stop). It started from the pieces The Dude removed by hand in commit 744f88f and adds the general patterns they came from: "Setting inferred", "Spatial registry: …" (repeats `y`), "band midpoint", "retain …" and "defer to …" decisions, Massacre-interlude sequencing commentary, and date or placement caveats already carried by `confidence` and the estimate flags. To drop more, add a line there and rebuild; a hand edit to `doctor_01.json` is overwritten by the next build. (2) Field rule: a short piece with no digits whose words are all in the beat's own location, friends or foes, apart from filler such as "confirmed by catalogue synopsis", is dropped (for example "Indiana, USA; Steven and Vicki confirmed by catalogue synopsis"). The words "era", "variant" and "solo" never count as repeats. Every dropped piece is in `slim_notes_audit.csv`.
* **Status fields not carried:** `castStatus`, `verification.settingStatus` and `verification.coordinateStatus` are left out (The Dude, 11 Dec 2026; the flags carry the estimate state). Their values are listed in `exchanges/first_doctor/doctor_01_build/dropped_status_fields.csv`. Note the data has no `cast-verified` flag today: most rows were simply "not independently verified".
* **Owner rulings:** `tools/doctor_01_overrides.csv` lists rulings applied on top of the candidate (id, field, from, to, authority, date). The build stops if a `from` value no longer matches. Today it holds the Three Doctors ruling (7.51), the Sorcerer's Apprentice correction (below) and The Dude's ruling that every `TV Comic` era (issue ranges, Annual, Holiday Special, Polystyle) becomes just `TV Comic` (22 beats; issue numbers stay in the titles and source notes where they were).
* **Derived ratings** (First and Second Doctor beats, The Dude 12 Dec 2026): `dateConfidence` and `locationConfidence`, each `low`, `low-medium`, `medium` or `high`, derived from the flags a beat already carries by `tools/confidence_rating.py` (rules in its docstring). Date is low on any estimate, placeholder, interpolation, order-window, unit-date or floor flag, low-medium when chained, high when owner-locked or `verified`, otherwise medium. Location is low on a location estimate or unconfirmed flag, low-medium when the setting is inferred or the coordinate is an estimate, high when `verified`, otherwise medium. Medium means a stated date or place not yet checked against the story, never a verified one. The ratings are derived, not a new reading of any story, and change no existing field. Doctor 1 gets them from `tools/build_doctor_01.py`; Doctor 2 from `tools/rate_doctor_02.py` (`--check` on both). Doctors 3 to 15 carry a single `confidence` per first-pass row; their date and location are not rated separately yet.
* **Extra fields** (not in 5.1, ignored by older code): `friends`, `foes`, `plotScope`, `mainlineOrder`, `afterTV`, `confidence`, `storyId`, `parentStoryId`, `encounterId`, `encounterType`, `temporalTransition`, and `verification` where the candidate has one.
* **`plotScope`:** `main` (371), `variant` (8), `main: visited divergent world` (1), `nonphysical review` (1), `non-plot (source retained)` (1), `non-plot (story parent)` (1). The app draws `main` rows on the mainline and treats `variant` rows as variants (the same as the `variant` flag). Rows whose scope starts with `non-plot` or `nonphysical` stay in the file but are not drawn (8.1, 8.5): the header counts them, for example "380 PLOTTED WAYPOINTS (+3 NON-PLOT)".
* **Id clash fixed for this file:** The Sorcerer's Apprentice was labelled `PDA-38` (BBC Past Doctor Adventures), the same id as the Seventh Doctor's *Storm Harvest* in `doctor_07.json`. It is a Virgin Missing Adventure (#12, 20 July 1995), so the overrides file changes its id and `storyId` to `VMA-12` and its year label and event text to say VMA #12 (The Dude, 11 Dec 2026). `doctor_07.json` is not changed. Other duplicate ids still exist between the Fourth/Fifth and Thirteenth to Fifteenth Doctor files.
* **App changes that support this:**
  * `?data=NAME` loads one file from `data/` (a missing or invalid name shows a red DATA ERROR in the header); `plotScope` is read when a file is loaded; the doctor filter also matches `series`; the header text names the loaded series.
  * A file with `"datasetType": "conformed"` (or `"test"`) is conformed data, in every load path (the 16-file default, `?data=` and the Load JSON button): its `y` is used as stored (no legacy remap) and a blank cast stays unknown (shown as "Unknown (not recorded)", never turned into Solo).
  * Friends and foes: for conformed data the inspector shows Friends (the crew buttons) and a Foes row. The crew filter matches friends and foes as well. Files without the split behave as before.
  * Category buttons: 📖 is now Novels & Novellas, 📝 is Short Stories (text) and a new 🎬 is Mini Episodes (screen, under 15 minutes). A stored `short` in the other production files still means a screen episode, so the app shows it as `mini` until those files are migrated; conformed data keeps `short` for text stories.
  * Transit: stored values are not changed. At run time the app shows legacy `ship` as `space` and `summons` as `scoop`; a blank transit is shown as UNKNOWN for conformed data. The other production files are not edited.
* **Bundler:** `tools/new_bundle.py` bundles `doctorIndex: 1` files normally; it skips only files with `"datasetType": "test"`.

### 6.6 Graph test (`tests/test_graph.py`)

A minimal browser test that the app loads `data/doctor_01.json` and draws trajectory lines. It needs Python Playwright with Chromium (`pip install playwright`, then `playwright install chromium`), starts its own local server, and exits 0 on pass:

```bash
python3 tests/test_graph.py                        # test data/doctor_01.json
python3 tests/test_graph.py --screenshot out.png   # also save a page screenshot
```

It checks: no JavaScript errors; 380 of the 383 beats plotted and 3 non-plot rows held back; blank casts stay blank and every `y` is used as stored; friends and foes reach the app unchanged and show in the inspector; the Short Story and Mini Episode buttons work, legacy `short`, `ship` and `summons` map as 5.2 says and a blank transit shows as UNKNOWN; the trajectory segments the app builds match an independent routing of the JSON (and none touches a non-plot row, a variant when variants are off, or joins two different branches); no trajectory is built with every category off; a missing or invalid `?data=` shows a visible error; and a default page load (all production files) keeps the First Doctor beats conformed. It does not check dates, positions, line shapes or the look of the page. The app loads Tailwind and fonts from CDNs, so run it where those are reachable for a screenshot that looks right; the checks themselves pass without them.

# 7. Story placement
Some notes on placing of stories and series

### 7.1 The First Doctor

* Five Doctors, Solo Stories, John & Gillian, Day of the Doctor - During the story "The Massacre" The first Doctor is separated from Stephen. When he's on his own in Paris, he's picked up by the time scoop and transported to the Death Zone on Gallifrey, he takes part in the story The Five Doctors, meeting Susan. At the end of the story, Rassilon creates several echoes of the fifth Doctors Tardis and the first Doctor uses this to take Susan back to where she was when she was scooped up (presumably 22nd century London) He now has a mostly working Tardis. This is a suitable gap for his solo adventures to happen. He then picks up John and Gillian, travels with them for a while before leaving them off again. Possibly some other multi-doctor happen during this period. He takes part in Day of the Doctor, but that's enough to wear out this tardis echo and he returns to Paris where he continues on with the story "The Massacre"

* The Three Doctors - The events of "The Three Doctors" from the first Doctors perspective take place before all of this though, as that's his first encounter with the second and third Doctors. Possibly this is just after "The time meddler" If he's still carrying the component he stole from the Monks Tardis, that might be what caused the time eddy that disrupted the time scoop.

* Steven Taylor - Due to conflicting sources, assume birth date of 2750
Steven Taylor encountered one of the Rocket Men when he was 21 (before he met the Doctor). The story "Return of the Rocket Men" is set a few years later from that Rocket mans perspective, so that should give a better idea for dating that and other rocket men stories.
* Vicki Pallister - Due to conflicting sources, assume birth date of 2480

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

### 7.50 General
* If a story features humans outside earths solar system, it's almost certainly 22nd century or later, unless the story states a date or the distance floors in 3.2.2 give something better. EG The Bounty of Ceres (human mining colony), Etheria (starts with an ambush by space pirates) 

### Daleks

* Genesis of the Daleks - 760 CE.
* *The Daleks* - set at 1260.
* The invasion of Earth begins in 2164, and *The Dalek Invasion of Earth* story is set in 2174.
* Use these as reference points for dating all other Dalek stories.
* *Daleks Invade Zaos* - 2135, an approximate display date chosen by The Dude (12 Dec 2026), not derived from evidence. A possible relation to the Dalek plans before the 2164 invasion is only a conditional idea, and the same continuity is not established. The story is one plot held under two source IDs (a comic and a prose story); both IDs are kept.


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

### 7.52 Quick pass ordering (The Dude, 13 Dec 2026)

This is the first-pass method for putting the stories of the v0.1.0 master story list in order. It is a basis to refine later: The Dude disagrees with some of the ordering in eyespider and in the biography dating, but both are used for this first pass. The list itself is frozen at v0.1.0 (no stories added, removed or retitled before v1.0.0); ordering only adds the columns `order_group`, `order_position`, `order_basis` and `order_tags`.

**Order of groups.** The Doctors in order, then the spin-offs, then the variant Doctors (to be revisited), then apocrypha.

**Method.** Pick a story and search for matches in this sequence.

1. Look at the eyespider lists and search for matching stories, in this priority order:
   1. Doctor + title + media
   2. Doctor + title
   3. title + media
   4. title

   Titles are matched exactly after normalising (case, punctuation, a leading "the", "a" or "an"). There are no near matches: Fugitive and Fugitives are different titles. Steps 3 and 4 name no Doctor, but a position in another Doctor's list says nothing about this Doctor's order, so a match under another Doctor is recorded as a note and does not place the story.
2. If no match is found, search the Doctor's biography page, in this priority order:
   1. title + media
   2. title

   A story found there is placed straight after the nearest earlier story on that page that already has an eyespider position.
3. If no match is found, tag the story `placeholder-chronology`, then use release order to place it. Search the Doctor's appearances page, in this priority order:
   1. title, range (the range or series it was published in, such as Main Range, EDA or a comic title)
   2. title

   The story is placed after the already-placed story with the nearest earlier release date.
4. If no match is found, find another title in the same range that has been placed and use it as a relative bearing.
5. If no match is found, find another title in the same media that has been placed and use it as a relative bearing (the nearest earlier title alphabetically).
6. If no match is found, put the story alphabetically.

**Explicit placements.** A story whose place is explicit is pinned there. Pinned: the TV movie (Doctor Who: The Movie) is the Seventh Doctor's last story and the Eighth Doctor's first; Twice Upon a Time is the last entry of the First Doctor's run (the TV episode last, with its novelisation just before it), because his last scene is a reprise of his regeneration (The Dude, 13 Dec 2026, 20:25 and 20:36). A pinned story is not used as a bearing for other stories in steps 3 to 5, because a story pinned to the very end would drag every story that takes it as a bearing to the end as well. The movie's title is such an edge case that failing to match it easily is not a precedent for the method.

The `order_basis` column says which step placed each row, and `order_tags` carries `placeholder-chronology` and any note that the title is also in eyespider under another Doctor. Source files: eyespider lists (`docs/eyespider_combined_list/`), biography pages (`input_data/markdown/<Doctor> Biography.md`), appearances page (`doctor_appearances_all_v4.csv`).

### 7.53 Quick pass locations and dates (The Dude, 13 Dec 2026)

This is the first-pass method for giving every beat of the v0.1.0 master story list a location and a date. There is one staged beat for each row of the list (`docs/eyespider_combined_list/master_beats_v0.1.0.csv`); nothing is written to `data/*.json` by this pass.

**Beats that already have values.** A beat from an existing JSON beat keeps its location and date. A first-pass row keeps a location or date only if it has a real basis. A first-pass graphical placeholder counts as having no value, and a lead-only location is kept but labelled "existing (lead only)".

**Beats with no location or no date.** Search existing beats for a match, in this priority order:

1. Doctor + title + media
2. Doctor + title
3. title + media
4. title

The existing beats searched are the JSON beats and the first-pass rows with a real basis. Titles are matched exactly after normalising. Location and date are matched separately, so a beat can take its date from one match and its location from another. If several beats match at the same level, the first is used and the number of candidates is recorded. Unlike the ordering pass, a match under another Doctor is allowed here, because where and when a story happens does not depend on which Doctor's list it sits in. When the story is a multi-Doctor story, a match from another Doctor's beat is flagged as low confidence in `notes`: the other Doctor's part often sits at a different place and time.

**If no match is found, interpolate or infer a value and label it as such.**

- Date: the year is interpolated between the nearest dated beats on either side in the master order (`date_status` = interpolated). With a dated beat on one side only, it takes that year (`inferred`). With none, `no date available`. The master order is a first-pass order and not strictly chronological, so an interpolated year can be far from the real date.
- A beat that still has no date (a group with no dated beat to interpolate from) takes a labelled placeholder (`date_status` = placeholder; The Dude, 13 Dec 2026, 20:47): The Infinity Doctors is Gallifrey-based and far in the future, medium confidence, so it takes the year of the existing far-future Gallifrey beat (5300); the Peter Cushing stories take their release year; the Rose Tyler audios take 2008; every other such beat takes 2111. Where the title gives a clue it is used instead (Blood and Steel 1935 for 1930s Berlin, Sustainable Energy 2040, Doctor of War: Genesis 1975). Every placeholder year is labelled and is not a story date.
- Location: the graphical placeholder, the median y of that Doctor's existing JSON beats (or of all JSON beats where the Doctor has none), with the location text "Unnamed location (inferred ...)" (`location_status` = inferred).

The `location_status`, `location_source`, `date_status` and `date_source` columns record the basis for every value. A value that is "existing (lead only)" stays a lead. A value that is "matched" supplies a donor and an explicit basis, but it is not verified: verification needs evidence that the donor describes the same beat. Every match taken from another Doctor's beat of a multi-Doctor story is low confidence until a scene-level check (for example, a First Doctor row that borrowed its date and y from a Fifth Doctor beat). Values that are "inferred", "interpolated" or "placeholder" are to be replaced when real evidence is found.

### 7.54 Date and location pass 2 (The Dude, 14 Dec 2026)

This is the second pass at dates and locations for the version 2 working data. It is a basis to refine: later phases will add sources and do deeper checks, so pass 2 accepts the first match it finds and labels how reliable it is. It writes to the version 2 working files only through the build (`build_v2.py`), never by hand.

**Which beats are in the pool.** A beat whose date or location (or both) is any of: a placeholder, interpolated, inferred, a "matched" donor value, a "lead only" location, or a proxy value (for example a publication date standing in for a story date, labelled "plotting proxy"). All of these count as placeholders in this phase. A value with a real source is never overwritten.

**Matching a story to a source.** Search in this order and take the first level that finds a listing:

1. Doctor + title + media
2. Doctor + title
3. title + media
4. title
5. Doctor + fuzzy title + media
6. Doctor + fuzzy title
7. fuzzy title + media
8. fuzzy title

Titles are normalised as in 7.52. A fuzzy match is accepted, but every value taken from it is marked `fuzzy` in its status and source note so a later phase can recheck it properly. A multi-Doctor story often matches under a different Doctor; that is expected and is not an error (see 3.5). A title-only or fuzzy match can be a different story with the same title (The Gift, Return of the Daleks and Christmas Every Day all happened), so the source note records which listing was matched and the later phase checks it against the story's media, publisher or author.

**Source order, per story.** Take the beat's story and search these in order. The story text comes first because it takes precedence over every other source.

1. The story text (the text sources listed below).
2. The fan wiki page for the story, read from a wiki dump (Special:Export wikitext: infobox `setting`, `doctor`, `companions`, `featuring`, `enemy`, the page's century, place and story tags, and the plot text) or, where no dump page exists, from the live page on tardis.wiki.
3. The planets list (Tardis Wiki planets visited, see 8.7a). It gives locations only.
4. The timeline text file (`theory_timeline_extract_v1.txt`, from the Tardis Wiki Theory Timeline pages).

Trust ranking (The Dude, 14 Dec 2026, 09:29): the story text is the most trusted source; outside the story text, the wiki dumps are the most trusted sources available, because the people who write them are careful researchers. That is why the wiki dump now sits second. Earlier pass 2 fills from the planets list or the timeline (the first tranche, before the wiki step) are provisional: where the wiki dump disagrees with one, the wiki value replaces it and the beat's note records the old value and its source. A wiki value that is only a century or a decade does not replace a precise value from the planets list or the timeline unless the two disagree: a precise value that lies inside the wiki period stays, and one that lies outside it is replaced.

**Century and decade dates from the wiki (The Dude, 14 Dec 2026 12:11, revised 12:05 on State of Decay).** Outside the story text, the wiki and Lance Parkin's work are the most credible sources available, so a century-only or decade-only wiki date is used rather than left as a lead. Method (`date_fills`, `period_from_setting`, `period_from_tags` in `p2_wiki.py`; rules tightened 14 Dec 2026 12:50 after Chas's round 91 readback and covered by `tools/test_p2_period.py`), in this order: (1) a precise year or month in the infobox setting; (2) a single "Stories set in YYYY" tag, which must sit inside any period the infobox setting names (otherwise the beat is held as a disagreement); (3) one century or decade phrase in the infobox setting, with or without a place ("Cornwall, 1970s" is the 1970s, so 1975.0, not the 20th century); (4) otherwise exactly one decade tag (its century tag, if any, agreeing), then exactly one century tag. When the setting and the category tags both give a period and one lies inside the other, the narrower is used (a setting "Earth, 21st century" with a "Stories set in the 2010s" tag gives the 2010s); when neither lies inside the other the beat is held and the conflict is surfaced rather than resolved. Held without a fill: a setting that narrows the period ("early", "mid", "late", "end of", "turn of") or names prehistory (so "the late 20th century" in Virgin Lands and "20th century & prehistory" in The Time Snatch are not given 1950), a setting that names several periods or dates ("Exley St Michael's, 1970s and 9 February 1855"), and several decade or century tags (a range or a split story). A decade period is closed at its last year, so 1980 is not in the 1970s; a decade must lie wholly inside its century tag (the 1900s sits in the 20th century, not the 19th). Where two wiki pages match one beat at the same match tier and give different values, the beat is held as ambiguous and listed (14 Dec 2026: The Dead Star, V2-UNIT-0061) instead of taking the first. The value is the midpoint of the period: the Nth century is (N-1)*100+50 (the 32nd century is 3150.0, the 20th is 1950.0) and a decade is its start plus 5 (the 1970s is 1975.0), written in `yearLabel` as "(midpoint ...; period only, plotting proxy)", so a midpoint is never read as a dated claim. Only pool beats are filled (placeholder, interpolated, inferred, matched, lead-only or proxy dates). A pool value that already lies inside the wiki period is kept, because it is consistent with the wiki and more precise. A pool value outside the period is replaced, even when it looks precise: a date copied from a broadcast year or matched from another beat is not evidence of the story's setting. Worked case: the E-Space trilogy (Full Circle, State of Decay, Warriors' Gate) carried 1980 to 1981 dates inferred from the broadcast year; the wiki sets the trilogy in the 32nd century, so it is dated 3150, and because the Doctor does not time travel in the trilogy the stories keep their relative order inside the century (offsets of a few hundredths, a plotting proxy). An existing beat whose date is labelled a proxy or a graphical placeholder is treated as a pool beat; an existing beat with a real sourced date is never replaced, and where one is found to be wrong it is corrected only on The Dude's ruling through `beat_corrections_v1.csv`.

**Existing dates that disagree with the wiki (The Dude's 12:31 ruling as relayed by Chas; audit only, 14 Dec 2026).** The ruling: story text first, then the wiki and Lance Parkin; where the wiki gives a century or decade and an existing precise date outside it does not come from story text, the wiki takes precedence, with the old value and source audited, compatible precise dates kept with their original provenance, and a midpoint always labelled a plotting proxy; conflicts between equally credible wiki and Parkin sources are surfaced, not resolved. The audit `p2_wiki_conflicts.py` lists every existing, non-pool beat whose date lies outside the wiki's date for the same story (match tier below title-only, no early/late qualifier, one period or year) in `docs/eyespider_combined_list/wiki_date_conflicts_v1.csv`: 343 beats on 14 Dec 2026 (221 doctor+title+media, 66 doctor+title, 56 title+media; almost all labelled `existing`, a few interpolated or matched). Applied on The Dude's go-ahead (14 Dec 2026 12:58), with a narrower scope than the list because many rows are wiki mismatches or scene beats: a conflict is replaced only when (1) the match is doctor+title+media, (2) the story has a single beat (a scene beat such as "The Time Warrior (1. Wessex Castle Site)" keeps its own date, because the wiki date is the story's, not the scene's), (3) the existing label is approximate ("~YYYY CE", "approx" or interpolated), so exact years from the owner master list, month-and-year dates and sourced exact years are not touched, and (4) the wiki gives a plain year, decade or century (no early/late qualifier, one period). That is 108 beats, written through `beat_corrections_v1.csv` (year and yearLabel), each row keeping the old year, label and source and the wiki page and dump revision, and the new label says "replaces <old label>" and, for a period, "plotting proxy". Of the other 235, the 122 doctor+title and title+media rows were checked one by one against the wiki page's Doctor, medium, author and series (`wiki_conflict_story_check_v1.csv`, 14 Dec 2026): 37 same story, 31 same story in another form (novelisation or adaptation), 18 same story but a scene beat, 6 footnote rows, 17 a different story with the same title, 13 unsure. A different-story row never takes the wiki date. The same rule as above was then applied to the same-story whole-beat rows (The Dude, 14 Dec 2026 13:06): 12 more beats corrected through `beat_corrections_v1.csv` (for example The Sleeping City, Helicon Prime, Resistance, The Memory Cheats, Operation Werewolf, The Warrior's Story and Frobisher's Story). Two multi-Doctor stories (Zagreus, Once and Future) were left out because the wiki date is not the date of one Doctor's part. The remaining 113 stay in `wiki_date_conflicts_v1.csv` for review (95 more doctor+title+media rows with exact or sourced existing years, 18 scene beats, 66 doctor+title and 56 title+media matches that may be a different story with the same title); nothing in them is changed until Chas or The Dude rules, and conflicts between equally credible wiki and Parkin sources are surfaced, not resolved.

**Stories set outside time and space, in dreams, or entirely in the TARDIS (The Dude, 14 Dec 2026 13:14).** The wiki categories "Stories set outside time and space", "Stories set entirely in the Time Vortex", "... set in dreams" and "Stories set entirely in the TARDIS" mark stories with no ordinary setting. Method (`p2_special_settings.py`): first any explicit date, year tag or century in the wiki infobox or text is used as above; only when there is none, a pool beat in a story set outside time and space or in a dream takes the date of the previous dated story in the Doctor's master order (a placeholder, labelled as such), and a pool beat in a story set entirely in the TARDIS takes a date interpolated between the previous and next dated stories (the previous story's date alone when the neighbours are not in date order). Only single-beat, doctor+title or doctor+title+media matches are filled; scene beats and title-only matches are held. 14 Dec 2026: 72 fills (plus 6 Chas rows filled by Clive). The same step found that three-digit centuries ("392nd century") were read as two digits; that is fixed, and four earlier fills (for example the 367th and 453rd centuries) were corrected.

**Remaining existing-date conflicts (The Dude, 14 Dec 2026 13:14).** The 95 doctor+title+media conflicts with exact existing labels were checked against the wiki infobox: most existing dates there came from the Doctor's era or a companion's timeline (The Face-Eater 1998 against the wiki's Proxima 2, 2132; Grimm Reality 2001 against 2890; Bunker Soldiers 1961 against Kiev 1240). The wiki replaces the existing date (64 beats, through `beat_corrections_v1.csv`, old value kept) except where the existing value is within 3 years of the wiki year or inside the wiki period (22, kept as compatible), is an owner ruling, an owner master list entry, a text-file date or a named research source such as the theory timeline, DiscCon or a secondary chronology (8, held: Fires of Vulcan, Entropy Composition, Whispering Forest, Spaceport Fear, 64 Carlysle Street, Fellow Traveller, Gods and Monsters, The Condemned), or one scene of a multi-beat story (18, keep their own date). The Dude's ruling on the 8 held beats (14 Dec 2026 13:21): the wiki result is used unless the story text gives something better, so 5 were corrected (Entropy Composition 1968, Whispering Forest 29th century, Spaceport Fear 6127, 64 Carlysle Street 1909, Fellow Traveller 22nd century; no text held for them). Three keep their dates: The Fires of Vulcan stays 79 CE (the eruption of Vesuvius; the wiki setting is "Pompeii, 1980; 23-24 August 79", a frame and the main story), Gods and Monsters stays 1987 (the wiki's year tag, with a conflicting 2020s tag) and The Condemned stays 500,002 (the wiki also lists a 500002 tag next to the 2008 setting). A setting with several dated parts separated by ";" is no longer read as one date, and a story titled "Untitled" is never matched on its title (12 date and location fills and 17 cast fills for untitled stories were removed). 149 conflicts remain in `wiki_date_conflicts_v1.csv`.

**Gaps after the dumps so far, and conflict triage (14 Dec 2026 13:40).** `pass2_gaps_v1.csv` lists every beat that is still a pool beat after pass 2 (4,119 beats) with the reason: no wiki page in the dumps (646 dates, 622 locations; mostly audio, short stories, comics and interactive stories; `pass2_gap_titles_v1.json` holds 550 guessed wiki titles to export with `tardisExportTitlesV2`), only a title-only match (329 dates, held), or a wiki page that exists but gives no date (about 2,100: no setting, a setting without a date, or tags that give no single year or period). Another 88 beats still carry an interpolated year beyond 5,000 either way (mostly footnote rows and short stories); they are not changed. Conflicts between existing dates and the wiki are triaged by `p2_conflict_triage.py` with the decisions kept in `wiki_conflict_decisions_v1.csv`; the working method is `docs/wiki_conflict_guide.md`. After the triage 200 existing dates have been corrected from the wiki, 128 conflicts remain listed (44 scene beats, 30 adaptation pages, 28 compatible dates, 16 different stories, 6 ruled keeps, 4 held).

**Humans in space and the named powers (The Dude, 14 Dec 2026 13:46).** A first evidence note is in `docs/human_space_timeline.md`, with `human_space_evidence_v1.csv`, `human_space_text_counts_v1.csv`, `species_events_v1.csv` and `human_space_leads_v1.csv` (counts and facts only, no wiki or story text). Windows suggested: Earth Alliance 2150s, Earth Empire 2550 to 3400, Galactic Federation 3350 to 4000, Cyber Wars 2187 to 2550; "Human Empire" and "Terran Empire" are not defined by these sources. They are leads for undated beats on human planets, not fills. A year in a species-page sentence next to a story reference is usually a background event, not the story's date (Kill the Moon is cited next to 1986, the failed Cyberman invasion, and is set in 2049), so `species_events_v1.csv` is not a date source. Nothing in the data was changed from them.

**Same-work and companion bearings (The Dude, 14 Dec 2026 12:15).** (1) A novelisation takes the date and the place of the TV story it is a novelisation of. The wiki infobox field `novelisation of` gives the link; the rule applies to a pool novelisation beat matched on doctor and title (title-only matches stay held), and only when the TV beat has a real value (not a placeholder, proxy or pool status) and the TV beats agree. The note records the TV beat id. It replaced 234 date and place fills that were interpolated or period midpoints (for example the Giant Robot novelisation, whose interpolated year was -5,304, now takes Robot's 1974.97). (2) The "Characters" lists and the "20th century individuals" pages (2,828 in the dumps) carry almost no birth years or ages (172 mention anything like it), so they give links and companions, not dates. Where a story's only wiki date is the 20th century, a companion in the infobox sets a bearing from the guide's own rules (7.3): Liz Shaw 1970.0, Jo Grant 1972.0 (1971 to 1973), Sarah Jane 1975.0 (1974 or later), for the Second to Fourth Doctors in a contemporary Earth setting only; a setting that also names prehistory, the future or another century is not given a bearing. The label says "bearing", not date. (3) Time travellers are excluded (The Dude, 14 Dec 2026 12:29). A character's century category says where they started, not where a story is set, once they have travelled in time. Any character in a category such as "Human time travellers", "Individual time travellers", "Individuals who have been inside the Doctor's TARDIS", a Doctor's companions, "Time Lords" or "Alternate timeline individuals" is ignored when dating a story from character pages. The Brigadier, Benton, Yates, Kate Stewart, Jo Grant and Sarah Jane are all in the time traveller categories, so their biography pages are not used to order stories either: a first trial (`p2_unit_order.py`) filled 3 Third Doctor beats and one of them was a time-travel story, so the fills were removed on 14 Dec 2026. A later version may order only the stories before a character's first time travel, which needs their biography read to find that point; it is not done. (4) Century bearing from characters (`p2_wiki_chars.py`): the wiki "Nth century individuals" pages (15th to 40th and 20th) tie characters to stories through the infobox `only` field. After the time traveller exclusion above, a pool beat with no other date, whose story has such characters and all of them sit in one century, takes that century's midpoint, marked provisional ("character bearing"). If the characters come from several centuries, or the pool value is already inside the century, nothing is filled. 14 Dec 2026: 27 fills.

For each source, once a listing for the story is found, read it for a date and a location. If it gives one, fill that field and record the source and the line or reference it came from. If it gives none, move to the next source. Carry on until both fields are filled or the sources run out. When both are filled, go to the next story. If a later source disagrees with a value already filled from an earlier source, keep the earlier value and note the disagreement in the beat's note.

**Several times or places.** If a story has more than one time and place, split it into one beat per time and place, using the splitting rules in 5.3 (a new spatial band, a period of a month or more, a new planet or dimension, any TARDIS or vortex travel). Duplicate the Doctors across the split beats. If the parent beat has cast (`friends` or `foes`), copy it to every child; if it has none, add none (a cast check comes later, The Dude, 14 Dec 2026). Going scene by scene is a later refinement. Each new beat gets a new ID and a disposition in the ID maps, and the build audit checks it.

**Polity windows verified against story text (14 Dec 2026).** The Earth Empire window rests on story text: Terran Federation became the Earth Empire c.2539 (The Colony of Lies), the Empire is at its height 2570 to 2990 (Cold Fusion, Original Sin) and gone by 3375 (The Dark Path); the Galactic Federation runs 3375 to about 4000; the Earth Alliance of Corporations is 2150s; the Cyberwars precede about 2380. These are leads only; no beat date is changed from them. See `docs/human_space_timeline.md`. A name-based human or alien estimate is proposed in `docs/name_species_method.md` (proposal only, first test AUC 0.82 on people, 0.59 on places).

**First Doctor chronology change: the Massacre interlude (The Dude, 14 Dec 2026 15:07).** All John and Gillian stories (44 beats) and the solo First Doctor stories move to the Massacre interlude, which now runs straight after The Massacre and before Salvation and The Ark. The Dude's ruling on "solo": the data marks only two beats Solo, so all blank-cast beats count (including multi-Doctor specials and footnote scenes), except beats before his arrival on Earth that mention Gallifrey (Celestial Intervention, Lungbarrow footnotes, Fleeing Gallifrey) and beats that say they are before the arrival (Seven to One, Echoes of Future Past, The Light at the End, Something Borrowed, Something Blue); Quinnis was already kept (it names Susan). 162 beats move (44 John and Gillian, 2 marked Solo, 116 blank-cast incl. scene beats of moved stories); 13 stay. Selection is in `first_doctor_interlude_moves_v1.csv` (written by `first_doctor_interlude_select.py`); `build_v2.py` applies it as a last step on `doctor_01.json`: the beats are reinserted after The Massacre prose beat (V2-FIRSTD-0397) in their old relative order, flagged `massacre-interlude`, and `masterOrder` is renumbered in the new sequence (each moved beat keeps its old value in `v2.masterOrderBeforeMove`). Beat IDs, row labels (`First Doctor #N`) and every date, location and cast value are unchanged, so all fills and corrections still apply. Dates are not moved: a story keeps its own date, so the interlude block jumps across the timeline. Re-run order if the master list is regenerated: `order_list.py`, then `master_beats.py`, then `build_v2.py` (which re-applies the moves). Blank cast still means unknown cast, not Solo; several moved beats are known to have companions (for example the Gunfighters, Daleks and Three Doctors novelisations) and can be taken out of the moves file.

**Wiki dump provenance and match rules (Chas readback, 14 Dec 2026).** Every dump fill records the dump file name and the page's revision ID in its locator, so one fill traces to one revision (`wiki_dumps_v1.csv` holds each file's SHA-256 and page counts). A match is `doctor+title+media`, `doctor+title`, `title+media` or `title`; title-only matches are never filled (this overrides the general rule in 7.54 that a title-only or fuzzy match is accepted as marked: a title-only match that is also the only source is held for review, and wiki matches are never title-only filled). In the fills CSV the `level` column is the source tier (4 = a wiki dump, 8 levels in all) and the match tier is the last part of `locator` ("match: ..."); the two are separate. A `title+media` match whose infobox Doctor is blank is recorded as unknown, not as a different Doctor, and a match with a different Doctor is recorded as different; both stay provisional. A `doctor+title` match with a different medium stays provisional until the same work is confirmed. Cast eligibility (The Dude, 14 Dec 2026, 09:56): pass 2 cast is filled only on beats in the pass 2 pool (the beats listed in `pass2_assignments_v1.csv`) that have blank `friends` and `foes`; it does not populate every beat with no cast, and a later cast check does the rest. When a story is split into beats, the children copy the parent's cast if it has any and get none if it has none. Splits found during the step go to `split_queue_v1.csv`.

**Gazetteer for locations (The Dude, 14 Dec 2026).** A wiki place is placed in this order: (1) a place that sourced beats already use, taking the median `y` in its main band when at least 75 percent of uses share one band; (2) `gazetteer_v1.csv` (built by `gazetteer.py`), which places real Earth places by the rules in 3.2.1 (Greater London by distance from Shoreditch, Home Counties by distance from London, England south low and north high, UK and Ireland by distance from England, Europe by distance from the UK, the rest of Earth by distance from the Near East, Antarctica 6.9) and fictional planets by the planets list type (human band 11, otherwise band 12, with a name-hash fraction below 0.85); (3) otherwise the place is left open. A setting with several places, a generic place ("Earth", "spaceship") or extra text is not filled. Each fill records its basis in `band basis`.

**Planet pages, story arcs and band checks (The Dude, 14 Dec 2026).** (1) The gazetteer also reads `planet_clues_v1.csv`: where the planets list gives a planet no single human or alien type, a strong human wiki clue places it in band 11 and an alien text clue in band 12, with the usual name-hash fraction; the basis says "wiki planet page". (2) A gazetteer place in a negative band (pocket universes in -02, the Vortex and Land of Fiction in -03) wins over the median of sourced beats, because a few mis-banded older beats must not drag a pocket-universe place into a planet band. (3) Before a fill run is accepted, check the story's arc: a story in the E-Space trilogy, or any story the wiki infobox places in E-Space, a pocket universe, a parallel Earth or the Vortex, belongs in the matching negative band. After each run, list fills whose place contains E-Space, Vortex, parallel, pocket, bubble or dimension and confirm the band. (4) Existing beats found in the wrong band by this check are corrected only on The Dude's ruling, through `beat_corrections_v1.csv` (14 Dec 2026: Mistfall and The Entropy Plague moved to -02, and The Invasion of E-Space with them, location text and year kept). (5) Planets list rulings of 14 Dec 2026: Axista Four, Belannia VIII, Frontios, Gokroth, Lethe (The Juggernauts), Moldox, Pacifico Del Rio, Red Rocket Rising and Trenzalore are now human; Metebelis III stays alien; Alfava Metraxis and Olleril are unchanged; the Vampire planet and the other four E-Space planets become class `pocket universe` (band -02), and the Vampire planet gains its Fourth Doctor (State of Decay) and Seventh Doctor (Blood Harvest) visits. All changes are in `planets_list_changes_v1.csv`.

**Cast in pass 2 (The Dude, 14 Dec 2026).** While a story's text or wiki page is open, also fill `friends` and `foes` for a beat that has neither, using the names in `cast_list.csv`. No scene-by-scene reading: take the characters from the cast list that the source shows for the story. In story text, a character counts when a distinctive form of their name appears at least 8 times. In a wiki page, read the infobox ("Featuring") and do not read the whole page when the infobox is enough. Each character goes in `friends` or `foes` by their fixed side, as in 3.5. Existing `friends` and `foes` are never overwritten, and the legacy `companions` column is left alone. The source and the match counts are recorded; the result is a story-level lead, checked in the later cast check. 

How it is built: fills live in `docs/eyespider_combined_list/pass2_cast_v1.csv` (beat id, friends, foes, source, listing, level, locator, note), written by `p2_cast.py` and read by `build_v2.py`, which is the only writer. The build fails if a row would overwrite existing `friends` or `foes`, or names an unknown beat. The result is recorded on the beat as `v2.pass2Cast`. Name forms come from the cast list plus short forms (for example "Brigadier", "Benton", "Jo"); Doctor incarnations and variants are never listed. To keep common first names from producing false matches, a companion or ally from the text is accepted only if at least two existing beats of the same Doctor group already list that character; Recurring Adversary entries go to `foes`. Time Lords such as Borusa and Rassilon are not filled yet, because their side is not fixed. When a beat is split, the children copy the parent's cast if it has any, and get none if it has none. Cast fills come from the story text and from the wiki dump infoboxes, as story-level leads.

**Allocating the band.** Work out the kind of place first, then the fraction, as in 3.2 and 3.2.1. Look up a name that is not obviously a place before assigning a band (planets list, then the story text, then the wiki). If it cannot be established, leave the beat's location marked unresolved and keep the labelled inferred placement.

**If no source gives anything.** The story gets the status `unsourced after pass 2` (The Dude, 14 Dec 2026), so it is not re-checked in this phase. A story with only one of the two fields filled keeps the other field's old label and takes the same status for that field.

**If the wiki cannot be checked.** When the fan wiki is unavailable (for example a rate limit), the story is not marked `unsourced after pass 2`. It is marked `wiki not checked (rate limit)` for the fields still open, so it can be checked again later in this phase.

**What is recorded (agreed with Chas's readback, 14 Dec 2026).**

- Per field. Date and location are judged and recorded separately. A value with a real source is kept when only the other field is weak. Each field records: the source, the listing matched (title and edition or medium), the matching level (1 to 8), the line or reference it came from, `fuzzy` where that applies, and the pass (`pass 2`). The status column reads `pass 2: <source>` or `pass 2 fuzzy: <source>`. A fuzzy or title-only match is accepted as marked (The Dude's ruling); if the match is ambiguous (two listings fit), keep searching and leave the field unresolved rather than choose one.
- Planets list. An entry names a planet for the story, not a scene. It sets a beat's location when the story has one location; otherwise it is kept as a story-level lead in the note. The band and the fractional `y` are recorded as their own basis, separate from the location evidence.
- Splits. The parent ID is kept (it stays the first beat), and each child has a new ID. The ID maps record parent and child, the scene boundary, the source locator and the before and after values. The cast is copied across the split from the parent beat (none is added where the parent has none, and it stays a story-level lead, not a scene-by-scene list); transit stays blank until evidence supports it.
- Baseline and manifest. A pass starts from a pinned baseline (the git commit of the data) and a source manifest (which sources were searched and which were unavailable). The pool count is published from that same baseline. `unsourced after pass 2` is per field and is defined against that manifest.
- Rebuild checks. The build checks unique IDs, that parent and child references survive, and that no previously sourced field has changed.

**Text sources held for pass 2 (as at 14 Dec 2026).** These are epub and OCR text files kept in the working session, not in the repository:

- Doctor Who annuals, OCR text: 20 annuals (1966 to 1971 and 1973 to 1986; there is no 1972). OCR is noisy but reads comic lettering as well as prose.
- Novels (epub): Past Doctor Adventures 76, Eighth Doctor Adventures 74, New Adventures 61, Missing Adventures 33, and New Series Adventures 31 (numbers 1 to 22 and 34 to 42 only).
- Short stories (epub): 6 files (including Feast of the Stone, The Night after Hallowe'en, Snowfall, Blind Fury and two Steven Moffat pieces).

Stories without text in these sources, such as other BBC Books ranges, Target novelisations, Short Trips and Decalogs, go straight to the wiki, the planets list and the timeline. Lance Parkin's Ahistory is not used in this phase (The Dude holds volume 1 only and it is hard to scan; later phases may add it).

**No pilot; division of work (The Dude, 14 Dec 2026).** Pass 2 runs live. Once Chas and Clive have agreed the method, they divide the beats between them and run it. The novels, annuals and short stories are held by Clive only, are not committed to git (they stay out of the repository), and are checked first; Chas works on the stories that have no text and on the wiki, planets list and timeline checks, and reads back Clive's fills. The split is recorded in the PR for the pass.

# 8. Research Workflow & Evidence Standards
How candidate stories are researched, evidenced and prepared before anything reaches the `data/` files. Nothing in this section changes the production data, the master files or transit values, and nothing is merged without explicit owner approval.

### 8.1 Research CSV Conventions
* **Stable IDs:** original IDs and archived source files are never overwritten. A derived version records before and after values, the rule applied, and an audit line for every disposition change and order mapping.
* **Cross-media duplicates:** where a duplicate or adaptation is supported, the source IDs link to one retained story.
* **Child IDs:** created only when a split is supported by evidence. A parent and its children are never both plotted.
* **Personal-Timeline Anchor (`afterTV`):** each beat is anchored to a TV story in the Doctor's own timeline.
  * Keep the original `source_afterTV` and the derived personal placement in separate columns.
  * A beat with no defensible anchor is `Unanchored` (formerly `Undated`). This is a research-only label, and no anchor is invented.
  * `afterTV` is a research column and is not part of the production JSON schema.
* **Plot Scopes:**
  * Plot: `main`, `main: visited divergent world`, `variant`.
  * Review-only: `nonphysical review` (telepathy, dreams, projections, recaps, regression). These rows are kept in research and review views and are not plotted on the physical timeline (see 8.5, case C).
  * Non-plot: `non-plot (source retained)`, `non-plot (story parent)`.
  * A retained non-plot row keeps its source ID but is not plotted.

### 8.2 Evidence & Confidence Standard
* **Participation Basis:** separate confirmed direct participation (publisher synopsis or story text) from a title match, and from a bibliography or character-table listing. Exact versus fuzzy title match is not a confidence level.
* **Evidence Level:** individual visit, story-level, boxset-level, listing-level, or unverified. A boxset-level listing is not a confirmed visit.
* **Visited versus Mentioned:** record the visited location separately from a location that is only mentioned.
* **Three Confidences:** participation, date and location are recorded separately. Evidence for one does not raise the others.
* **Sources:** give the exact URL or file path and, for repository inputs, the pinned commit and the file SHA256.

### 8.3 Research Readiness Gates
Per-Doctor status is reported as gates passed out of ten. It measures research readiness, not verified dates, and it is not a merge or production approval. Partial progress on a gate does not pass it.

| Gate | Meaning |
| :--- | :--- |
| **1** | Pinned source and baseline inventory readback |
| **2** | Source-ID disposition inventory (all unique source IDs covered) |
| **3** | Candidate match and duplicate adjudication |
| **4** | Physical participation evidence and scope |
| **5** | Date and proxy evidence |
| **6** | Coordinate and transport safeguards |
| **7** | Cast evidence |
| **8** | Personal ordering, Season 6B or equivalent blocks, and owner rulings |
| **9** | Field audit and original-ID readback |
| **10** | Integrated candidate, partition and validation |

**How gates are read (confirmed by The Dude, 11 Dec 2026).**
* **Bounded unknowns.** A bounded, documented unknown can satisfy a research gate. It never satisfies production. Verification, coordinates and visit status are separate from the gate.
* **Location.** Location coverage (a place class for every row), coordinate precision (no invented coordinates) and visit status (whether the Doctor's visit is independently established) are three separate things. A row can have a stated or inferred place with no coordinates and an unverified visit.
* **Dates.** Keep three kinds of date in separate fields: the narrative date stated by the story, an inferred date (a reasoned deduction, labelled INFERRED) and the publication proxy (a display fallback, never narrative). See 8.5 and 8.7.
* **Multi-Doctor evidence** is reused only for that Doctor's own scene, never to place another Doctor.
* **Reporting.** Report ten-gate readiness and location and date coverage separately, each with its denominator. For example, 168 source records with a location are not 168 validated visits. Coverage is not verification, and a gate is not passed on coverage alone.
* **Gate 7 (cast)** follows the cast rules in 3.5 section 4.
* **Gate 8 (ordering)** passes structurally when every row is placed in a cohort window, the Season 6B block or the unspecific band (7.2). Owner rulings and Season 6B placements are recorded as rulings, not as independent chronology.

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
* **Promotion:** only under the evidence standard in 8.2 and the beat rules in 5.3. Promotion adds a new beat and leaves the register row in place, marked `promoted`.

### 8.5 Placing Stories with Thin Evidence
Every plot candidate needs a location, a date and a place in the Doctor's own timeline. Retained non-plot source rows do not. When the source gives little, deduce what the evidence supports, label anything that is only a proxy, and say what would settle it. Keep three questions separate: whether the Doctor took part, where and when the story is set, and where it falls in the Doctor's personal order.

* **A. A Published Story with Thin Metadata:** the Doctor's participation must itself be independently supported (8.2). Where there is a complete, story-specific cast list with a credit that explicitly names the Doctor role, that is proof of his presence somewhere in the story under the owner's ruling (The Dude, 12 Dec 2026). 8.5 C still governs whether that occurrence is physical and supports the particular plot beat: a cameo may qualify if scene evidence supports it, whereas a recap or projection keeps its nonphysical disposition. If the cast list is complete and story-specific and does not name the Doctor, that is usually proof of absence; an omission from a partial or boxset-level list leaves presence unknown. The main exceptions are Companion Chronicles, narrated audiobooks and the Doctor Chronicles ranges (see D) (The Dude, 12 Dec 2026).
  * **Personal order:** a cohort window (the span of the Doctor's own timeline in which a companion line-up travels) constrains personal order only. It says nothing about the calendar year, because the same crew can travel from ancient Rome to the distant future. Mark the order inside the window as not exact.
  * **Year:** use a midpoint only between defensible calendar anchors relevant to the story's actual setting, written with a "~" in `yearLabel` and flagged `year-placeholder` or `year-interpolated`. Otherwise, if no other information can be found, use a labelled proxy year (The Dude, 11 Dec 2026); if information can be found, proceed with the best-supported suggestion. A proxy is a proposed fallback display candidate. It is never narrative, never verified, and never used to date another row. Keep the narrative date, the inferred date and the publication proxy in separate fields. For contemporary Earth with no past or future indication, a story is often set within a year or so of its publication. This is a bearing, labelled as such, not a ruling.
  * **Band and `y`:** use the middle of a band or region (3.2.1) only after the band has been inferred from the story's setting. Never infer a band from the companion cohort.
  * **Stacking:** offsets used to separate stories in one place are for presentation and order only. They are labelled, deterministic, never presented as evidence, and never move a coordinate across a band boundary.
  * Record a low `confidence` and state in `sourceNote` what the placement rests on and what would settle it.
* **B. A Mention with No Story:** do not plot it. Record it in the mentions register (8.4).
* **C. Unproven or Non-Physical Presence:** keep the source row with its scope label and do not plot it. Preserve the difference between a known non-physical appearance (a dream, telepathy, projection, recap, regression) and unknown participation. Plot only when a synopsis or story text establishes direct presence. Direct presence settles participation only; date and location confidence are not resolved by it.
* **D. Companion Chronicles, Narrated Audiobooks and the Doctor Chronicles (The Dude, 12 Dec 2026):** the format is usually a companion narrating an adventure with the Doctor, and the Doctor's actor is often not in the cast list. For these releases, the lack of the Doctor from the cast list is not evidence that he was absent. The same applies to Big Finish's Doctor Chronicles ranges (the Ninth Doctor Chronicles, Tenth Doctor Chronicles, Eleventh Doctor Chronicles and so on), which mix narrated stories with framing devices and alternate actors playing the Doctor, so a cast list is not a reliable test of presence there either.
  * **Presence:** treat the Doctor as present in the main narrative unless the text says he is absent (a Doctor explicitly absent, or "the Doctor has gone", keeps the hold). The convention is an assumption. It permits provisional research inclusion only, recorded at low confidence with the flag `cc-convention`. It does not supply the confirmed participation required by 8.2 or the normal plotting rule in 8.5 C: confirmed presence still needs a synopsis or the story text, and the row is upgraded when it establishes participation. Releasing a hold by analogy with a case the owner has settled is allowed, at low confidence and flagged.
  * **Time and place:** where the metadata is ambiguous, the framing device is usually vague or brief, so any time or place given is normally that of the main narrative. Do not plot the frame as its own beat by default. This default applies only to ambiguous metadata: an explicit frame anchor keeps its own scope.
  * **Exception:** the frame gets its own beat when it is significant or cross-linked, for example when it links to other stories or shows a major event in a main character's life (the death of Leela in *The Time Vampire*). Whether it then splits is decided by 5.3, not automatically: the frame, the main narrative, or an earlier or later visit becomes its own beat only with scene-level presence of the Doctor and a split criterion from 5.3 (a different planet, time period or spatial band). A significant frame in which only the companion appears can use the companion-only exception in 5.3 (see 3.5, section 3), and this does not imply the Doctor's presence in that beat. Each beat goes in the file of the Doctor who appears in it, or of the Doctor whose companion it follows.
  * **Relative dates:** a date given only relatively ("more than fifty years earlier", "after 7382") is not a year. Give a placeholder year, flag it `year-placeholder`, and record the relation and the bound in the date basis.
  * **Elapsed time is not body age:** when a story uses ageing or time dilation, work out how long a person was actually there from the text (Leela ages a year a day but is imprisoned for under a year). Do not use apparent age to space beats.
  * **Placeholder order and narrative order are recorded separately.** Do not use the lack of time-travel evidence as a reason to place beats close together. Where a placeholder year is needed and the page shows no travel or gap, a nearby placeholder is allowed, labelled as a placeholder and not as narrative order.
* **Reviewing and Promoting:**
  * Give each thin-evidence row a `last_reviewed` date and a short note of what evidence would settle it (a publisher synopsis, a named location, a cast list, a dated reference).
  * A row moves up in participation, date or location confidence only on evidence for that one. A title match, bibliography listing or boxset-level listing is not direct-participation evidence.
  * A thin placement is never evidence for another row. A proxy or neighbouring year may date a neighbouring story only as the absolute lowest priority, when no other evidence exists, tagged `year-chained` (3.1, 3.5 section 7). It is a plotting fallback, not evidence. It is never used as evidence for a row that has its own dating evidence, and a chained year never dates another row.

### 8.6 Research Method: Research First, Then Deduce
This is the plan agreed with The Dude (11 Dec 2026). Do a whole bunch of research and find out what can be found. When that reaches the point of diminishing returns, switch to deductions and reasonable assumptions. Once every beat of a Doctor has a location and a date, move on to the next Doctor. Patterns across Doctors are expected to emerge as the data grows, so write them down.

**Priorities.** The app cannot draw a beat that has no time or place. The order of importance is: (1) the Doctor is present, (2) which Doctor, (3) location, (4) date, (5) cast, (6) placement in the Doctor's timeline.

**Evidence ladder** (use the highest rung that applies, and record which one):
1. A story or publisher page was read.
2. A secondary synopsis, review or listing.
3. Tags or a setting box only.
4. Bearings from neighbours: the same title for other Doctors, other stories in the same anthology, or the stories before and after.
5. Title or name cues (human or alien names, Earth or off-world words).
6. A labelled proxy year (publication year, or the contemporary-Earth bearing in 8.5).
7. Unknown, written down as unknown.

**First pass: usable and plausible (The Dude, 12 Dec 2026).** After the Doctor's presence is established, the first priority for each story is a usable, plausible location and date. Treat the story as one beat unless the story itself points to several places or dates; if it does, apply the beat-splitting rules (5.3), which decide whether it splits (several places or dates are a trigger to apply 5.3, not an automatic split; same-band and same-period locations, mentions and companion-only travel stay excluded except under the existing companion-worldline rules, and any TARDIS or time travel still splits). If nothing suggests multiple places or dates, do not split it at this stage and move on. Preserve existing IDs, source rows and personal-order overrides, and do not collapse existing beats by default. Where a reasonable inference is available and nothing contradicts it, record it (INFERRED, or owner-accepted where the owner has ruled) and move on: the lack of an explicit statement is not a reason for more checking, and a further check is only worth making if it is material to placement, participation, identity, cast, transit or a known contradiction. Refinement is a later pass.

**Transit defaults (The Dude, 12 Dec 2026).** These are owner-authorised, inferred display defaults for when no evidence exists. They are not established arrival modes and never evidence, and real transit evidence overrides them: keep explicit `stationary`, `scoop`, `eddy`, `variant`, `origin` and `space` values and any existing transit evidence, and log the default's provenance per ID. A single-beat story defaults to the TARDIS (`vortex`); this is an owner heuristic that the TARDIS is the usual method. The exception is the Third Doctor era, which is mostly `local` early on, with TARDIS use rising as the era goes on (1974 is the late end). Judge early or late by the Doctor's personal era and exile context, not by the narrative calendar year. In a multi-beat story the first beat also defaults to the TARDIS (`vortex`), except in the early Third Doctor era, where the `local` default applies to the first beat too. Each later beat is slightly more likely to be `local` than any other method, but only slightly: a weak tie-breaker, not automatic.

**Stop rule.** Stop researching a batch when two passes each settle fewer than about one row in ten, or when every remaining row needs a page that cannot be reached, or when no held source has a setting. Then ask the owner once, in one consolidated list, for the pages that would help, and deduce the rest. A failed search or fetch is not a negative (8.7).

**Deductions.**
* Make reasonable deductions from titles, plot, name cues and neighbouring stories wherever nothing contradicts them. Do not leave a row blank when a reasonable deduction exists.
* Label every deduction INFERRED, and mark where it came from: LISTING-DERIVED (a listing synopsis), candidate accepted (owner), or PLACEHOLDER (owner-authorised, for a story with no setting information at all, class `placeholder_unnamed_setting`). A deduction is never promoted to verified.
* Neighbouring stories are bearings only. They are never applied as evidence for a row.
* Candidate settings put to the owner and accepted become owner-accepted values, labelled as such. A multi-dimension or vortex setting is a valid place class (`extra_dimensional_or_vortex`); a TARDIS interior is `tardis_internal`.
* Location classes used in research: stated place, space or planet unnamed, extra-dimensional or vortex, page tag only, TARDIS internal, placeholder and, only until researched, unknown. Transport may stay unknown where nothing is established. A TARDIS use on a page shows the TARDIS was there, not how the Doctor arrived. Coordinates are never invented.
* Record where each row's information came from so a deduction can be replaced when evidence arrives.
* Where the story text or a reliable page contradicts a stored value, the text takes precedence (The Dude, 12 Dec 2026). There is no single consistent answer for unit dating, so a stored value is not a reason to override the text.
* **Third Doctor UNIT-era dating (The Dude, 12 Dec 2026).** A plotted 1972 labelled "Third Doctor UNIT-era bearing" means a 1970 to 1975 window with a midpoint plotted, not a date. Companions and UNIT staff narrow it. Liz Shaw working for UNIT and the Doctor means 1970 (Spearhead from Space is taken as January 1970; she leaves after Inferno). Jo Grant worked with UNIT only in 1971 to 1973 and did not return for decades, so a Jo Grant story is 1971 to 1973. The Doctor met Sarah Jane in 1974, so a Sarah Jane story is 1974 or later. The Brigadier, Sergeant Benton, Mike Yates and Kate Stewart rarely if ever travel in time, so a story on their biography pages is dated by its position on the page: the order of the stories is the order they occur, giving relative dating, and the page order is kept as small decimals on the plotted year, which are ordering only and not dates. Time travel is shown on the page and set aside (for example Hiccup in Time, 1539; The Wages of Sin, 1916). A story in which the companion is outside the UNIT period (Liz a Cambridge student before 1970, or after she left UNIT) is not dated this way. All of it is a lead from a wiki page, not a story read, and a story text that contradicts it wins.
* Check a phrase against the page that explains its mechanism before recording a number from it (a wiki line saying "kept alive for hundreds of years" was a loose summary). Where two pages disagree or read oddly, note the oddity and do not reconcile it by guessing.

### 8.7 Evidence Handling and Checking
* **Pages the owner supplies** are read directly and recorded as "page supplied by The Dude as an attachment".
* **A failed search or fetch is not a negative.** Record it as not found and carry the participation or setting hold forward.
* **Rulings relayed by a colleague** are recorded as relayed until the owner confirms them directly. Owner rulings are dated, and a superseded ruling is kept in the research history, not deleted.
* **Independent readback.** Research files are checked by a second person against the files and the sources. New versions are written as new files and older versions are never overwritten.
* **AI-assisted leads (for example Gemini with web search).** An answer from an AI tool is a lead, not a source. Record the answer raw, with the tool, the model and the date. Check each cited URL, because a cited page can be wrong (a Gemini answer for *The Houseguest* cited the wrong Big Finish release number). Record corrected provenance in a separate file and keep the raw lead unchanged. Test the tool on a story whose answer is already known before relying on it, and expect it to be confidently wrong without web search. If the owner says to assume an AI lead is accurate, apply it as an owner-accepted working assumption, labelled, and keep unknowns unknown (for example, a lead that says "no companions" does not establish `Solo`). Paid search credit is used only when other options are exhausted.

### 8.7a Compiling the Planets-Visited Table (The Dude, 12 Dec 2026)
A planets-visited CSV (`Doctor,Planet,Story,Date,Type`) records every named planet a Doctor has been on, apart from Earth and Gallifrey. The first version is `exchanges/all_doctors_first_pass/planets_visited_high_confidence_v4.csv`, built by `build_planets_visited_v1.py` from the Tardis Wiki planet pages plus the mention pass.

* **Source and authority:** the Tardis Wiki planets lists are authoritative. A page in "Planets visited by the Nth Doctor" means that Doctor was on that planet in the cited story (The Dude, 12 Dec 2026). One row per Doctor per planet. If the Doctor visited several times, the stories and dates go in one row, separated by "; ".
* **Story:** only cited stories that match a title in that Doctor's own beats or first-pass rows. A cited story that belongs to another Doctor is left out of this Doctor's row. Titles are matched after stripping punctuation and a trailing bracket. Check the citation parser against titles with brackets or parts, for example "(part one)", which truncated a citation once.
* **Date:** only when a stored production TV beat for that story and Doctor has a location naming the planet, and the stored year label is not approximate, relative, inferred or a placeholder. Everything else is blank. A planet with several stories shows only the dates that could be pinned down, so a date may not cover every listed story.
* **Type:** `human` (known space), `alien` (far-out wild space), `pocket universe` (E-Space), `gallifrey` or `unknown`, using the definitions in 3.2.2 (permanent human presence, reach of a human-led organisation, or close enough to humans, versus other galaxies and dimensions, no human link, or accidental or cut-off settlers). One class per planet: alien once means alien always, taken across all Doctors and stories. Classify from the page text, then check the highest-use planets by hand. Where a planet is reclassified as human, any story placed there with a placeholder year takes the human distance floor (3.2.2 section 4); a stated date is never moved.
* **Unnamed planets:** a page for an unnamed planet (a title such as "Planet (Story)") is recorded as `alien planet` or `unknown planet`, and only when a story matches (two of Doctor, story, date).
* **Incarnation unknown:** pages in "Planets visited by the Doctor" (no incarnation) give a mention row. The cited story's own Doctor is the latest possible visitor, so the row reads "-13th Doctor" for a mention in a Thirteenth Doctor story (it means the 13th Doctor or an earlier incarnation). Story and Date are blank on these rows. If a source says an incarnation never visited, the row reads "3rd-10th Doctor" (none exist so far). Pages that cite only unmatched sources (the TARDIS Cam webcasts, games with no incarnation) are left out.
* **Excluded:** Earth, Gallifrey, and pages with no matched Doctor, story or incarnation. A story set in a spin-off range is held for the spin-offs file (for example *Beneath the Viscoid*, a War Master story).
* **Rebuild:** every change is a new version of the file. The script, the leads CSV and the applied-changes log stay beside it, and the README records each ruling.

### 8.8 Decisions & Pending Items
**Decided (owner, 11 Dec 2026). The guide is updated; no data has been migrated.**
* **Multi-Doctor rules (3.5) govern**, including the friends and foes columns (everyone from `cast_list.csv` physically with the Doctor in that beat). The legacy `companions` column is historical and is replaced by friends and foes pending migration approval and tagging antagonists with the lead Doctor. The Tardis wiki list is the primary guide for multi-Doctor stories, not a mandatory test.
* **Chained years** are allowed as the absolute lowest dating priority, tagged `year-chained`. Thin multi-Doctor stories get a beat only for Doctors whose presence is supported.
* **Transit vocabulary:** `origin`, `vortex`, `local`, `space`, `stationary`, `scoop` (with `summons` merged in), `eddy`, `variant` (5.2).
* **Dalek chronology:** *The Daleks* is set at 1260 (see "Daleks" in section 7).
* **UNIT dating:** the early to mid 1970s pattern, flagged `unit-date`, overriding the 1980s intention (7.3). It applies to the Second Doctor's *The Web of Fear* and *The Invasion* (7.2).
* **Mentions** of places, events, people and species are stored in the register, not plotted (8.4).
* **Research method (11 Dec 2026):** research first, then deduce, then move to the next Doctor once every beat has a location and a date (8.6). Deductions are labelled and never promoted to verified. Bounded unknowns satisfy a research gate but not production (8.3).
* **Cast across a story (12 Dec 2026):** the story cast is carried across all of that Doctor's beats in the story unless contradicted (3.5 section 4).
* **Season 6B (11 Dec 2026):** all remaining multi-Doctor stories with the Second Doctor present go in the Season 6B block (7.2). Stories with no named companion go in the unspecific band.
* **Proxy years (11 Dec 2026):** if nothing else can be found, use a labelled proxy year; otherwise proceed with the best-supported suggestion (8.5).

**Pending.**
* **Spatial range versus floor rule:** 3.2 and 5.2 give `y` as `-3.9` to `13.9`, but `Math.floor(y)` for a value below `-3` is `-4`, which is not a listed band. 258 beats in the current data files are below `-3`. The owner needs to decide which governs, and the app's behaviour for these values needs checking. No coordinates are edited meanwhile.
* **Transit data:** stored values such as `summons` or `ship` have not been migrated, and the wider transit review (eddy, blank transits) is deferred.
* **Replacement UNIT dates** for *The Web of Fear* and *The Invasion* are not established, so their current dates stand.
* **Dalek data:** the 1260 anchor is not yet applied to Dalek stories in the data files.
* **Categories (decided, not yet applied):** `short` now means short text stories and `mini` means short screen episodes under 15 minutes (5.2.1). The app needs a button for each and the data needs migrating.
* **Animations (decided):** animations follow the length rule, measured on the whole story and not per episode. Under 15 minutes in total is `mini`, and longer is `tv`. *The Infinite Quest* is `tv`. Exactly 15 minutes is `tv` under a strict under-15 rule. Stored data is not migrated by this guide.
* **Legacy research queue:** the original research notes from the old guide tail are kept verbatim in `docs/legacy_research_queue.md` (Wink, The Union, Legacy of Blood, Dust Devil, *Collision Course*, *Daleks Invade Zaos* and the other unresolved comics). Resolve each against the research exchanges before acting.
* **Axis bounds (pending):** these are three different limits. The plot bounds are `MIN_SPACE_Y = -4.0` and `MAX_SPACE_Y = 14.2` (3.2). The anchor slider runs `-4.0` to `14.0` (2.1). The data range for `y` is `-3.9` to `13.9` (5.2). The y-range ruling above decides whether they stay as they are.
* **Friends and foes (decided, not yet applied):** the `companions` column is to be split into `friends` and `foes`. The Master is always a foe and K9 is always a friend. Still to do: add a side to every `cast_list.csv` character (owner to rule on vehicles and anyone who is neither), change the app, and migrate the data. The existing `companions` values stay until then.
* **Low-confidence display:** whether such beats should be drawn differently in the app would change the app and the data schema, so it is an owner choice and is not part of this guide.

**Refinement of the Massacre interlude (The Dude, 14 Dec 2026 15:28).** The Three Doctors scenes (MD-1-S10, the MD-1-S10/r229First time-eddy rows and the V2-FIRSTD-0230 novelisation) sit before the Massacre interlude, so they are no longer moved and return to their old place. The Day of the Doctor rows (MD-1-50th, MD-1-50th/r310First) go to the very end of the moved block (the build orders moved beats by the moves file's row order). The remaining moved blank-cast beats were checked against the wiki pages: where the infobox or Cast/Characters/Individuals list links a First Doctor companion (Susan, Ian, Barbara, Vicki, Steven, Katarina, Sara Kingdom, Dodo, Polly, Ben) the story is not solo and is moved out. The check is `first_doctor_interlude_companion_check_v1.csv` (read by `first_doctor_interlude_select.py`); 16 beats moved out, plus the 3 Three Doctors rows; the five Twice Upon a Time beats were kept by judgement (the wiki cast names Ben and Polly, but the First Doctor is alone in those scenes). 143 beats now move; 42 beats have no wiki page, so they stay on the blank-cast rule. Page-level cast is not scene-level, so a few moved-out stories may only have a companion cameo.

**Eighth Doctor chronology: Timeline A and Timeline B (The Dude, 14 Dec 2026 15:45).** `doctor_08.json` is now ordered as the shared opening (TV movie, The Novel of the Film, The Eight Doctors, The Dying Days: 9 beats), then the Timeline A block (190 beats, ending with The Gallifrey Chronicles and then The Curse of Fatal Death), then the Timeline B trunk (373 beats, ending with The Night of the Doctor). Classification is `eighth_timeline_select.py` to `eighth_timeline_v1.csv` (each beat has the rule used), applied in `build_v2.py`: `v2.eighthTimeline`, `v2.eighthTimelineRule`, flag `eighth-timeline-A`/`-B`, and `v2.masterOrderBeforeTimelineSplit`; `masterOrder` is renumbered, relative order inside each block is the old order. Rules used, in order: shared list; Sometime Never, The Gallifrey Chronicles, Scream of the Shalka, The Curse of Fatal Death are A; Death Comes to Time stays B with an "unclear" note; Shada and The Night of the Doctor are B; novel-line companion (Fitz, Anji, Trix, Sam, Izzy, Compassion) is A unless the text refers to the Time War, then B; EDA is A; Big Finish/audio is B; otherwise the wiki release year (before 2005 A, 2005 or later B), then the DWM issue number (before about 350 A); with no clue, the eyespider guide decides (The Dude, 14 Dec 2026 15:55): eyespider's own sequence is the master order (7.52), so the beat takes the timeline of its nearest classified neighbours before and after it (53 beats placed this way, where both neighbours agree). 7 beats whose two neighbours differ (Half Human, The Colour of Monsters, Gallifrey: A Rough Guide, Sleeping Beauty, Best Seller, Nettles, Transmission Ends) take the neighbour before and are marked "unclear: neighbours differ, check". `branchId` is NOT changed (legacy `8th-eda` stays; no migration to `eighth-A`). The Taking of Planet 5 is Timeline A: it is the War in Heaven (Faction Paradox), which is not the Time War and sits on a different timeline (The Dude, 14 Dec 2026 15:57), so the old location label "Time War Preview" is not counted as a Time War reference; no beat is currently kept in B by the Time War exception, and every legacy `8th-eda` beat is in A. Scene/footnote beats are classified on their own and are not forced to follow their parent story. Beat IDs, row labels, dates, locations and cast are unchanged. The Timeline A list goes to The Dude for review (guide rule 10).

**Timeline A in the viewer and in Zoom (The Dude, 14 Dec 2026 16:20).** All 190 Timeline A beats in `doctor_08.json` now carry `branchId = eighth-A` (replacing the legacy `8th-eda`; the old value is kept in `v2.legacyBranchId`), and the first one carries `branchFromId = VNA-61Bb` (The Dying Days part 2, the last beat of the shared opening, which is where the two timelines diverge; the guide's "TV movie anchor" is the start of the shared opening). In the main plot Timeline A is a dashed branch from that beat and Timeline B is the trunk. Zoom plays a branch like this: the trunk up to the divergence beat, then the whole of Timeline A, then a hop-back frame (the divergence beat again, titled "Hop back to the divergence"), then Timeline B. The rule is general: any `branchId` ending in `-` and a capital letter (for example `eighth-A`, or a future `fourth-B`) is a timeline branch and plays this way, with the `branchFromId` of its first beat as the divergence point; other branch IDs (`73yards`, `wishworld`) still stay out of Zoom. Alternate-timeline (variant) beats of a timeline branch are included in Zoom. Test: `tests/test_zoom_branches.py`.


## Interface upgrade (draft — Chas)

Portrait assets: place PNG/JPEG/WebP/GIF files in `assets/portraits/` and list filenames in `manifest.json` (JSON array). Match graph character names, e.g. `1st Doctor.png`. Serve over HTTP; local file picker in Debug remains available. Normal and Zoom share cached images; normal portraits currently appear on selected, hovered and regeneration nodes. Zoom starts at the selected eligible beat, hides line width, expands speed to 15×, and uses Embiggen for independent node/text scale. Labels default on, shared across modes; normal graph uses visible candidate budgets and collision checks, selected label first. Friends and Foes controls are separate. AUTO/KEY/ALL modes are available alongside the label toggle. Zoom actor labels use bounded collision checks and the current beat title is drawn last. Friends match friend/legacy companion fields rather than foes or notes. Run `python tools/build_portrait_manifest.py` after adding images; browser startup loads the generated list. Browser/performance regression tests remain pending; normal portraits are limited to selected/hovered/regeneration nodes. No story JSON changes.

**Pass 4: story-by-story cast check and split candidates (The Dude, 14 Dec 2026 17:06).** `p4_story_analysis.py` checks the cast of every non-footnote beat (7,184) against the matched wiki page (infobox companions, featuring, main character, enemy) and the story text (name counts of 8 or more), using the cast list and the usual prior (a friend must already appear for that Doctor group at least twice). Result in `cast_verify_v1.csv`: 2,004 beats confirmed (all listed names supported), 48 of them where the wiki names more people than the beat lists, 40 partly supported, 14 where the listed names are not in the sources (mostly stories where only the Master is listed and the wiki also names the companions), 134 listed with no source to check, 3,703 blank with no source (cast stays unknown), and 1,263 blank beats that now have a source. Those 1,263 are filled through `pass2_cast_v1.csv` (1,239 from the wiki infobox, 21 from the story text, 3 copied from a sibling beat of the same story, the "duplicate across beats as before" rule; there is no contradicting information for any of them). Existing cast is never overwritten; "wiki names more" and "not supported" rows are proposals in the CSV only. All fills are story-level leads, not scene-checked; rows on Doctors 9 and later, spin-offs and variants carry the Chas-row note. Beats with cast: 2,241 before, 3,504 after. `p4_split_candidates.py` writes `split_candidates_v2.csv`: stories whose wiki setting has more segments or years than the data has beats (228 strong, 525 weak). It is a proposal list only: no beat was split, because each split needs its own date, location and cast ruling.

**Target Novelisations, Writer's Tale and pass 5 splits (The Dude, 14 Dec 2026 17:35).** (1) The 156 Target Novelisation epubs were converted to text under `private_text_sources/target/` (outside git, copyright; never commit) and wired into `textfiles()` in `p2_pool.py` with a title map for books whose title differs from the TV story (The Abom = The Abominable Snowmen, The Cave Monsters = Doctor Who and the Silurians, The Zarbi = The Web Planet, and so on). All 156 match a data title. Known unreliable parts (The Dude): the start of The Mind Robber (Vesuvius), the ending of The Tenth Planet, and the Earth-based scenes of the first Dalek story are apocryphal; the wiki wins wherever it contradicts a novelisation, and those three are not used for dates or places. (2) Statistics: place-name text context (`tools/name_species_text_context.py`, 318 places with 3 or more mentions) separates human from alien places no better than chance (AUC 0.60; the earlier description and category model is 0.97 on the same places and adding the text changes nothing); person-name statistics are unchanged because the texts carry no species labels. (3) Dates: of 122 story-level checks on the novelisations, 44 agree with the existing date, 2 disagree (Paradise Towers: text 5673 on 3 mentions against existing 2850; the wiki says only "the 21st century"; existing kept, left for The Dude), the rest held. Locations: no safe change (conflicts are minor places such as London or Mars). Cast: 47 more blank beats filled, plus 7 beats where the wiki page and the text both name an extra character (Earthshock adds Adric and Nyssa, Vengeance on Varos adds Sil, and so on; `cast_additions_v1.csv`). (4) Chas rows: the pass 2 fills made on Chas's behalf were double-checked against a second source where one exists: 195 location fills (188 agree with the story text), 44 cast fills (39 fully supported, the 5 others are Empire of Death, whose text file is the Fifth Doctor novel), 1 date fill; the other fills have no second source (audio, comic and TV without text). A companion-based date estimate was tested and rejected (17% to 41% within 5 years). (5) Strong split candidates, 15th Doctor back to the 1st: `p5_splits.py` turns the wiki setting into one segment per place and year (place must be in the gazetteer, year found in the segment, not BC, not alternate or dream), skips multi-Doctor, scene, embedded and cross-Doctor rows, and writes `split_beats_v1.json` (70 new beats for 52 stories) and 36 host fills; `build_v2.py` inserts each new beat `SPL-<host id>-<n>` straight after its host, copying cast, era, flags and branch from the host, with status "pass 5 split: fan wiki". 175 of the 228 strong candidates were not split: 85 are scene, embedded or cross-Doctor rows, 90 have fewer than two segments with a gazetteer place and a year.

## Title-collision audit (Doctor and medium), 14 Dec 2026 17:55

Empire of Death exists as a 5th Doctor novel (PDA-63) and a 15th Doctor TV story. Checked: the five 15th Doctor TV beats (310b1 to 310b4b) take nothing from the novel text; their cast comes from the TV wiki page. All 272 beats using story-text values and every fan-wiki fill and cast row were then checked for a page or text of a different Doctor with the same title. Ten wrong matches were removed (list in `title_collision_fixes_v1.csv`); the beats fall back to their earlier value. Multi-Doctor stories (Eight Doctors, Five Doctors, Three Doctors, Two Doctors) are the same work in every row, so they were left.

## Pass 6: monsters and four new cast names (The Dude, 14 Dec 2026 18:09)

The Dude asked for The Mara, The Black Guardian, The White Guardian and Sutekh in the cast list, and for a "monsters" category recorded per beat: Daleks, Cybermen, Cyberleader, Ice Warriors, Draconians, Sontarans (written "sonatarans"; read as Sontarans), Rutans, Silurians, Sea Devils, Zarbi, Zygons, The Silence, Weeping Angels, Mechanoids, Time Lords (the group only; named Time Lords such as the Master, Romana and the Doctors are excluded), Judoon, Vampires, Ogrons, Faction Paradox. **Monsters are data only and are never used for beat splitting.** `docs/cast_list.csv` has the four names (Mara, Black Guardian, Sutekh as Recurring Adversary; White Guardian as Recurring Ally) and the 19 monsters as role "Monster" (`p2_cast.py` skips that role).

Method (`p6_cache.py`, `p6_scene_analysis.py`; run from the repo root, `GL_REPO` set). Sources per beat: wiki infobox enemy/featuring/characters; wiki Characters section; wiki plot paragraphs; wiki publisher's summary; Doctor biography paragraphs (Doctor-specific, via the story links in each paragraph); story text (novels, annuals, Target novelisations); the beat's own title, cast and notes. Every source is matched to the right Doctor and medium: comics and games never take text; an audio beat takes a prose text only as a flagged adaptation of the same Doctor; a TV beat takes the wiki novelisation page or Target text of the same Doctor only (so the 15th Doctor TV Empire of Death never reads the 5th Doctor novel).

Scene level: a beat with a scene label or sibling beats looks for the plot paragraphs and text lines naming its place words (or, for a multi-Doctor row, its Doctor); monsters are then counted only in those segments. If the scene cannot be located the beat is "story level" (union over the whole story). A beat with no source of its own copies the story-level tags of sibling beats of the same story and Doctor ("copied from a sibling"). A beat with no wiki plot, biography paragraph or text is marked "not analysed", which is different from "none appear". Thresholds: a plot, biography, infobox or beat-field mention counts; story text needs 3 mentions (4 for Time Lords, Vampires, The Silence and The Mara, one fewer inside a located scene). Time Lords counts the group (plural, Time Ladies, High Council, Lord President, Panopticon, Gallifreyans); the singular "Time Lord" is ignored because it is the Doctor or the Master. "The Silence" needs the capitalised phrase or "Silents"; "The Mara" needs "the Mara".

Output: `scene_analysis_v1.csv` (every beat: scope, sources read, monsters, evidence counts, whether analysed), `pass6_monsters_v1.csv`, `pass6_cast_additions_v1.csv`. `build_v2.py` writes beat field `monsters` (semicolon list), `v2.monstersBasis`, `v2.sceneAnalysis` on every beat, and appends the new cast names to friends/foes (`v2.pass6Cast`); Doctors 9+, spin-offs and variants carry the Chas-row note. These are leads from the wiki and texts, not scene-verified by eye.
## The 100 least-trusted beats checked against outside sources (14 Dec 2026)

The Dude asked for the 100 data points we trust least to be searched against external sources. Method: beats whose date is interpolated or inferred AND whose location is inferred or placeholder AND with no cast (score 7 of 7; 1,042 beats tie), excluding multi-Doctor rows, footnotes and scene rows; 100 taken, spread across the Doctor files in proportion. Each was looked up on the live Tardis Wiki (page text, which can be fuller than the dump infobox), with web search where no wiki page was found. Result in `least_confidence_100_external_v1.csv`: 17 with an in-story date or year, 15 with a period only, 40 with a location only, 28 nothing usable (stub pages, titles with no page found, or items that are not stories). Research only: no data file was changed; fills would go through `beat_corrections_v1.csv` or pass 2 only on The Dude's say.

**Applied (The Dude authorised, 14 Dec 2026).** 15 date fills and 18 location fills from this check went into `pass2_fills_v1.csv` (source `outside source (web)`, level 4, old values replaced through the normal pass 2 route, so the previous inferred value is no longer shown). Dates: Hornet's Nest 4 (1039), The Bridge Master (early 14th century, 1310 stand-in), The Lovecraft Invasion (Jan 1937), Escape to Penhaxico (early 2009), Attack of the Mange Mites! (2050), For Tonight We Might Die (12-14 Oct 2016), The Naked Truth (18 Nov 2011), Ghost Machine (2007), End of Days (2007-2010, 2008 stand-in), The Medusa Effect (2594), Return to the Fractured Planet (2596), Imaginary Enemies (1990s, 1995 stand-in), Warsmith (1943), Bessie Come Home (2021), Now Is the New Dark (2010s, 2015 stand-in). Not applied: The Frozen (two settings, 5113 and 1814, one beat), Beyond the Sun (no year found). Locations used the gazetteer or its Earth rules; places the gazetteer cannot band (fictional or mixed settings) were left open. Only 26 beats changed in `data/*.json`; audit 0 problems, no unaccounted IDs, app loads with no errors, four tests pass.

## Distance and travel-time references (side quest, 14 Dec 2026)

The Dude asked for every reference to a distance or travel time from Earth, the solar system or a known astronomical point. `dist_scan.py` scanned the Tardis Wiki plot, blurb and infobox text (6,592 story pages), the novels, Target novelisations, short stories and annuals held privately, and the beat fields. It keeps a number-plus-unit hit only when a named anchor (Earth, Sol, a planet, Proxima or Alpha Centauri, Sirius, Betelgeuse, Orion, Andromeda, the Magellanic Clouds, the Milky Way, Gallifrey, Skaro, Mondas, a black hole, the TARDIS) sits within about 160 characters. `distance_references_v1.csv` first held 356 rows; at The Dude's instruction (14 Dec 2026) every row with Gallifrey or Kasterborous as an anchor was dropped, leaving the rows counted in the PR. Facts only: no quoted private text. The anchor is a nearby word, not proof that the number measures distance from it, so read the story before using a row. The beat fields hold almost no numbers: the dataset records distance as a band scale in `y` (band 6 Earth, 8 Moon, 9 inner planets, 10 outer planets, 11 human space, 12 alien worlds, 13 Gallifrey, negative bands for pocket universes and the Vortex), not as light years.

**Scene gap check (The Dude, 14 Dec 2026).** `pass6_scene_gaps_v1.csv` lists every monster or new cast name that is tagged on an earlier and a later beat of the same story but not on a beat between them, for the 101 multi-beat stories that have scene-located beats: 24 gaps in 13 stories. Nothing was removed. A name comes off a beat only when someone confirms it is not in that beat (The Dude's rule), and a name is added where confirmed present.

**Ruling: Logopolis visions (The Dude, 14 Dec 2026).** Daleks, Cybermen (and Cyberleader) and the two Guardians appear in Logopolis only as a vision, so they do not count. They are removed from every Logopolis beat through `pass6_exclusions_v1.csv`, read by the pass 6 step in `build_v2.py` (3 beats changed: 117a, 117c, 117d; Time Lords stay). Add a row to that file for any later "does not count" ruling.

## Seven ambiguous Eighth Doctor placements: independent research (14 Dec 2026)

Chas asked for independent research on the seven beats whose two neighbours differ. `eighth_ambiguous_seven_research_v1.csv` records what the live Tardis Wiki pages say and a recommendation for each (Half Human B, The Colour of Monsters A, Gallifrey: A Rough Guide A, Sleeping Beauty B, Best Seller B, Nettles and Transmission Ends the shared opening before The Dying Days). Research only: `eighth_timeline_v1.csv` and the data files are unchanged until The Dude rules.

## Chas's open list: Zoom checks (14 Dec 2026)

* **Hop animation and discontinuity.** The hop frame is a copy of the divergence beat, but it used to keep every character from the branch just left (27 on screen from Timeline A into Timeline B on `doctor_08`). It now restores the cast and TARDIS state of the divergence beat (8 characters) and draws no character paths, and the hop leg is drawn with the dashed `branch` style instead of the divergence beat's own transit style. Test: `tests/test_zoom_branches.py`.
* **Divergence beat filtered out.** The route falls back to the nearest earlier trunk beat for the hop; that frame is now flagged `zoomHopFallback` and titled "Hop back (divergence beat filtered out; nearest earlier trunk beat)". With no trunk, or no branch, there is no hop and no error. Tested.
* **Long Zoom playback.** Measured in the headless test browser (software rendering, no GPU, so absolute speed is not representative): all Doctors give 7,017 route frames; Zoom took about 21 s to open and drew under 1 frame a second, against about 5 s and 3.5 frames a second for the 580-frame Eighth Doctor route. JavaScript was about 3 percent of the time (building frames takes 54 ms); the rest is native canvas drawing. Frame counts per draw are bounded (at most 41 characters on a frame, and a 120-frame trail), so no code-level bottleneck was found; it needs a measurement on a real browser with a GPU.
* **Visual layout checks.** Not done: the app loads Tailwind and fonts from outside hosts that this sandbox blocks, so a screenshot here would not match what a user sees.

## Zoom issues investigated (The Dude, 14 Dec 2026)

* **`tests/test_zoom.js` failure (already on main).** Not an app bug: the test had four stale assumptions. (1) It took the first two route beats to be An Unearthly Child; the First Doctor TV route now starts with The Five Doctors: Special Edition, so the beats are now found by ID (1a, 1b, 2). (2) Zoom now opens on the selected beat (interface upgrade), not the first beat, so the opening index is the selected beat's. (3) The stand-in page lacked the Embiggen dial (`maxFocusDial`, `setMaxFocusBoost`), the line width and speed sliders and the speed readout that Zoom now uses; stubs added. (4) The reduced-motion step count follows from (2). 89 checks now pass. Nothing in `index.html` changed.
* **Performance benchmark for a GPU machine.** `tools/bench_zoom.py [data]` prints route and frame build times, time to open Zoom, frames per second over 8 seconds of playback and the JavaScript share of CPU time. In the software-rendered sandbox: Eighth Doctor 580 frames, opens in 2.9 s at 3 frames a second, 17 percent JavaScript; the full 7,017-frame route opens in about 21 s at under 1 frame a second, JavaScript about 3 percent. Absolute speed there is not representative, so run the script on a GPU machine before performance sign-off.

**Correction (14 Dec 2026, 21:20).** The long-playback numbers above (about 21 s to open, under 1 frame a second) were wrong: the test browser could not load the app's stylesheet, so the main canvas grew and redrew in a loop. With the layout emulated, the 7,017-frame route opens in 0.4 s and plays at 60 frames a second in software rendering; the only slow case is 3D mode at pixel ratio 2 (about 6.6 frames a second, caused by the 3D grid). See `zoom_performance_options.md`. `tools/bench_zoom.py` now injects the missing rules when the stylesheet cannot load.

## Search box (index.html, `GraphLordSearch`)

A search box sits in the controls row before the FOES selector. Typing two or more characters suggests, in groups, Story titles, Places, People, Monsters and Dates (a year, or a range such as `1990-2000`), plus "Anything containing" a text search over title, location, date label, era, Doctor, event, note, cast and monsters (every word must match). A group with an exact name match is listed first. Place and person names are also indexed by base name, so "Cardiff (1960)" counts under "Cardiff". Choosing a suggestion (click, or Arrow keys and Enter) highlights every matching node with a cyan ring and dims the rest; the counter shows "N nodes" (N of M when filters hide some), the arrows step through matches, and the cross or Esc clears. Choosing a story from the inspector clears the search. Matches highlight in the main plot only, not in Zoom. Tests: `tests/test_search.py`.

## Edge tabs (index.html, `GraphLordPanels`)

The old HIDE CONTROLS and HIDE TELEMETRY buttons are gone. A tab with an arrow sits centred under the controls rows (▲/▼) and another on the left edge of the telemetry panel (⇥/⇤, wide screens only). Click hides or shows; dragging slides (controls up/down, telemetry left/right, 15 to 60 percent of the width). The plot control bar (step, plot, zoom, pulse and sonification buttons, SPD, LINE and the debug button) is outside the collapsible block and always visible. Tests: `tests/test_panels.py`.


### Interface refinement (December 2026)
Portraits are decoded sequentially into static 128×128 square thumbnails; original files are unchanged. Redraw once per batch; manual selections take precedence over manifest entries. Telemetry drag closes at 2% and retains its reopen tab. Controls tab sits at the bottom of the header; collapsed controls hide the title and debug drawer while retaining playback. Zoom node labels show the Doctor only; story title remains in the readout. Zoom dwell is 700 ms divided by speed, bounded to 45–1400 ms. Browser performance and panel layout require review before merge.
## AHistory dates, date precision and cameo rows (The Dude, 15 Dec 2026)

**Source order for dates.** Story text first, then the high-credibility sources (AHistory by Parkin and Pearson, rated on a par with the wiki), then our earlier values. Never overwrite a sourced value except as ruled. Where a wiki setting gives only a century or a range (for example "early 17th century"), any date inside it is acceptable and ours is kept if it is inside. Outside 1900 to 2099 a difference of 3 years or less is ignored. A date of ours that is near the release date or a multiple of 50 is probably inferred. Extra AHistory dates for a story with fewer beats of ours mean missing beats, not a conflict. Large years (above 20,000) follow AHistory when the wiki agrees (Dragonfire 2,000,000; Frontios 10,000,000).

**How AHistory dates are applied.** `docs/eyespider_combined_list/ahistory_dates_applied_v1.csv` holds one row per beat; `build_v2.py` sets `year`, `yearLabel` ("<label> (AHistory dating)") and `dateConfidence` "AHistory". Corrections that need a stated reason go in `beat_corrections_v1.csv`, which also accepts nested `v2.` fields (for example `v2.dateSource`, `v2.dateBeforeCorrection`, `v2.castBeforeCorrection`). The earlier value is always kept in a `...BeforeCorrection` field. A correction row for a beat made later in the build (a pass 5 split beat) does not work; put its fields in `split_beats_v1.json`.

**Date precision.** Every beat carries `v2.datePrecision` (`day`, `month`, `year` or `approximate`) and `v2.dateOffsetDerived`. Use the most precise date a source gives; if dates are under a month apart and there is no reason to split into beats, use the earliest day. Round years and AHistory-only years are `approximate`; a correction can force it with `v2.datePrecisionForced`. The app must show only the precision supported (a year-only beat shows a year, never "1 January"). Details: `docs/date_precision_v1.md`.

**What is a beat.**
- A flashback that only reprises a scene already accounted for in another story is not a beat. A genuinely new flashback is.
- A scene that is only talk in the TARDIS in flight, with no change of cast, no notable event and no stated place or time, is part of the transit between the stories around it, not a beat.
- A reference to an earlier event (1935 in Downtime; the Fifth Doctor's recalled visits in The Hollow Men) is not dated into the story that mentions it.
- Rows from the master list marked "footnote (scene in another story)" are an earlier Doctor's appearance in someone else's story. Date them from their own scene in the text, never by copying the main story's date by title. If the text has no scene, give an inferred placeholder, not the main story's date.
- A prelude or tie-in with its own wiki page (Prelude White Darkness, DWM 201) is a separate story.
- Where a novelisation of a production differs from the original (Downtime, Shakedown), the novel is canonical.

**Rulings recorded.** Full list with reasons: `docs/ahistory_rulings_15dec_v1.md`. Downtime (Missing Adventures 18): Tibet strand August / September 1984, London strand 1995 (year only), 1935 a reference, Jamie only in the opening TARDIS scene and in memories (so not on the Tibet or London beats), the opening scene is not a beat. All-Consuming Fire: First Doctor March 1843, the earlier Doctor at the Diogenes Club in 1887.

**Parked.** The AHistory parser, apply scripts, intermediate files and the 66 unresolved conflicts are on branch `ahistory-clive` (PR 53), not applied. See `docs/ahistory_notes_v1.md`.

## Doctor’s timeline and the beat editor

These rules take priority over earlier personal-order and multi-Doctor guidance for the revised build. They do not change the master catalogue or turn an inferred year into a verified date. See the [editor instructions](../editor/README.md) and [timeline implementation](../editor/chronology.py).

### Build contract

1. Identify beats by stable ID. Keep catalogue order, the Doctor’s personal sequence and calendar time independent. Inserting another story can change a display number without changing the relative order of protected TV episodes.
2. Use string IDs for canonical Doctors. The current sequence is `fugitive`, `1`–`8`, `war`, `9`–`16`. Extend the registry and corresponding console controls for future named or numbered incarnations. Both applications open on First by default. Keep Fugitive earlier in the data and show footnotes alongside other media.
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

### Advanced controls

Open **Advanced** at the top of the editor. Use checkboxes for booleans, a single selection for the main Doctor and a multiple selection for Doctors present.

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

Run `python editor/test_chronology.py` from the repository root to test movement, cleared flags and repeated builds in a temporary copy.
