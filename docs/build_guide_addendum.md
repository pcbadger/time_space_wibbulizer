# Graph Lord — Optional extended technical addendum

> **STOP — Do not read further unless explicitly instructed or investigating a technical implementation, legacy behaviour, build detail or historical regression that the current app, editor and general guides do not cover.** For deep chronology and evidence research, use [the research guide](build_guide_research.md) instead.

This document retains technical and implementation history from the original build guide. Some passages are superseded; current modular guides and explicit owner rulings take precedence. Do not interpret archived designs as release approval.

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

### 3.3 3D Personal-Timeline Braid (`project3DPoint`)
When **`🎲` (`state.threeDMode`)** is active:
* Each beat's sequential index $i \in [0, N-1]$ along the Doctor's personal life is mapped to a depth axis $z \in [-160, +160]$ (also supporting focal warping via `⇄ X: TIME / 🧬 Z: PERS`).
* Points $(x, y, z)$ undergo Euler rotations around `X`, `Y`, and `Z` around the plot center $(c_x, c_y)$ followed by perspective projection (`fov = 620`).
* **3D Braid Nav D-Pad (`#threeDPopupPanel`):** Allows stepping rotation angles in $10^\circ$ ($\pi/18$) increments (`▲`/`▼` X-axis, `◀`/`▶` Y-axis, `↗`/`↙` Z-axis) or toggling continuous auto-spin via the central red button.

### 3.4 Trajectory Routing & Centripetal Catmull-Rom Splines
* **Trajectory Routing:** Sequential beats within the same `series`/`doctor` connect chronologically. Beats sharing a `branchId` (e.g., `"14th-post-bigen"`, `"8th-eda"`, `"73yards"`, `"wishworld"`) fork cleanly from `branchFromId` (or `lastMainPt`) and link along their own dashed branch line without polluting the main timeline spine.
* **Catmull-Rom Splines (`〰️`):** When enabled, each segment $(p_1, p_2)$ looks up its neighboring waypoints $(p_0, p_1, p_2, p_3)$ and evaluates a **centripetal Catmull-Rom spline ($\alpha = 0.5$)** over 16 sub-steps (`evalCentripetalCatmullRom`), preventing self-intersecting cusps on sharp space-time jumps.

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


## Interface upgrade (draft — Chas)

Portrait assets: place PNG/JPEG/WebP/GIF files in `assets/portraits/` and list filenames in `manifest.json` (JSON array). Match graph character names, e.g. `1st Doctor.png`. Serve over HTTP; local file picker in Debug remains available. Normal and Zoom share cached images; normal portraits currently appear on selected, hovered and regeneration nodes. Zoom starts at the selected eligible beat, hides line width, expands speed to 15×, and uses Embiggen for independent node/text scale. Labels default on, shared across modes; normal graph uses visible candidate budgets and collision checks, selected label first. Friends and Foes controls are separate. AUTO/KEY/ALL modes are available alongside the label toggle. Zoom actor labels use bounded collision checks and the current beat title is drawn last. Friends match friend/legacy companion fields rather than foes or notes. Run `python tools/build_portrait_manifest.py` after adding images; browser startup loads the generated list. Browser/performance regression tests remain pending; normal portraits are limited to selected/hovered/regeneration nodes. No story JSON changes.

**Pass 4: story-by-story cast check and split candidates (The Dude, 14 Dec 2026 17:06).** `p4_story_analysis.py` checks the cast of every non-footnote beat (7,184) against the matched wiki page (infobox companions, featuring, main character, enemy) and the story text (name counts of 8 or more), using the cast list and the usual prior (a friend must already appear for that Doctor group at least twice). Result in `cast_verify_v1.csv`: 2,004 beats confirmed (all listed names supported), 48 of them where the wiki names more people than the beat lists, 40 partly supported, 14 where the listed names are not in the sources (mostly stories where only the Master is listed and the wiki also names the companions), 134 listed with no source to check, 3,703 blank with no source (cast stays unknown), and 1,263 blank beats that now have a source. Those 1,263 are filled through `pass2_cast_v1.csv` (1,239 from the wiki infobox, 21 from the story text, 3 copied from a sibling beat of the same story, the "duplicate across beats as before" rule; there is no contradicting information for any of them). Existing cast is never overwritten; "wiki names more" and "not supported" rows are proposals in the CSV only. All fills are story-level leads, not scene-checked; rows on Doctors 9 and later, spin-offs and variants carry the Chas-row note. Beats with cast: 2,241 before, 3,504 after. `p4_split_candidates.py` writes `split_candidates_v2.csv`: stories whose wiki setting has more segments or years than the data has beats (228 strong, 525 weak). It is a proposal list only: no beat was split, because each split needs its own date, location and cast ruling.

**Target Novelisations, Writer's Tale and pass 5 splits (The Dude, 14 Dec 2026 17:35).** (1) The 156 Target Novelisation epubs were converted to text under `private_text_sources/target/` (outside git, copyright; never commit) and wired into `textfiles()` in `p2_pool.py` with a title map for books whose title differs from the TV story (The Abom = The Abominable Snowmen, The Cave Monsters = Doctor Who and the Silurians, The Zarbi = The Web Planet, and so on). All 156 match a data title. Known unreliable parts (The Dude): the start of The Mind Robber (Vesuvius), the ending of The Tenth Planet, and the Earth-based scenes of the first Dalek story are apocryphal; the wiki wins wherever it contradicts a novelisation, and those three are not used for dates or places. (2) Statistics: place-name text context (`tools/name_species_text_context.py`, 318 places with 3 or more mentions) separates human from alien places no better than chance (AUC 0.60; the earlier description and category model is 0.97 on the same places and adding the text changes nothing); person-name statistics are unchanged because the texts carry no species labels. (3) Dates: of 122 story-level checks on the novelisations, 44 agree with the existing date, 2 disagree (Paradise Towers: text 5673 on 3 mentions against existing 2850; the wiki says only "the 21st century"; existing kept, left for The Dude), the rest held. Locations: no safe change (conflicts are minor places such as London or Mars). Cast: 47 more blank beats filled, plus 7 beats where the wiki page and the text both name an extra character (Earthshock adds Adric and Nyssa, Vengeance on Varos adds Sil, and so on; `cast_additions_v1.csv`). (4) Chas rows: the pass 2 fills made on Chas's behalf were double-checked against a second source where one exists: 195 location fills (188 agree with the story text), 44 cast fills (39 fully supported, the 5 others are Empire of Death, whose text file is the Fifth Doctor novel), 1 date fill; the other fills have no second source (audio, comic and TV without text). A companion-based date estimate was tested and rejected (17% to 41% within 5 years). (5) Strong split candidates, 15th Doctor back to the 1st: `p5_splits.py` turns the wiki setting into one segment per place and year (place must be in the gazetteer, year found in the segment, not BC, not alternate or dream), skips multi-Doctor, scene, embedded and cross-Doctor rows, and writes `split_beats_v1.json` (70 new beats for 52 stories) and 36 host fills; `build_v2.py` inserts each new beat `SPL-<host id>-<n>` straight after its host, copying cast, era, flags and branch from the host, with status "pass 5 split: fan wiki". 175 of the 228 strong candidates were not split: 85 are scene, embedded or cross-Doctor rows, 90 have fewer than two segments with a gazetteer place and a year.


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

## Date ranges (21 Dec 2026)
A beat whose date is a span (a decade, "1892 to 1895") stores `v2.yearFrom`, `v2.yearTo` and `v2.datePrecision: "range"`, and its plotted `year` is the midpoint. The editor's "Date range end" field and the corrections route (`v2.yearFrom`, `v2.yearTo` rows) both produce this. The graph draws the midpoint as for any beat; selecting the node shows "Span: A to B (plotted at the midpoint, M)" in the inspector's date detail. A range from a valid source keeps its sourced or researched status and source and rates medium (The Dude, 21 Dec 2026: a range from a valid source raises confidence, but a precise date is preferred); an owner-entered range with no source is marked interpolated (the editor's range midpoint rule). First use: The Hollows of Time (1980 to 1989). Test: `tests/test_date_range.py`.
