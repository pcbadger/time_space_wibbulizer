# Graph Lord · Beat desk

Local pre-alpha for one person using a working copy of the repository. Python 3.9+ and a modern browser. No pip, database, API credentials or external web assets.

## Run

Download and extract the **whole branch** or check it out with Git. Keep the editor folder next to data and docs. On Windows double-click **editor/Start.cmd**. From the repository root you can also run:

    python editor/app.py

Use python3 on systems where that is the Python 3 command. Leave the window open. If the browser does not start, copy the local address it prints. Stop with Ctrl+C. Use one tab at a time. In Git, switch to a work branch before saving. Extracted ZIPs work without Git.

## Try it

1. Find a title or ID. Search also covers places and cast. The first checkbox selects **all filtered results**, across pages. Clear resets selections. The URL remembers filters, sort and beat.
2. Edit a year, location, band or note. Drag the local chart for both year and Y. The ring previews the draft. A decimal equivalent does not establish a month. Set the display label and provenance separately. Type a known location for an unambiguous Y match or enter a band manually.
3. Quick move sets a draft immediately after the chosen story. Save edits applies it. Anchor stories supports a wider interval. An omitted end defaults to the first or last ordered story. Leave both blank to keep existing order. Seamless reserves a connection against automatic placement. The final An Unearthly Child beat and The Daleks are linked by default. Existing rows in that interval are preserved.
4. Save edits appends the selected beat's changed fields immediately to docs/eyespider_combined_list/beat_corrections_v1.csv. The existing builder reads this field route, including mainlineOrder. No mandatory reason, approval or commit. An optional reason, OS username and UTC time go in the reason column. Discard drops one draft. Unsaved drafts disappear on reload. Undo appends the previous values for the latest saved action in this server session. A missing field restores as JSON null.
5. Review weak shows default/proxy locations and uncertain dates. Skip lasts for this queue session. Use proposed year appears if the checkout includes present_day_interp_v1.csv from PR 74. Batch operates on saved values, shows the exact affected fields and skips unavailable cast fields. Changes shows session diffs and the last 200 editor rows.
6. Preview build runs build_v2.py on temporary inputs and checks for conflicts. Deploy is a separate local action. Run only in a trusted checkout.

## Limits

This is an editing desk, not a release pipeline. No Git automation, id_maps, full test runner, split/merge/add, parked rows, variants, spin-offs or private evidence store. Evidence comes from the built fields, optional proposals and TV neighbours in master order. The chart is a local projection. A free-typed place is saved on that beat and becomes a suggestion. No separate gazetteer file. The desk protects TV order and boundaries. It cannot verify narrative continuity or date precision. Friends and foes supplied by the pass 2 cast table are read-only because the builder rejects earlier overrides. Existing notes and sources may need manual reconciliation. Undo applies to the current server session only.

Run the small isolated tests with `python editor/test_editor.py`. They exercise CSV preservation, undo, batch rejection and a simulated downstream override.

## Timeline, confidence and JSON

Doctor’s timeline is the default. Catalogue order is the position in the master list. Where the group has no recorded personal TV slots, ≈ marks a catalogue-based fallback. Extra TV scenes without positions can share their numbered story's slot. Unplaced rows sort last. An exact TV search filters media even with All media selected.

Date, place, shared cast and relative order ratings live separately in v2.dateRating, v2.placeRating, v2.castRating and v2.orderRating. Unknown means unrated. None means looked at once with no supporting evidence found (it does not mean the stored value is wrong). A migrated none (an interpolated, inferred or placeholder value already assessed as unsupported) is not a claim that a fresh lookup took place. The date and place ratings are derived at build time from the legacy `dateConfidence` and `locationConfidence` labels through `docs/eyespider_combined_list/confidence_map_v1.csv`. A rating set in the editor or by a correction row is kept (including none and unknown) and carries no migration note; `v2.dateRatingBasis` and `v2.placeRatingBasis` appear only on migrated values and record the legacy label used, not a fresh lookup. An unmapped label stops the build. Legacy confidence descriptions remain intact. The fixed high order rule uses TV category plus a numbered episode ID, excluding minis, footnotes and decimal extras. This is a heuristic, not a runtime audit. Unclear prose and video stay unclassified.

Year is the single date or the start of a range when Date range end is populated. Export resolves ranges to midpoints. Story bounds use the midpoint of the largest available gap after excluding seamless intervals. Existing personal positions remain independent of calendar dates. The editor and standalone builder share the timeline rules. The CSV stores the bounds and IDs.

- JSON ↓ saves the selected Doctor’s complete file with saved edits, without running the pipeline. Unsaved drafts are excluded.
- Preview build → Download rebuilt Doctor JSON files downloads a ZIP after a successful builder run. Check any conflicts before using it. The editor checks saved decisions against the rebuilt files.

The preview ZIP and Deploy use the exact Doctor files written by the builder. The separate single-Doctor download is a working copy. A clean preview with no changes offers no deployment. The first timeline migration can change files without manual edits, including the new Doctor 16 dataset.

Run `python editor/test_deploy_roundtrip.py` to exercise Save, Preview, Deploy and a separate rebuild in a disposable copy. If saved constraints conflict at startup, check the displayed correction record numbers and restart after repair.

## Deploy locally

Save all drafts, then Preview build. A clean audit with no field conflicts and at least one changed Doctor file enables the red DEPLOY button. Yes backs up every top-level data/*.json file to a timestamped ZIP under data/archive, verifies the archive, and replaces only changed Doctor files in the reviewed preview. The archive includes non-Doctor JSON for recovery. The editor never deploys other datasets or pushes to Git. Re-preview after any change. Run on a work branch or an extracted copy. Stop the server before restoring files from a backup. CSV history survives a JSON restore.

## Timeline revision

The desk opens on The Doctor is Loomed. Choose **Advanced** to edit the flags, main Doctor, boundary role and scene participants. Use the flag filter to review bulk assignments. See [the movement rules and ID list](../docs/build_guide.md#doctors-timeline-and-the-beat-editor).

The initial revision is visible in the editor before publishing any JSON. To try the main console with the new beats, extract the preview ZIP into the data folder of a separate disposable checkout and serve that checkout locally. The original checkout stays unchanged. Keep the editor Python modules together with the builder for standalone rebuilds.
