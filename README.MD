# Graph Lord

Explore the Doctor’s journeys in time and space. A **beat** is one stop in a story. The console plots beats and plays journeys. The editor changes their dates, locations, cast and personal order.

[App quick start](#run-the-app) · [Controls](#app-controls) · [Editor quick start](#run-the-editor) · [Editing guide](#use-the-editor)

## Run the app

Download and extract the whole project or check out the branch. Open a terminal in the folder containing `index.html`, `data` and `editor`. Use Python 3.9 or later and a current desktop browser. No Python packages are required to run either app.

| System | Start the local web server |
|---|---|
| Windows PowerShell | `py -3 -m http.server 8000 --bind 127.0.0.1` |
| macOS Terminal | `python3 -m http.server 8000 --bind 127.0.0.1` |
| Linux terminal | `python3 -m http.server 8000 --bind 127.0.0.1` |

Open [Graph Lord on this computer](http://127.0.0.1:8000/). Keep the terminal open. Press **Ctrl+C** there to stop the server. If Windows has no `py` launcher, use `python` in place of `py -3`.

### Load the JSON and portraits

**Load the story JSON for the full timeline and the portraits for character images in Zoom.** The local server lets the app fetch both automatically where available. Opening `index.html` directly can block those requests. If you see sample data or plain dots, use the steps below.

1. **Story JSON** — Click the 🐞 button beside the title and choose **LOAD JSON**. In `data/`, select all the `doctor_*.json` files together, plus `spinoffs.json` and `variants_apocrypha.json` if wanted. Use Ctrl-click on Windows/Linux or Command-click on Mac. Choose **Open**. Skip manifests and archives. Each successful import replaces the displayed dataset, so select everything you want in one batch. Check the beat count on the console.
2. **Portraits** — Reopen 🐞 and choose **LOAD PORTRAITS**. Extract any portrait ZIP first. Select the image files together and choose **Open**. Use PNG, JPEG, WebP or GIF up to 10 MiB each. Match the character name, for example `Susan Foreman.webp` or `5th Doctor.png`. Start **🧐 Zoom** on a matching beat to check. Missing portraits appear as dots.
3. **Automatic portraits** — For repeat use, put the images in `assets/portraits/` and list the filenames in `assets/portraits/manifest.json`, for example `["Susan Foreman.webp", "5th Doctor.png"]`. Reload through the local server. Manual imports last for the current page session.

The drawer closes after a successful load. The bug button stays visible. **LOAD CSS** accepts `allthemes.css` if the console themes are missing.

## App controls

| Control | Action |
|---|---|
| 🐞 Debug | Open the JSON, portraits and CSS loaders. |
| ALL / Doctor / W | Show all journeys, one incarnation or War. Repeat 9, 10, 13 or 14 to cycle alternatives. |
| Theme drum | Scroll or drag to change the console design. |
| Media icons / variants | Cycle each category through highlighted, hidden and visible. |
| Temporal orbit | Cycle seven calendar windows. Reset restores the full timeline. |
| Companion / foe | Filter the displayed journeys by character. |
| Search | Find a beat and select a result to inspect it. |
| Jump | Go directly to a visible beat, including Sixteen when loaded. |
| ◀ / ▶ | Step through the filtered sequence. |
| 📈 Plot | Play the route while following the current beat. |
| 📍 Static plot | Play the route with the current time and space anchors held steady. |
| 🧐 Zoom | Follow the Doctor and cast from the selected beat. Press again or Escape to exit. |
| ✨ Pulse | Trace the route with a glowing trail. |
| 🌘 Fade | Dim earlier or distant paths. |
| 🎲 3D | Toggle the personal timeline depth axis. |
| Rotation pad | Hold and drag to turn and tilt together. Hold Shift to roll. Release to stop. |
| Pad arrows / centre | Rotate one axis or toggle automatic spin. |
| 🌈 Colour | Switch between incarnation colours and a progression through the spectrum. |
| 〰️ Curves | Switch between straight and curved paths. |
| 🎼 Pitch | Sonify position and travel. |
| 🎵 Timbre | Change the instrument sound by media and console era. |
| 🎶 Harmony | Add crew chords and event swells. |
| 🏷️ Labels | Cycle automatic, all and hidden labels. |
| ✏️ Width | Cycle the thickness of the plotted lines. |
| Speed | Adjust playback speed. |
| Space focus | Expand the spatial scale around the current focus. |
| Time focus | Expand the calendar scale around the current focus. |
| Z focus | Expand personal order in depth and enable 3D. |
| Max Focus / Embiggen | Drag vertically or scroll to boost focus, or enlarge Zoom nodes. Double-click to reset. |
| Magnify | Enlarge the normal viewscreen image. |
| Reset | Restore the full view, neutral focus and camera angles, and stop rotation. |
| Story title | Highlight related beats of the selected story. |
| Edge tabs | Show or hide the control and telemetry panels. |
| Espresso / Jukebox | In the Fifteenth theme, toggle the coffee display or play the console music. |

The Doctor buttons stop at Fifteen. Sixteen is available through **ALL**, search, Jump and Zoom once `doctor_16.json` is loaded. Future numbered files can be listed in the `datasets` array of `data/manifest.json` or imported manually.

## Run the editor

Use an extracted working copy or a non-main Git branch. In a second terminal at the project root, run the command for your system. The editor starts its own local server on a separate port.

| System | Start the editor |
|---|---|
| Windows | Double-click `editor\Start.cmd` or run `py -3 editor/app.py`. |
| macOS | `python3 editor/app.py` |
| Linux | `python3 editor/app.py` |

If the browser does not open, copy the address printed by the editor. Keep one editor tab open and press **Ctrl+C** in its terminal when finished.

## Use the editor

1. **Find a beat.** Choose Doctor’s timeline or calendar view. Search by title, ID, location or cast. Filter by Doctor, medium, flags or Date, Place and Timeline confidence.
2. **Set time and place.** Enter a year, optionally add a date range end, then choose the sources and confidence. A range builds to its midpoint. Select a spatial band to zoom the plot. Drag horizontally for year and vertically for position. The ring shows your draft. Select All bands to zoom back out.
3. **Place a story.** Quick move puts it after the selected story. For an interval, choose the later **Before** anchor and earlier **After** anchor. A missing bound uses the end or start respectively. Seamless closes a gap to automatic placement. Fixed anchors stay put.
4. **Check cast and flags.** Edit friends, foes, monsters, cast confidence and notes. Advanced reveals the main Doctor, Doctors present, regeneration, flashbacks, flashforwards and boundary controls.
5. **Save or discard.** Save edits appends corrections to `docs/eyespider_combined_list/beat_corrections_v1.csv`. Discard drops the current draft. Changes shows the history. Undo reverses the latest save in this session. Unsaved drafts disappear on reload.
6. **Review in bulk.** Review weak queues uncertain beats. Select rows for Batch and check the proposed changes before applying them.
7. **Check the result.** JSON ↓ exports the selected Doctor’s saved file. Preview build rebuilds in a temporary folder and offers a ZIP. To try the preview in the console, extract it and use **LOAD JSON** on the rebuilt files.
8. **Deploy locally only when ready.** After a clean preview, **DEPLOY → Yes** archives the top-level JSON files in `data/archive/` and replaces changed Doctor files locally. Reload the console to see them. Deployment does not push to GitHub.

See the [editor notes](editor/README.md) and [timeline rules and fixed boundaries](docs/build_guide.md#doctors-timeline-and-the-beat-editor).
