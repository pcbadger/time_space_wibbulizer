# Graph Lord editor app: outline (Clive, 16 Dec 2026)

Requested by The Dude: edit time, place and order of existing beats without hand-editing JSON or dragging cells in a spreadsheet.
Priorities: (1) time, place, order of existing beats; (2) cast; (3) split, merge, add (much lower). Alpha: no spin-offs, no variants.
This is an outline only. Nothing here is built.

## 1. Principle: the editor writes the sanctioned routes, never data/*.json

`data/*.json` is built by `build_v2.py` and must stay read-only. The editor therefore produces *changes*, not data:

| What the user edits | Written to | Already read by build_v2? |
|---|---|---|
| year, yearLabel, dateConfidence, location, y, note, v2.dateStatus, v2.dateSource, v2.locationStatus, v2.locationSource | `beat_corrections_v1.csv` (beat id, field, new value as JSON, reason) | yes |
| order within the mainline | new `beat_order_v1.csv` (beat id, new mainlineOrder or "after beat id", reason): needs a small build_v2 step | no (to build) |
| cast | `beat_corrections_v1.csv` fields for friends/foes, or the existing `cast_removals_v1.csv` | partly |
| split / merge / add / drop | `split_beats_v1.json`, `dropped_new_beats_v1.csv`, new master CSV rows | yes (freeze override needed) |

Every edit carries a required reason and the editor's user name. The editor never deletes a correction row: a later row for the same beat and field wins, and the history is the audit trail (build_v2 already lets later rows override). "Undo" appends a row restoring the old value.

## 2. Architecture (alpha)

- A local tool run from the repo: a small Python server (stdlib only, no installs needed) serving a single-page browser app, so The Dude edits in the browser and the tool writes CSV rows into a branch checkout.
- Data in: the built `data/*.json` (read-only) for display, plus the corrections CSV to know what is already overridden.
- Data out: appended CSV rows, then "Rebuild" runs `build_v2.py`, `id_maps.py` and the tests, and shows the audit (problems 0, changed beats) before anything is committed.
- Git is the save system: each editing session works on a branch the user owns (`editor-<name>-<date>`), "Commit" makes one commit with the CSV rows and rebuilt data, "Open PR" uses the existing `gh api` route. The editor can never merge. Merging stays The Dude's.
- No database. State is the repo.

## 3. Screens

1. **Timeline list** (home). One row per beat in chronological or mainline order, filter by Doctor, media, date status, location status, "weak" flag (default placement or inferred date). Columns: title, Doctor, year, label, place, y band, status chips, confidence. Sort and filter state in the URL.
2. **Beat editor** (side panel). Fields in priority order:
   - **Time**: year box with parsed preview ("1973.46 = June 1973"), precision (exact / year / approximate / era), source picker (story text, Tardis wiki, AHistory, owner, inferred) which sets `dateStatus`, and a read-only strip showing the evidence we hold (wiki infobox year, wiki category tags, AHistory date, current stored value, TV neighbours before and after).
   - **Place**: location name with gazetteer autocomplete, which fills `y` from the band table (Earth bands, human worlds 11, alien worlds 12 + hash, Gallifrey 13.15, Vortex −3). Free typing of a new place asks for a band and adds it to the gazetteer file. Warns when place and date disagree with each other (the Young Winston case).
   - **Order**: "move after / before beat X" with search, shows the neighbours, and refuses a move that puts a TV story out of order unless it is one of the three known exceptions (Night of the Doctor, Real Time, Death Comes to Time).
   - Reason box (required), Save.
3. **Chart view**. The existing Graph Lord canvas, read-only, with the selected beat highlighted and a ghost marker showing where the edit will land. Drag on the chart sets the pending year and y (a convenience; the form is authoritative and shows the numbers). Nothing writes until Save.
4. **Batch edit**. Select many beats (filter plus tick), apply one change: set place, shift dates by N years, set status. Used for the clusters (for example, a whole run in one story arc). Shows a diff table first.
5. **Review queue**. Lists open "weak" beats with the evidence strip pre-filled and keys for Accept proposed / Edit / Skip / Park. This is where script proposals such as the present-day interpolation would be reviewed beat by beat instead of in bulk.
6. **Changes and audit**. Pending rows, build result, the conflict list (below), and the PR text drafted from the reasons.

## 4. Validation that runs on every save (cheap, local)

- Date and place agree: place band is compatible with the era (for example a 1895 date with a London place when the wiki says Cuba).
- TV order: no TV story moves past its neighbours; the three exceptions allowed.
- Ten-year spin-off rule is not relevant in alpha (spin-offs excluded).
- Status coherence: a "sourced" status needs a source; "inferred" must say how.
- Frozen things refused: master-list rows (unless freeze override ticked and logged), the two pre-Hartnell groups.
- Duplicate or overlapping beats at the same (year, place) flagged, not blocked.

## 5. Data it needs that we already have

Beat IDs and `id_maps` (stable across rebuilds), `v2.masterGroup/masterOrder`, `mainlineOrder`, `afterTV` anchors, the gazetteer, wiki and AHistory evidence tables (classifications and short notes only; the copyrighted text stays in the private store and is never shown or committed), `wiki_conflict_triage_v1.csv`, `placement_clusters_v1.csv`, the audit CSVs.

## 6. Build order

1. Read-only timeline list plus beat panel showing evidence (a day or two of work, no writes).
2. Time and place edits writing corrections rows, rebuild button, audit view (this alone replaces hand-edited CSVs).
3. Chart highlight and drag-to-set.
4. Order editing (needs the `beat_order_v1.csv` step in build_v2 and a proper definition of "mainline order" versus calendar order; they differ, see below).
5. Review queue and batch edit.
6. Cast editing; later split, merge, add.

## 7. Things to settle before step 4

- Two orders exist: `mainlineOrder` (the order the Doctor lived the stories) and `year` (the calendar date). 13 consecutive TV pairs run backwards in calendar date. The editor must show both and let the user edit each separately; "order" in the alpha should mean mainlineOrder only, and only 395 beats carry it today.
- Where the John and Gillian material and the start of the Eighth Doctor adventures sit is an explicit hold.
- Who may use it: single user at a time on a branch (no live collaboration in alpha). Chas reviews through the PR as now.
- Concurrency: two sessions appending to the same CSV conflict in git; the append-only format keeps these merges trivial.

## 8. Not in alpha

Spin-offs and variants, parked beats, live multi-user editing, writing to `data/*.json` directly, any merge to main.
