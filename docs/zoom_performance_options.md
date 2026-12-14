# Zoom performance: findings and options for lower spec systems (14 Dec 2026)

## What was measured

Software rendering (no GPU) in a headless Chromium, canvas 1800 by 900, all Doctors (7,017 route frames), run with `tools/bench_zoom.py`:

| Case | Opens in | Playback |
|---|---|---|
| 2D, pixel ratio 1 | 0.4 s | 60 frames a second |
| 2D, pixel ratio 2 | 0.5 s | 56 frames a second |
| 3D, pixel ratio 1 | 0.3 s | 53 frames a second |
| **3D, pixel ratio 2** | 0.4 s | **6.6 frames a second** |

* Building the route takes 5 ms and building all frames 47 ms; JavaScript is 7 to 22 percent of the time. Memory is small (about 45 MB).
* Curved lines, all labels, shadows, text, dashed lines, ellipses and the band backgrounds make no measurable difference.
* The one real cost is the 3D background grid: about 3,000 line segments drawn in two strokes on every frame. Switching strokes off takes 3D at pixel ratio 2 from 6.6 to 60 frames a second. Cutting the canvas to pixel ratio 1.5 gives 7.8, and to 1 gives 42, so the cost grows steeply with pixel count.
* **Correction.** My first figures (21 s to open, under 1 frame a second) were wrong. The test browser could not load the app's stylesheet, so the main canvas grew and redrew itself in a loop. `bench_zoom.py` now injects the missing rules when that happens.

## Options, best first

1. **Adaptive resolution (automatic).** Watch the average frame time over about 30 frames; if it is above about 33 ms, step the Zoom canvas scale down 2, 1.5, 1.25, 1 (and back up when frames take under about 12 ms). Measured effect on the worst case: 6.6 to roughly 45 frames a second. Cost: a slightly softer picture on slow machines; about 30 lines; low risk. Recommended.
2. **Lighter 3D grid.** Cap the grid at about 1,200 segments (shorter radius, wider spacing) or draw only the major lines when frames are slow. The grid is the one drawing step that matters, so this attacks the cause. Low risk; the look of 3D changes a little.
3. **Performance setting (manual): Auto, Full, Light.** Light means pixel ratio 1, straight lines, key labels only, no minor grid and a 40-frame trail. Gives the person control, but needs a place in the interface.
4. **Cap the main plot's pixel ratio at 2.** `resizeAndRender` uses the raw device pixel ratio; on a 3x screen the main canvas is 9 times the pixels of 1x. It only redraws on change or in pulse and spin animations, so the gain is modest.
5. **Shorter trail on slow frames** (120 down to 60). Small gain; the trail is not the bottleneck.
6. **Cache the band background** to an offscreen canvas. Small gain; not the bottleneck.

## Not worth doing

Removing shadows, text, curves or dashes (no effect), or reducing the number of frames in the route (opening already takes under half a second).

## Next steps

Run `python3 tools/bench_zoom.py --dpr 2 --3d` on a real low-spec laptop and a tablet before and after options 1 and 2, and keep the numbers with the PR. An `?perf=1` on-screen frame-rate readout would make field testing easier.

## Built (14 Dec 2026, on the PR for options 1 and 2)

Options 1 and 2 are in `index.html`. Zoom measures the average frame interval every 30 animated frames. Above 40 ms it steps down a level (canvas scale 1, 0.75, 0.6, 0.5 of the screen's pixel ratio, never below 1 pixel per CSS pixel); at level 1 half of the minor 3D grid lines are dropped, at level 2 and beyond all of them (the major lines stay). Four fast checks (under 20 ms) in a row step back up one level; if the step up is slow again, that level becomes the floor until the page is reloaded. Gaps over 250 ms (a hidden tab) are ignored.

Measured with `tools/bench_zoom.py`, software rendering, 1800 by 900, all Doctors:

| Case | Before | After |
|---|---|---|
| 2D, pixel ratio 1 | 60 frames a second | 60 (level stays 0) |
| 2D, pixel ratio 2 | 56 | 59 (level stays 0) |
| 3D, pixel ratio 2 | 6.6 | settles at level 2 within about 7 s, then 40 to 50 (24 averaged over the first 8 s including the slow start) |

Tests: `tools/test_zoom_branches.py` (step down, limit of 3, ignored gaps, step up after four fast checks, floor after a slow step up) and `tools/test_zoom.js` (89 checks) pass, as do the other two suites. Still to do: run the benchmark on a real low-spec machine; the thresholds (40 ms, 20 ms, 30 frames) are first guesses.
