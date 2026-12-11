# Graph Lord v11 — Architecture, Build & Style Guide

**Version:** v11 (`graph_lord_v11.html`)  
**Purpose:** Interactive Space-Time Telemetry Cartography & Audio-Visual Dashboard for *Doctor Who* (Doctors 1–15, War Doctor, Fugitive Doctor, Divergent Variants, and Spin-Offs).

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
└── docs/                       # Reference CSVs & catalogs (comics, prose, games, audios)
```

---

## 2. Visual Design System & Chamelionic Console Themes

### 2.1 Layout & Viewport Structure
* **Responsive Full-Viewport Shell:** On desktop (`lg:h-screen lg:overflow-hidden`), the UI locks to `100vh` with zero outer page scroll, divided into:
  1. **Top Console Header (`<header class="console-facia">`):**
     * **Row 1:** Title badge + live status LED (`#statusLed`), **Vertical Theme Drum Picker (`ᘛ⁐̤ᕐᐷ` / `#themeDrumPicker`)**, Incarnation Filter Bar (`ALL`, `1`–`8`, `W`, `9`–`15`), and System Drawer (`🐞` Debug, `HIDE CONTROLS ▲`, `HIDE TELEMETRY ⇥`).
     * **Row 2 (Collapsible):** 9 Media Category tactile switches (`📺`, `🛸`, `📖`, `🎧`, `💬`, `🎭`, `🎮`, `🎬`, `📜`) + Variant toggle (`⑂`), Temporal Scale Presets (`FULL`, `CORE`, `CLASSIC`, `MODERN`, `RESET`), Crew Dropdown filter (`#companionSelect`), and `LABELS` toggle.
     * **Row 3 (Collapsible):** Playback & Visualization Deck (`◀`, step counter, `▶`, `📈` Plot Follow, `📍` Plot Static, `✨` Pulse Trace, `🌘` Fade, `🎲` 3D Braid, `🌈` Rainbow, `〰️` Catmull-Rom Splines, `🎼` Pitch/Glide, `🎵` Timbre, `🎶` Harmony, `SPD` slider, `LINE` width slider) alongside the **Era-Specific Inline Greeblie Strip** (`flex-1 min-w-[260px]`).
  2. **Main Workspace (`<main class="grid-cols-1 xl:grid-cols-12">`):**
     * **Left 9 Columns (`#chartSection`):**
       * **Left Vertical Space Rail:** Band selector dropdown (`-03` to `13`), `⌖ CENTRE` lock button, `Focus` vertical slider (`1×`–`60×`), and `Anchor` vertical slider (`-4.0` to `14.0`).
       * **Central CRT / Flat-Panel Display Well (`.crt-housing > .crt-screen`):** HTML5 `<canvas id="telemetryCanvas">`, subtle scanline overlay (`.crt-scanlines`), Coral sticky-note overlay (`.coral-sticky-note`, visible only in `.theme-2005-9th`), floating hover tooltip (`#hoverTooltip`), and contextual **3D Braid D-Pad Navigator (`#threeDPopupPanel`)** when `🎲` is active.
       * **Bottom Horizontal Focus & Orbit Bar:** Rotary **MAX FOCUS Dial (`#maxFocusDial`)** (`1.0×`–`10.0×` global multiplier) + `⇄ X: TIME / 🧬 Z: PERS` axis toggle + `Focus` and `Orbit` horizontal sliders.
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

### 2.4 Tactile Button State Machine (`.phys-btn`)
Media category buttons (`📺` through `📜`) and the Variant toggle (`⑂`) cycle through a 3-state physical switch model on each click:
1. **`state-on` (Default):** Normal steel keycap; category is plotted normally.
2. **`state-highlight` (Amber Illuminated):** Glowing amber/gold cap; matching beats are drawn at full opacity/enlarged halos while all non-highlighted categories dim to `0.16`–`0.18` alpha.
3. **`state-off` (Depressed Dark):** Recessed dark cap (`opacity: 0.45`); beats in this category are filtered out of the active plot entirely.

### 2.5 Multi-Variant Incarnation Cycle Buttons
Four Doctor buttons in Row 1 cycle through sub-filters on repeated clicks while active:
* **`9` (9th Doctor):** `canon` (Eccleston) $\rightarrow$ `all` (Eccleston + Shalka) $\rightarrow$ `shalka` (Richard E. Grant).
* **`10` (10th Doctor):** `canon` (Tennant) $\rightarrow$ `all` (Tennant + Meta-Crisis) $\rightarrow$ `metacrisis` (Pete's World variant).
* **`13` (13th Doctor):** `canon` (Whittaker) $\rightarrow$ `all` (Whittaker + Fugitive) $\rightarrow$ `fugitive` (Jo Martin).
* **`14` (14th Doctor):** `canon` (Pre-Bi-Gen) $\rightarrow$ `all` (Pre + Post-Bi-Gen) $\rightarrow$ `postbigen` (Retired Noble household variant).

---

## 3. Space-Time Coordinate Mathematics & Rendering Engine

### 3.1 Temporal X-Axis (`symlogTransform` + Focal Warp)
Because *Doctor Who* spans from **15 Billion BCE** (`-15,000,000,000`) to **100 Trillion CE** (`100,000,000,000,000`) while clustering densely around the 20th–21st centuries, linear time scaling would crush 1963–2026 into a single pixel. Graph Lord solves this with a **symmetric logarithmic transform anchored to `ANCHOR_YEAR = 1963.896` (Nov 23, 1963)** with linear threshold `LIN_THRESH = 50`:

$$\text{symlog}(y) = \text{sign}(y - 1963.896) \cdot \log_{10}\!\left(1 + \frac{|y - 1963.896|}{50}\right)$$

* **Scale Presets (`getDomainBounds()`):**
  * `FULL`: `[-15e9, 1e14]`
  * `CORE`: `[-15000, 6000]`
  * `CLASSIC`: `[1000, 4500]`
  * `MODERN`: `[1850, 2030]`
* **Hyperbolic Focal Lens (`applyFocalWarp`):**
  Around any normalized anchor $a \in (0, 1)$ and magnification factor $k \ge 1$ (`getTimeFocusK()`), normalized coordinates $u \in [0, 1]$ on either side of $a$ are warped via:
  $$f(u) = \frac{k \cdot u}{1 + (k - 1) \cdot u}$$
  This expands local decades around `timeAnchorYear` smoothly without clipping distant cosmic endpoints off-screen.
In addition, for the sake of balance, we consider **18 Billion CE** (`18,000,000,000`) to be the "end of the universe" and the few stories set beyond this time have their dates reduced.

* Gallifrey time - Time on gallifrey is assumed to be roughly concurrent with the Doctors age. If we assume the Doctor is roughly 400 years old during the first story, set in 1963, it's 1963 on Gallifrey. When he visits Gallifrey during The Deadly assassin, he's approximately 700 years old, so it's 300 years on Gallifrey, the year 2263. This is slightly disrupted at the end of Day of the Doctor, when Gallifrey is moved to the time of the end of the universe.

* If there's nothing in a story to indicate a time period, consider the possibility that the Doctor has only travelled in space since the previous story and not in time.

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
| **`11`** | `Human Empire` | Starship UK, New Earth, Demon's Run, Stormcage, Maldovarium, Colony Ships, Deep Space |
| **`12`** | `Alien Worlds` | Skaro, Telos, Peladon, Karn, Mondas, Androzani, Trenzalore, Midnight, Vortis, Marinus |
| **`13`** | `Gallifrey` | The Capitol, Panopticon, Matrix, Eye of Harmony, Arcadia, Death Zone, Shada, Lungbarrow |

* **Two Spatial Zoom Modes:**
  * **Default Warp Mode:** Uses `applyFocalWarp` around `spaceFocalBand` so all bands remain visible in context.
  * **Centre Lock Mode (`⌖ CENTRE`):** Locks `spaceFocalBand` strictly to the vertical center of the CRT screen with a linear half-span of `8.0 / spaceFocus`.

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
* **`transit`** *(string)*: `"origin"`, `"vortex"`, `"local"`, `"space"`, `"stationary"`, `"scoop"`, `"eddy"`, or `"variant"`. Owner decision (11 Dec 2026): use `space` (travel between planets or in space; replaces the older `ship`) and `stationary`; `local` is conventional travel on a planet; `scoop` covers every time the Doctor is transported against his will, so the former `summons` is merged into `scoop` and retired. This is a documentation change only: existing data files are not edited by this guide, and any migration of stored `summons` or `ship` values needs a separate, owner-approved change.
* **`category`** *(string, required)*: One of `"tv"`, `"spinoff"`, `"novel"`, `"audio"`, `"comic"`, `"stage"`, `"game"`, `"short"`, `"untelevised"`.
* **`flags`** *(array of strings)*: Optional modifiers: `"regen"`, `"variant"`, `"echo"`, `"novel"`, `"audio"`, `"mini"`.
* **`branchId` / `branchFromId`** *(string, optional)*: Links a divergent timeline arc (e.g., `"14th-post-bigen"`, `"8th-eda"`, `"73yards"`, `"wishworld"`) into a continuous sub-trajectory rooted at `branchFromId`.
See cast_list.csv for a complete list of doctors, variants, companions and recurring characters

### 5.3 Beat-Splitting Rulebook (Editorial Standard)
When adding or auditing stories in any `doctor_XX.json` dataset:
1. No beat shall contain more than one story
1. No beat shall contain more than one Doctor
1. Any travel by Tardis, time tunnel or vortex manipulator is a new beat, no matter how short the distance
1. **Split a story into multiple beats ONLY when the Doctor personally travels across:**
   * **Different Spatial Bands** (e.g., Band `01` London $\leftrightarrow$ Band `02` Bedfordshire in *The Dalek Invasion of Earth*, or Band `01` London $\leftrightarrow$ Band `07` Earth Orbit), **OR**
   * **Distinct Time Periods / Temporal Jumps** (e.g., 1979 $\leftrightarrow$ 1505 $\leftrightarrow$ 400M BCE in *City of Death*) ("Distinct time period" means "No less than a month" unless the journey is by time travel, **OR**
   * **Different Planets / Celestial Bodies / Dimensions** (e.g., Earth $\leftrightarrow$ Skaro, or N-Space $\leftrightarrow$ E-Space / Parallel Earth).
2. **Do NOT Split when:**
   * Sub-locations remain within the same Spatial Band & Time Period (e.g., Post Office Tower vs. Covent Garden in London).
   * Sub-locations are regions on the same Alien Planet & Time Period (e.g., different zones of Marinus or Vortis).
   * Only companions visit the secondary location while the Doctor stays put.
   * A location is merely mentioned in dialogue. A bare mention is not enough to place a beat. Record it in the mentions register (5.8) and promote it to an `untelevised` beat, or to the name of an already televised location, only when enough evidence has accumulated.
3. **Multi-Doctor Cross-Listings:**
   * Every participating Doctor receives their own sequential beat in their respective `doctor_XX.json` (without `"echo"` flags when part of a continuous era such as Season 6B) so each incarnation's personal worldline remains unbroken.

### 5.4 Working Standards Agreed During the Research Passes (Addendum, v11)

> **Status:** drafted for owner documentation review in a separate merge request; not for merge. Sections 5.4 to 5.8 are new and record standards used in the research exchanges. Owner decisions of 11 Dec 2026 also edit existing text in four places: the `transit` line in 5.2, the mentioned-location line in 5.3, the superseded Daleks paragraph in 3.2.1, and section 7.3. All other existing text is unchanged. Section 5.7 lists what is decided and what is still pending. This guide changes no data files.

**Categories.** Use only the nine categories listed in 5.2. Novels and novellas are `novel`. Short stories, annual text stories and anthology stories are `short`.

**Companions field.** List only the physically present *travelling* companions for that beat. `Solo` is used only with positive evidence that the Doctor is alone; blank means unknown. Distinguish three kinds of cast: travelling companions (the field), encounter cast (people met in the story, recorded in `event` or research notes) and story-wide cast. Preserve the cast per beat, and do not copy a companion list from one beat or Doctor to another without evidence from that story.

**Dating.**
* Preserve an existing plotting value unless better evidence exists.
* Interpolation is the lowest-priority dating method. A cap of about 2000 years is a maximum working adjustment, not evidence of the year. Flag interpolated years (`year-interpolated`) and placeholders (`year-placeholder`).
* Human settings in other star systems are 2100 or later, and the near future is 2100 to 2200. These are working proxies for undated stories only. They never override an explicit source date or an owner ruling.
* UNIT stories use early to mid 1970s UNIT dating (flag `unit-date`, and "(UNIT dating)" in `yearLabel`). Owner decision (11 Dec 2026): this applies to the Second Doctor's *The Web of Fear* and *The Invasion*. Owner decision (11 Dec 2026): this overrides the 1980s intention described in section 7.3, so the 1970s pattern is used for UNIT stories. Every such row carries `unit-date`, so the dates can be found and changed later if the decision is revisited.
* *The Daleks* is set at 1260 (owner decision, 11 Dec 2026). Other Dalek stories date from that reference: Genesis of the Daleks 760 CE; the invasion of Earth begins 2164; *The Dalek Invasion of Earth* story 2174.
* Gallifrey time follows the Doctor's age; 1963.0 is the First Doctor's departure convention.
* Do not invent a date, coordinate or cast. If the evidence is a proxy, say so in `note` or `sourceNote`.

**Personal-timeline anchor (`afterTV`, research CSVs only).** In the research CSVs each beat is anchored to a TV story in the Doctor's own timeline by `afterTV`. A beat with no defensible anchor is `Unanchored` (formerly `Undated`). Keep the original `source_afterTV` and the derived personal placement as separate columns, and never invent an anchor. `Unanchored` is a research-only label. This column is a research aid and is not part of the production JSON schema. The choice of an unplaced-solo interlude for the Second Doctor (the First Doctor uses the *Massacre* interlude) is still pending and must not be assumed to follow the same pattern.

**Multi-Doctor stories.** Follow the multi-Doctor rule in 5.3: each participating Doctor gets at least one distinct, supported beat, with normal 5.3 beat splitting applied. Never manufacture a visit. Within one incarnation, never duplicate a scene that is already embedded in that Doctor's own beat; cross-reference it instead. This de-duplication applies only inside each incarnation's own timeline and never suppresses another Doctor's independently supported beat. The criterion is explicit, direct individual presence, not a meeting: two Doctors can appear in separate strands without meeting, and that is still participation. The lead beat is generally the latest Doctor. Separate mental projections and recaps from physical flashbacks that are genuinely new. Do not track phantoms, avatars, imposters or Robot Doctors. Mentions without a physical appearance are not placed as beats; they go in the mentions register (5.8). Holograms are excluded unless the recording time is indicated. Games take the latest Doctor unless the narrative has the Doctors meet. Each Doctor's presence is judged on its own evidence. A source that lists two Doctors without saying whether they meet does not establish either Doctor's presence by itself, and it does not rule it out; do not assume a meeting, and do not assume that separate strands mean absence.

**Plot scope for research rows.** `main`, `main: visited divergent world`, `variant`, `nonphysical review` (telepathy, dreams, projections, flashbacks, regression), and non-plot rows (`non-plot (source retained)`, `non-plot (story parent)`). A source row that is retained but not plotted keeps its source ID.

### 5.5 Evidence and Confidence Standard

Research rows should record, for each source row, how the match and the Doctor's participation were established.
* **Participation basis:** distinguish *confirmed direct participation* (publisher synopsis or story text) from *title match only* and from *listed in a bibliography or character table*. Exact versus fuzzy title match is not a confidence level.
* **Evidence level:** individual visit, story-level, boxset-level, listing-level, or unverified. A boxset-level listing is not a confirmed visit.
* **Visited versus mentioned:** record the actual visited location separately from a location that is only mentioned.
* **Sources:** give the exact source URL or file path and, for repository inputs, the pinned commit and file SHA256.
* **Preservation:** earlier versions of a research table are kept and a derived version records before and after values and the rule applied.
* **No child IDs** are created for sub-beats until participation is justified, and a parent and its children are never both plotted.
* **Preservation:** original stable IDs and archived source bytes are never overwritten. Where a duplicate or adaptation is supported, cross-media source IDs link to one retained story. Every disposition change and order mapping is audited. Nothing in production data, the master files or transit values changes, and nothing is merged, without explicit owner approval.

### 5.6 Research Readiness Gates (status reporting)

Per-Doctor readiness is reported as gates passed out of ten. It measures research readiness, not verified dates, and it is not a merge or production approval.
1. Pinned source and baseline inventory readback.
2. Source-ID disposition inventory (all unique source IDs covered).
3. Candidate match and duplicate adjudication.
4. Physical participation evidence and scope.
5. Date and proxy evidence.
6. Coordinate and transport safeguards.
7. Cast evidence.
8. Personal ordering, Season 6B or equivalent blocks, and owner rulings.
9. Field audit and original-ID readback.
10. Integrated candidate, partition and validation.
Partial progress on a gate does not count as passing it.

### 5.7 Decided and Pending Items

**Decided (owner, 11 Dec 2026). Documentation only; no data has been migrated.**
1. **Transit vocabulary.** `origin`, `vortex`, `local`, `space`, `stationary`, `scoop` (with `summons` merged in), `eddy`, `variant` (see 5.2).
2. **Dalek chronology.** *The Daleks* is set at 1260; the older 1963 paragraph under 3.2.1 is superseded.
3. **UNIT dating.** The early to mid 1970s pattern is used, and every UNIT row carries `unit-date` so it can be changed later. This overrides the 1980s intention in 7.3, with *Mawdryn Undead* left as 1977 and 1983. It applies to the Second Doctor's *The Web of Fear* and *The Invasion*.
4. **Mentioned-only locations, events, people and species.** A bare mention does not place a beat; it is stored in the mentions register (5.8).

**Pending.**
1. **Spatial range versus floor rule.** 3.2 and 5.2 give `y` as `-3.9` to `13.9`, but `Math.floor(y)` for a value below `-3` is `-4`, which is not a listed band. 258 beats in the current data files are below `-3`. The owner needs to decide whether the lower bound or the floor rule governs, and the app's behaviour for these values needs checking. No coordinates are edited meanwhile.
2. **Transit data.** Stored values such as `summons` or `ship` have not been migrated, and the wider transit review (eddy, blank transits) is deferred. Research exchanges still do not change transit values.
3. **Replacement UNIT dates for the Second Doctor.** *The Web of Fear* (id 40, currently 1965.5) and *The Invasion* (id 45, currently 1969.4) keep those dates, with no `unit-date` flag, until replacement dates are researched and approved. The replacement dates are not established.
4. **Second Doctor solo interlude.** The unplaced-solo slot for the Second Doctor (the First Doctor uses the *Massacre* interlude) is still undecided.
5. **Dalek data.** The 1260 anchor is not yet applied to any Dalek stories in the data files.
6. **Showing thin evidence in the app.** Whether low-confidence beats should be drawn differently (for example dimmer) is an owner choice. It would change the app and the data schema, so it is not part of this guide.

### 5.8 Mentions Register (mention-only evidence: places, events, people and species)

A mention in dialogue or text is a clue, not a placement. If the Fourth Doctor says he once went to the planet Clom, there may be an untelevised adventure somewhere on his timeline, or on an earlier incarnation's, or "Clom" may be the name of a televised location that was never named on screen. A simple mention does not say which, so it is stored and revisited rather than plotted.

The same applies to mentions of people and of alien races the Doctor says he has met. A mention of a person or species is not evidence of a meeting on the Doctor's timeline. The earlier meeting may be an untelevised adventure on this or an earlier incarnation's timeline, or the person or species may be a character or race that already appeared on screen, or in another story, under another name or without a name. The mention is stored and revisited as evidence accumulates.

Each mention (place, event, person or species) is one row in a research CSV (header template in `docs/mentions_register_template.csv`). It is never plotted and has no beat ID. Fields:
* `mention_id` (stable), `mention_type` (`place`, `event`, `person`, `species` or `other`), `mentioning_source_id` and `mentioning_story`, `mentioning_doctor`, `mention_wording` (a short paraphrase, not a long quote), `mentioned_subject` (the place, event, person or species), `source_ref` (URL or pinned file).
* `candidate_resolutions`: `untelevised beat on this Doctor`, `untelevised beat on an earlier incarnation`, `already-seen location, person or species under another name or unnamed`, `unresolved`. More than one can be listed.
* `evidence_for` and `evidence_against`, as they accumulate, with source references, and a `confidence` (`none`, `low`, `medium`, `high`).
* `status`: `open`, `promoted` (a beat now exists; give its ID) or `closed` (resolved as a name for an existing location or beat; give the ID), plus `resolved_beat_id`.
* `last_reviewed`.

A mention is promoted to a beat only under the normal evidence standard in 5.5 and the beat rules in 5.3. Promotion adds a new beat and leaves the register row in place, marked `promoted`.

### 5.9 Placing Stories with Thin Evidence

Every plot candidate needs a location, a date and a place in the Doctor's own timeline. Retained non-plot source rows do not. When the source gives little, deduce what the evidence supports, label anything that is only a proxy, and say what would settle it. Keep three questions separate: whether the Doctor took part, where and when the story is set, and where it falls in the Doctor's personal order. Evidence for one does not settle the others.

**A. A published story with thin metadata.** The Doctor's participation must itself be independently supported (5.5). Cast metadata alone does not prove it.
* **Personal order.** A cohort window (the span of the Doctor's own timeline in which a companion line-up travels) constrains personal order only. It says nothing about the calendar year, because the same crew can travel from ancient Rome to the distant future. Mark the order inside the window as not exact.
* **Year.** Use a midpoint only between defensible calendar anchors that are relevant to the story's actual setting, written with a "~" in `yearLabel` and flagged `year-placeholder` or `year-interpolated`. The 2000-year cap in 5.4 is a maximum, not evidence. If no such anchors exist, use a documented, owner-approved proxy, or keep the year unknown until evidence arrives. A proposed proxy is submitted for owner approval and is not applied unilaterally.
* **Band and `y`.** Use the middle of a band or region (3.2.1) only after the band itself has been inferred from the story's setting. Never infer a band from the companion cohort.
* **Stacking.** If several stories in one place need separating, the offsets are for presentation and order only. They are labelled, deterministic, never presented as evidence, and never move a coordinate across a band boundary.
* Record a low `confidence` and state in `sourceNote` what the placement rests on and what would settle it.

**B. A mention with no story behind it.** Do not plot it. Record it in the mentions register (5.8).

**C. A story whose Doctor's presence is unproven or non-physical.** Keep the source row with its scope label and do not plot it. Preserve the difference between a known non-physical appearance (a dream, telepathy, projection, recap, regression) and unknown participation. Do not plot it until a synopsis or story text establishes direct presence (5.5). Even then, direct presence settles participation only: date and location confidence are recorded separately and are not resolved by it.

**Reviewing and promoting.**
* Give each thin-evidence row a `last_reviewed` date and a short note of what evidence would settle it (a publisher synopsis, a named location, a cast list, a dated reference), so review is driven by new evidence.
* Record participation confidence separately from date confidence and from location confidence. A row moves up in any one of them only on evidence for that one. A title match, a bibliography listing or a boxset-level listing is not direct-participation evidence (5.5).
* A thin placement is never evidence for another row. Do not use a proxy date to date a neighbouring story.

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
* **Offline Single-File (`file://`):** Open `index.html` directly in any modern browser, click the **Debug (`🐞`)** button in the top-right header, and use **`🎨 LOAD CSS`** and **`📂 LOAD JSON`** (select all 16 JSON files at once) to populate the console.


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

The classic series UNIT stories were mostly intended to be set in the 1980s, but there are too many issues to support that intention. Owner decision (11 Dec 2026): the 1980s intention is overridden. Use the early to mid 1970s pattern for UNIT stories and flag each affected row `unit-date`, so the dates can be revisited later. The earlier instruction to assume *Spearhead from Space* is 1980 is superseded for UNIT dating. *Mawdryn Undead* is left as 1977 and 1983, even though that is a clear contradiction. There's clearly some timey-wimey shenannigans happening. As for Jo Grants clothes, she's just really retro.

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

The 8th Doctor basically has two timelines, they proceed as follows

Timeline A - The TV movie - The eight Doctors - Dying days - Vampire science - Rest of the BBC Eighth Doctor adventures, ending with The Gallifrey Chronicles (Fear Itself was published later, but takes place earlier )

Timeline B - The TV movie - The eight Doctors - Dying days - Shada - the big finish audio series - Night of the Doctor

I'll explain why.

In timeline A, Gallifrey is destroyed, not just destroyed, erased from all history. This causes the Doctor to lose his memory and spent 100 years living on Earth and healing. After that he reunites with his companions, gradually regaining bits and pieces of his memory (but never completely) Eventually in the novel *The Gallifrey Chronicles* he comes up with a plan to restore Gallifrey, then the series ends, we never see the plan.

But here's what happened. Attempting this plan caused two divergent timelines. In one timeline, the plan fails, Gallifrey is not restored. In both timelines, attempting the plan causes the Doctor to regenerate, in the branch where it failed, he regenerates into the Shalka Doctor, which leads to the Web of Caves Doctor, probably Muldwych and eventually, the Emperor and the Relic

In the other timeline, the plan succeeds, Gallifrey is restored exactly as it was before. In this branch the Doctor regenerates into the Rowan Atkinson Doctor from The Curse of Fatal Death and then into the other Doctors from that story

But what about timeline B?
First we need to answer the question "How can the Doctor and the Tardis exist when Gallifrey is not just destroyed, but erased from history?".
Shortly before The Gallifrey Chronicles, in the story Sometime Never, the Eighth Doctor encounters a crystalline being called Soul. For reasons, the Doctor gives Soul a time machine and a large part of his memories and sends him on a mission with the 8th Doctors adoptive Grand-daughter Zezzanne. The time machine isn't properly working and they crash land in a junkyard in Totters Lane, early 1963. Soul is confused and thinks he's the first Doctor, Zezzanne changes her name to Susan

For the most part, the timeline proceeds more or less as we already know it.
Timeline A
The broadcast version of An Unearthly Child, the 3rd Doctor version of The Ultimate adventure, the 3rd Doctors death on the planet Dust, the fourth Doctor version of Shada, the 7th Doctor version of Human Nature

Timeline B
The pilot version of An Unearthly Child, The first Doctor only having one heart, the 3rd Doctors surviving the planet Dust (no faction Paradox interference) and dying on Metebelis III, the 4th Doctor being taken out of time in Shada, the 6th Doctor version of The Ultimate Adventure

Most discrepancies between TV stories and novellisations can be explained by Timeline A and B
Death Comes to Time is only in one of these timelines, but it's not clear which.

These discrepancies are too numerous and mostly very small, so there's no need to note timeline A and B outside of the Eighth Doctor continuity.

Over time, the soul Doctor starts to realise that something is up with his timeline, but it becomes much clearer when he regenerates into the 8th Doctor, the version of the Doctor he had known previously and, particularly after reliving Shada, he starts to get some indication of his future. Subconciously realising that his path will lead to the destruction of Gallifrey, he starts making different choices, leading to the Big Finish audio stories, rather than the Eighth Doctor Adventures novels. Unfortunately it doesn't exactly work and leads to the Time War. Gallifrey is destroyed anyway, but at least it's not erased from history this time.

A few more notes.
In the Eight Doctors, for the most part, the Eighth Doctor travels to see his past selves, his past selves do not travel to meet him, so there's no need for additional beats within their existing stories.
The Eighth Doctor Adventures novels are all timeline A
Almost all of the big finish audios are Timeline B (there are a few exceptions, such as "Fitzs story")
If there are no context clues to suggest what timeline a story is in (EG companions, references to the time war) then look at the publication date. If it's before 2005, it's most likely Timeline A. If it's after 2005, it's most likely timeline B


### 7.50 General
* If a story features humans outside earths solar system, it's almost certainly 22nd century or later. EG The Bounty of Ceres (human mining colony), Etheria (starts with an ambush by space pirates) 



## 3.2.1 Placement within a spatial band

`y` is the band number plus a fraction. The band, `floor(y)`, says what kind of place it is. The fraction says where in that band.

**Basic rule:** the fraction is the distance from the previous band. A low fraction is close to the previous band and a high one is far from it. Beats in the same place share a `y`. Beats in different places get different values.

### Bands from Earth outwards

| Band | What it covers | How to place within it |
|---|---|---|
| 00 | Totter's Lane / Shoreditch | Totter's Lane itself is lowest (about 0.1). The wider Shoreditch area, such as Coal Hill School and the Globe, is about 0.3-0.6. |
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

### Bands with no real distance

- **11 Human Empire and 12 Alien Worlds:** each location gets its own value, so different places don't pile up at one point. Anywhere the story marks as remote (for example "remote frontier planet", "edge of the sector" or "unmapped") gets 0.85 or higher. Everything else stays below 0.85.
- **13 Gallifrey:** the lowest point, 13.01, is the Panopticon in the Capital. Values climb with distance from the Capital. Time Lord stations off the planet are higher.

### Bands below zero

- **-02 Pocket universes:** each pocket universe has its own base value. If the Doctor visits several places inside one, those places get values very close together, within about +/-0.02 of the base.
- **-03 Vortex and other dimensions:**
  - Each Doctor has a personal spot in the vortex, for beats where the TARDIS is in the vortex. The First Doctor is -2.11, the Second -2.12, and so on.
  - Every named dimension is a distinct place with its own value, different from any Doctor's vortex spot. Examples are the Toymaker's realm and the Land of Fiction.

### If a story is vague

- If the source names only a country or region, use the middle of that region's range.
- If it names nothing, use the middle of the band (x.5).

### Note

The fractions are judgement calls, not measurements. In bands 11-12, apart from the "remote" rule, values are spread out only to avoid overlap.






Daleks
**SUPERSEDED (owner decision, 11 Dec 2026): *The Daleks* is set at 1260. See 5.4 and 5.7. The paragraph below is kept for history only.**

The events of the first doctor story "the daleks" are about 500 years after the thousand years war. I'm going to assume that the first doctor was trying to return ian and barbara home after "an unearthly child" he managed to travel in time, but got the space all wrong. So "the daleks" is set in 1963, meaning the thousand years war ended about 1450. Use this as a reference point for dating all other Dalek stories



The ultimate adventure - This is a case of the same events happening to two different doctors (see also The Lodger, Human Nature) Usually in this case, the later Doctor takes precedence and the earlier adventure becomes a divergent timeline. So in this particular case, the sixth Doctor is canonical and the 3rd Doctor is divergent

Seven keys to doomsday - At the start of this story, an alternate 3rd Doctor (possibly from the alternate adventure timeline) dies and regenerates into an alternate 4th Doctor as played by Trevor Martin

Interference - After the 3rd Doctor arrives on the planet Dust, Faction Paradox manipulate events so that the 3rd Doctor is killed, creating an alternate timeline. As this story is set just before Planet of the Spiders, he regenerates into an alternate 4th Doctor played by Tom Baker. This Doctor takes part in the events of Planet of the Spiders with the only difference being that he survives the Metebelis radiation due to residual regeneration energy healing his body. This means that, unlike the dying 3rd doctor in the original timeline, he does not spend ten years in the vortex, trying to get back to earth. The rest of the fourth Doctors timeline proceeds as before.


Wink (Out of Time) -solo (but also with 10th doctor)
Two's Company - war doctor degeneration story, don't count it here 
The Union (Once and Future) - multi-doctor, susan, river song, no other companions
Legacy of Blood (Christmas: It's a Wonderful War) - Leela and Ellie Higson. The fourth Doctor left Leela on Gallifrey, sometime later Romana returned to Gallifrey and they started working together. Romana sent Leela on a mission to Victorian London where she lived for a while and met Jago & Litefoot. This story happens during that period. Ellie Higson is an associate of Jago & Litefoot
Dust Devil (Doctor of War 1: Genesis) - Peri
Judoon in Chains and The Carrionite Curse (Classic Doctors, New Monsters) - One off companions that don't need tracked
Together in Eclectic Dreams (Classic Doctors, New Monsters)
The Meddling Monks (Dark Gallifrey) - No companions, but it does feature the Monk, so that should be tracked
Collision Course (The Legacy of Time) - This has Leela and Romana, but they're not travelling with the sixth Doctor. It's a multi-doctor story with the fourth doctor as the lead. The sixth doctor is travelling solo
River of Death (Audio Originals) - Peri
Moon Graffiti and Vigil (Tales from the TARDIS Vol 1) - Peri


Daleks Invade Zaos  John and Gillian? Confirm their presence
The World Shapers Jamie?  Is anyone else travelling with him?
Comic Relief Comic  Unresolved  Victoria, Ben and Polly, or different Doctor groupings?
Where's the Doctor? Jamie?  Confirm Second Doctor grouping
A Stitch in Time  Victoria? Is Jamie also present?
Firelight Jamie?  Confirm full companion roster
Timeslip  Unknown Solo or accompanied?
Funhouse  Unknown Which companions?
Running to Stay Still Unknown Which companions?
Supremacy of the Cybermen Unknown Second Doctor-specific companions
The Lost Dimension  Unknown Second Doctor-specific companions
The Test of Time  Unknown Solo or accompanied? - Solo


So for multi-doctor stories, let's take the five doctors as an example. 
this story has five doctors
Each doctor visits two locations within the story
Four of the doctors have untelevised adventures as a result of the story
Each doctor has at least one companion
Some of the companions have their own beats
I'll list these beats by character first and then the order they happen in the story
beat - a - Susan - Location and time uncertain, but presumably future london
beat - b - 1st Doctor - On earth during the story "The massacre", gets picked up by time scoop
beat - c - 1st Doctor, Susan - Gallifrey, death zone
Beat - d - 1st Doctor, Susan - untelevised -  Return to Susans previous location, the doctor then travels on solo
beat - e - 2nd Doctor, Brigadier - UNIT HQ, 1983 (they meet there but didn't travel there together, however the brigadier going to UNIT HQ from an unknown location isn't enough to warrant a beat), they get picked up by time scoop
beat - f - 2nd Doctor, Brigadier - Gallifrey, death zone
Beat - g - 2nd Doctor, Brigadier - untelevised -  Return to UNIT HQ, 1983, the doctor then travels on solo
Beat - h - Sarah Jane, K9 MK III - Location uncertain, possibly Ealing, 1983. Sarah Jane gets picked up by Time scoop, leaving K9 behind
Beat - i - 3rd Doctor, Bessie - Time and location uncertain, but he knows Sarah Jane, so this is likely england during the UNIT era. they get picked up by time scoop
Beat - j - 3rd Doctor, Sarah Jane, Bessie - Gallifrey, death zone. They all meet up, at some point bessie is left behind
Beat - k - 3rd Doctor, Sarah Jane - Gallifrey, death zone.
Beat - l - 3rd Doctor, Sarah Jane - untelevised -  Return to Sarah Janes home, 1983, the doctor then travels on solo. It's unknown what happens to Bessie or how she's back on Earth by the time of Battlefield
Beat - m - 4th Doctor, Romana II - Cambridge, 1979, during the events of Shada, they get picked up by a time scoop
Beat - n - 4th Doctor, Romana II - Time Eddy in the vortex, presumably part way between 1979 and whatever year it is on Gallifrey
Beat - o - 4th Doctor, Romana II - untelevised - return to Cambridge, 1979. This has created a divergent timeline in which they leave before continuing with the rest of the events of Shada, or the time scoop returns them after the story is over. In this divergent timeline, the eigth Doctor has the adventure Shada with Romana II and K-9 Mark II
Beat - p - 5th Doctor, Tegan, Turlough - Eye of orion, alien world, time unknown. The Doctor takes ill and travels to gallifrey
Beat - q - 5th Doctor, Tegan, Turlough, Borusa - Gallifrey, panopticon - lots of shenannigans. but after the first 3 doctors have arrived in the death zone, they travel to the death zone
Beat - r - 5th Doctor, Tegan, Turlough, Borusa, Master, Rassilon - Gallifrey, death zone

if you want to put them in date order, it's something like

b
i
o
m
e
h
g
l
a
d
p
n
c,f,j-k,q-r are pretty much concurrent, but j lines up with q, k lines up with r, c and f span j and k as well as q and r
I think that bit makes sense, not sure, I am quite tired.

The key takeaway is that the fifth Doctor is the lead doctor, so unless explicitly noted, any angtagonists are to be tagged with him. Other companions are with their traditional Doctors, unless we have something to show that a particular Doctor travelled with a particular companion. In this case, the Brigadier is not generally considered a traditional 2nd Doctor companion, but there is a scene where they meet up and travel together, so it stays that way for the rest of the story.

Note, some sources list Liz, Mike Yates, Jamie and Zoe as appearing in this story, but they're just phantoms