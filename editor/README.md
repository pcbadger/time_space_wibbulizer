# Graph Lord · Beat desk

Local pre-alpha for one person using a working copy of the repository. Python 3.9+ and a modern browser. No pip, database, API credentials or external web assets.

## Run

Download and extract the **whole branch** or check it out with Git. Keep the editor folder next to data and docs. On Windows double-click **editor/Start.cmd**. From the repository root you can also run:

    python editor/app.py

Use python3 on systems where that is the Python 3 command. Leave the window open. If the browser does not start, copy the local address it prints. Stop with Ctrl+C. Use one tab at a time. In Git, switch to a work branch before saving. Extracted ZIPs work without Git.

## Try it

1. Find a title or ID. Search also covers places and cast. The first checkbox selects **all filtered results**, across pages. Clear resets selections. The URL remembers filters, sort and beat.
2. Edit a year, location, band or note. Drag the local chart for both year and Y. The ring previews the draft. A decimal equivalent does not establish a month. Set the display label and provenance separately. Type a known location for an unambiguous Y match or enter a band manually.
3. Personal order is independent of year and master order. Enter a slot directly or target an ordered beat in the same group. Before/after uses the gap outside the target's tied group, without renumbering the rest. Fractional slots are experimental. This edits mainlineOrder, not the JSON array sequence.
4. Save edits appends the selected beat's changed fields immediately to docs/eyespider_combined_list/beat_corrections_v1.csv. The existing builder reads this field route, including mainlineOrder. No mandatory reason, approval or commit. An optional reason, OS username and UTC time go in the reason column. Discard drops one draft. Unsaved drafts disappear on reload. Undo appends the previous values for the latest saved action in this server session. A missing field restores as JSON null.
5. Review weak shows default/proxy locations and uncertain dates. Skip lasts for this queue session. Use proposed year appears if the checkout includes present_day_interp_v1.csv from PR 74. Batch operates on saved values, shows the exact affected fields and skips unavailable cast fields. Changes shows session diffs and the last 200 editor rows.
6. Preview build runs the checkout's build_v2.py in a temporary copy of its inputs. It compares editor fields with the output, including overrides such as AHistory, then discards the temporary data. Run only from a trusted checkout. No production JSON, master or transit edits. Inspect the CSV diff yourself before sharing it.

## Limits

This is an editing desk, not a release pipeline. No Git automation, id_maps, full test runner, split/merge/add, parked rows, variants, spin-offs or private evidence store. Evidence comes from the built fields, optional proposals and TV neighbours in master order. The chart is a local projection. A free-typed place is saved on that beat and becomes a suggestion. No separate gazetteer file. The tool does not enforce continuity, date precision or TV order. Later build passes can override saved fields. Friends and foes supplied by the pass 2 cast table are read-only because the builder rejects earlier overrides. Existing notes and sources may need manual reconciliation. Undo applies to the current server session only.

Run the small isolated tests with `python editor/test_editor.py`. They exercise CSV preservation, undo, batch rejection and a simulated downstream override.
