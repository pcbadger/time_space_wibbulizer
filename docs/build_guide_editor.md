# Graph Lord · Editor build guide

[General guide and file list](build_guide_general.md) · [App guide](build_guide_app.md) · [Quick start](../README.MD)

> **Authority and release gate:** Follow the [general guide's decision-status policy](build_guide_general.md#decision-status-and-authority). An owner request for editor behaviour does **not** by itself approve the builder migration, replacement of local data, changes to frozen catalogues, or a GitHub merge. A successful Preview build is a technical check, not release approval. For the 17 December timeline changes, the general guide explicitly records **release decision pending**; preserve that hold until the owner approves the exact scope.\n\nThe Beat desk is a single-user, local pre-alpha. It opens a working projection of the Doctor files. **Save edits records a correction. Preview build checks the rebuilt data. DEPLOY replaces local Doctor files only after confirmation.** Those actions are separate.

## Start the desk

Extract the whole project or use a working branch. Keep `editor/` beside `data/`, `docs/` and `exchanges/`. Run from the repository root with Python 3.9 or later.

| System | Start |
|---|---|
| Windows | Double-click [Start.cmd](../editor/Start.cmd) or run `py -3 editor/app.py`. |
| macOS and Linux | Run `python3 editor/app.py`. |

The server binds to `127.0.0.1` on an available port and prints the address. Use `--no-browser` to open it manually. Use one tab and keep the terminal open. Stop with Ctrl+C. The console’s static server cannot serve editor saves. Do not open the editor HTML directly.

| Component | Responsibility |
|---|---|
| [app.py](../editor/app.py) | Start the local HTTP service, load records, validate saves, maintain history, export JSON and run previews. |
| [index.html](../editor/index.html) | Render the desk, hold unsaved drafts by ID and request changes from the local service. |
| [chronology.py](../editor/chronology.py) | Initialise the timeline, expand linked edits and enforce Doctor and boundary rules. |
| [timeline.py](../editor/timeline.py) | Classify media, identify TV anchors, resolve ranges and order constraints, and project JSON. |
| [deployment.py](../editor/deployment.py) | Check the approved snapshot, verify the backup and install changed files with rollback on failure. |

The builder imports the Python modules too. Keep them together. Preserve the local Host check and per-session request token. A Git checkout must be on a named work branch to save or deploy. An extracted working copy needs no Git setup.

## Find a beat

Use the Fifth Doctor’s steel-grey console as the visual reference. Keep the View selector beside the title. Alternate charcoal and warm panels for Time, Place, Doctor’s timeline, Cast and Notes.

- **Doctor’s timeline** comes first and is the default. Start on First even though Fugitive precedes First in the underlying order. Calendar year sorts by the plotted year. Catalogue order shows the source list position, previously called master order.
- Search across ID, title, cast, medium and place. An exact `TV` search works under All media. Clearing a search must retain and scroll to the selected ID when still visible. Test by finding and selecting *The Romans*, then clearing the query.
- Group Date, Place and Timeline under **Confidence**, centred over Place with a connector to each drop-down. Keep Doctor, medium and flags as independent filters. Use **high, medium, low, unknown** for each rating. Unknown replaces None in ratings.
- The story and Doctor cell carries the media colour. Novel is gold, Stage cyan, Short story orange, Footnote pink and Game lime. The three unresolved classes share the dark-to-bright red pulse. Display Live as Stage, Interactive as Game and Untelevised as Footnote. Split prose into novel or short story and video into TV or mini only with supporting classification.
- Show footnotes by default. Preserve the distinction between a filtered-out row and a retired ID. Parked, non-plot, variant-scope and pre-Hartnell records are outside the ordinary editing list. The desk does not edit the separate spin-off and variant files.

## Edit a beat

### Time and place

Enter the year by keyboard or arrows. A focused date input must ignore wheel changes. Leave **Date range end** empty for a single date. Otherwise Year is the range start. Do not add a separate range-start box. The build preserves the endpoints and plots their midpoint. For example, 1980 through 1990 plots at 1985. Reject reversed ranges. A displayed decimal month is an approximation.

Date source and Place source offer **Story text, Tardis Wiki, AHistory, Owner, Inferred**. Source, confidence and status have different jobs. Status stays out of the form. Preserve the full display label and evidence, and check labels after moving points. A known location supplies Y only when the match is unambiguous.

### Drag to place

The `plot` canvas shows the current Doctor’s nearby beats. The stored point is filled and the draft is a ring. Dragging changes **both year and Y**. Use the fields for one-axis precision.

1. Choose a Band in Place. The chart should immediately show its name, numeric limits and vertical zoom. Keep an existing coordinate inside the same band. Selecting a different band can create a draft.
2. The selected band fills the usable plot height. Earth spans `6 ≤ Y < 7`, so dragging to the upper edge must stop at 6.99. Parallel Earth spans −1 to 0. Gallifrey spans 13 to 14. The Vortex view includes older values down to −4.
3. Toggle Labels without resetting the selected scale. Keep the scale when opening Advanced. All bands restores the full view. Discard clears the selected beat’s draft and zoom choice. Zooming back out alone does not undo edits.

### Doctor’s timeline

Follow the [movement rules](build_guide_general.md#movement-rules-in-priority-order). The UI displays Protected order or Fixed anchor when appropriate. Keep full-length TV confidence high. Other stories express relative order, with room for later insertions.

| Control | Behaviour |
|---|---|
| Quick move | Select a target to propose the position immediately after it. The desk clears earlier bounds and seamless settings for the moved beat. Review and save. |
| Before | First field in Anchor stories. This is the later limit. Blank defaults to the last available story. |
| After | Second field. This is the earlier limit. Blank defaults to the first available story. |
| Seamless | Each side has its own checkbox. Keep new automatic placements out of that connection. |

Leave both anchors blank to retain existing order. The resolver uses stable IDs, removes seamless intervals and chooses the midpoint of the widest remaining interval. Reject loops, crossed limits, invalid Doctors and exhausted gaps. Quick move can offer Before first beat when the movement rules permit it. Keep raw personal slot and Move controls out of the form.

Strip the leading catalogue prefix through the first spaced hyphen. For duplicate titles append the Doctor number or name. For duplicates within one incarnation also append place and date. If still ambiguous, show the ID. Store the ID even when a label changes.

### Advanced, cast and notes

Open **Advanced** in the header. Use checkboxes for multi-Doctor story, multi-Doctor beat, regeneration, variant, fixed anchor, flashback and flashforward. Main Doctor is a single selector supporting numbers and named incarnations. Doctors present is a multiple selector. Unknown and No Doctor have different meanings.

Changing a boundary role fixes the new endpoint and releases the previous holder of that role, subject to validation. Do not move a protected beat by combining a flag change and a position change in one save. Check shared endpoints and linked story edits in Changes.

Cast confidence applies to Friends, Foes and Monsters together. Fields supplied by the pass 2 cast file are read-only for friends and foes. Use Notes for context and the optional save reason for the audit trail.

## Save, review and undo

- Drafts live in the browser. Save the selected beat before reloading. Discard removes its draft. Changing a draft invalidates the visible deployment approval.
- **Save edits** appends one row per changed field to `docs/eyespider_combined_list/beat_corrections_v1.csv`. Keep the header `beat id,field,new value (JSON),reason`. Encode booleans, lists and null as JSON values. Preserve the Desk prefix, UTC timestamp, local username and reason.
- **Changes** shows session differences and the latest 200 desk rows. **Undo** appends the previous values for the latest saved action in this server session. Keep the previous rows.
- **Review weak** queues uncertain placements. Skip affects the current queue. If present, Use proposed year records an order-based proxy. It is not independent dating evidence.
- **Batch** uses saved values. The header checkbox selects all filtered pages. Review changed IDs and fields before applying date shifts, locations, Y or cast edits. Range shifts must move both endpoints. Skip protected cast fields.

## Export, preview and deploy

| Action | Result |
|---|---|
| JSON ↓ | Download the complete selected Doctor dataset with saved edits. No full rebuild or unsaved changes. |
| Preview build | Rebuild isolated inputs, check the audit and saved decisions, then offer a ZIP of Doctor files. |
| DEPLOY → Yes | Archive current top-level JSON and install only changed Doctor files from the approved preview. |

Save or discard outstanding drafts first. Preview uses a temporary root, sets `GL_REPO` and runs the builder with the current Python interpreter. A successful process alone is insufficient. Require zero audit problems, no conflicting saved fields and the expected file and ID sets. Check a proposed change using **LOAD JSON** in the app before deciding to deploy.

A passed preview enables the red **DEPLOY** button. It asks **are you sure?**. No cancels. Yes checks the approved snapshot, creates a timestamped ZIP in `data/archive/`, verifies contents and hashes, checks the inputs again, then replaces changed files. The current deployment logic permits a new `doctor_16.json`. It does not publish the manifest, spin-offs or variants. Nothing is pushed to GitHub.

If files or corrections changed, preview again. After a local deployment, reopen the editor and reload the console. To restore a backup, stop the desk and compare the archive inventory first. A newly created Sixteen file may be absent from the backup. Restoring JSON does not undo appended CSV edits.

## Regression checks

From the project root run `python editor/test_editor.py`, `python editor/test_chronology.py` and `python tests/test_editor_ui.py`. The last needs Playwright and Chromium. Exercise deployment only in a disposable copy.

Verify a cleared bulk flag after save, preview, reopen and rebuild. Confirm a second unchanged build produces no changes. Check wrong-side anchors, the seamless gap, The Romans selection, TV search, Stage, labels and band edges. At 390 and 1440 px confirm the Confidence caption stays over Place.
