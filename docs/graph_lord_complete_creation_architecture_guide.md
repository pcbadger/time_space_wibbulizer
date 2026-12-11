# Graph Lord — Master Creation & Architecture Guide (Doctors 1–15)

This guide consolidates the architectural structure, visual themes, coordinate projection, spatial bands, story catalog conventions, companion worldlines, and interactive controls used in the **Graph Lord** TARDIS Space-Time Telemetry application.

## 1. Core Architecture & Single-File Mandate

* **Single-File Application:** Built as a self-contained HTML/CSS/JS console with responsive controls, custom console themes (`allthemes.css` / `graph_lord_themes.css` plus optional `📂 LOAD JSON` / `🎨 LOAD CSS` via the `🐛` debug drawer), and a 2D `<canvas>` telemetry viewport (`#telemetryCanvas`).

* **Layout Structure:**

  * **Top Header:** Status LED, title/era banner, console drum picker, incarnation filters (`ALL`, `1`–`15`, `W`), physical emoji-only category buttons (`📺`, `🛸`, `📖`, `🎧`, `💬`, `🎭`, `🎮`, `🎬`, `📜`, `⑂`), collapsible debug drawer (`🐛`), and `HIDE CONTROLS` / `HIDE TELEMETRY` toggles.

  * **Collapsible Controls Bar:** Scale presets (`FULL`, `CORE`, `CLASSIC`, `MODERN`, `RESET`), step/plot/pulse/fade/rainbow/speed/line controls, `CREW:` selector, and `LABELS` toggle.

  * **Spatial Left Rail (`SPACE`):** Band selector dropdown (`-03` through `13`), `⌖ CENTRE` toggle, vertical `Focus` and `Anchor` sliders, and live `B` readout.

  * **Monitor & Bottom Focus Bar:** `#canvasWrapper` (`min-h-[340px]`) with `<canvas id="telemetryCanvas">`, hover tooltip, `MAX FOCUS` rotary dial (`1.0×`–`10.0×`), `↔ Time Focus` slider, and `⌖ Temporal Orbit` slider.

  * **Right Telemetry Sidebar:** Beat counter with `◀` / `▶` buttons, incarnation/era badges, clickable story title (`#insTitle`), location, Temporal X-Axis, Spatial Y-Index, Category/Transit readout, clickable `Active Crew` buttons, event log, Cartographer's log, and story jump dropdown.

## 2. Mathematical Coordinate System (Space & Time)

### A. Temporal X-Axis (`Symlog` + Focal Warp)

* **Series Origin Anchor (`X = 0`):** `1963.896 CE` (**November 23, 1963**, 76 Totter's Lane, Shoreditch).

* **Symmetric Logarithmic Transform (`symlog`):**
  

  $$
  \text{symlog}(y) = \operatorname{sign}(y - 1963.896) \cdot \log_{10}\!\left(1 + \frac{\vert{}y - 1963.896\vert{}}{50}\right)
  $$

* **Focal Lens Warp:** Warps normalized temporal positions around `state.timeAnchorYear` according to `getTimeFocusK()`, allowing users to zoom into specific eras or decades (`±1 DECADE`) while retaining outer context.

### B. Spatial Y-Axis (`-03` to `13` Bands)

* **`-03` (`-3.999` to `-3.000`):** Vortex & Dimensions (`-3.050` to `-3.900`), with axis floor padding down to `MIN_SPACE_Y = -4.0` and ceiling `MAX_SPACE_Y = 14.2`.

* **`-02` (`-2.999` to `-2.000`):** Pocket Universes (`-2.210`).

* **`-01` (`-1.999` to `-1.000`):** Parallel Earths (`-1.200` to `-1.420`).

* **`00` (`0.000–0.999`):** Totter's Lane (`0.000`).

* **`01` (`1.000–1.999`):** Greater London.

* **`02` (`2.000–2.999`):** Home Counties.

* **`03` (`3.000–3.999`):** England.

* **`04` (`4.000–4.999`):** United Kingdom.

* **`05` (`5.000–5.999`):** Europe.

* **`06` (`6.000–6.999`):** Earth (Global).

* **`07` (`7.000–7.999`):** Earth Orbit.

* **`08` (`8.000–8.999`):** The Moon.

* **`09` (`9.000–9.999`):** Inner Solar System.

* **`10` (`10.000–10.999`):** Outer Solar System.

* **`11` (`11.000–11.999`):** Human Empire & Deep Space.

* **`12` (`12.000–12.999`):** Alien Worlds.

* **`13` (`13.000–13.999`):** Gallifrey (`13.050`–`13.300`).

## 3. Story Categories, Crew Filtering & Branch Nodes

* **Nine Story Categories + Variants:** Each beat carries a `category` (`tv`, `spinoff`, `novel`, `audio`, `comic`, `stage`, `game`, `short`, `untelevised`) and optional flags (`regen`, `echo`, `variant`), toggled via the 3-state physical buttons (`ON` → `HIGHLIGHT` → `OFF`).

* **Individual Companion Identities:** Ian Chesterton, Barbara Wright, Ben Jackson, Polly Wright, K9 Marks I–IV, Madame Vastra, Jenny Flint, and Strax are tracked individually rather than merged into pair/group labels.

* **Companion Timeline & Branch Nodes:** Selecting a companion from `CREW:` or clicking their name in **Active Crew** filters the plotted beats to that companion's timeline and renders clickable nodes along their `companionBranches` path—including branch endpoints such as Jamie's return to 18th-century Scotland.