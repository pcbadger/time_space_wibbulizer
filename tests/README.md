# tests/

Python and browser tests for the app (`index.html`). Run each from the repository root; they need Python Playwright with Chromium.

| Script | Checks |
|---|---|
| `test_graph.py` | Graph rendering and trajectory for a Doctor data file (`--data`, `--screenshot`) |
| `test_interface_controls.py` | Controls, portrait manifest, Zoom start, Embiggen, speed |
| `test_panels.py` | Collapsible panels |
| `test_search.py` | Search box |
| `test_zoom_branches.py` | Zoom performance step-down/step-up branches |

`test_graph_output_2026-12-11.txt` is a saved run of `test_graph.py`.

Also here: `test_zoom.js` (Node test of the Zoom model: `node tests/test_zoom.js`) and `test_p2_period.py` (data pipeline wiki period rules: `GL_REPO=$PWD python3 -I tests/test_p2_period.py`). CI: `.github/workflows/interface-regression.yml` runs `test_graph.py` and `test_interface_controls.py`.
