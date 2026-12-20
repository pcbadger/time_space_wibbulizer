# Current and target schema — migration design

**Status:** descriptive sample plus proposed target, not an approved schema change. Source inspected: `data/doctor_05.json` on `chore/graph-lord-migration-plan` (branched from `chas/doctor-timeline-editor`).

## Current Fifth Doctor JSON

Root keys observed: `doctorIndex`, `doctor`, `eraRange`, `datasetType`, `datasetVersion`, `beats`.

The dataset has **520 beats**. Observed beat categories: `tv`, `novel`, `audio`, `comic`, `short`, `untelevised`, `game`, `mini`. These categories are **not** a reliable distinction between original novels, short prose, novelisations or reference books.

Common beat fields: `id`, `doctor`, `era`, `title`, `location`, `year`, `yearLabel`, `y`, `transit`, `companions`, `event`, `note`, `category`, `flags`, `locationConfidence`, `dateConfidence`, `friends`, `foes`, `monsters`, `v2`. Field presence varies by record.

Observed `v2` keys include `masterRow`, `masterGroup`, `masterOrder`, `media`, `beatSource`, `sourceIds`, `locationStatus`, `locationSource`, `dateStatus`, `dateSource`, `multiDoctorStory`, `pass2Cast`, `sceneAnalysis`, `monstersBasis`, `datePrecision`, `dateOffsetDerived`, `placement`, `bandBasis`, `notes`, `unknownLocationProxy`, `corrected`, `newBeat`, `pass6Cast`, `splitFrom`, `lowConfidence`, `dateBeforeAHistory`, `datePrecisionForced`, `foesSource`, `dateBeforeCorrection`.

### Semantics and pitfalls

- `id`: legacy beat/row identifier, **not** a guaranteed canonical story ID. Can contain misleading source/Doctor fragments.
- `title`: may contain publication annotations, scene/location suffixes, series prefixes or combined slash titles; preserve exact raw value.
- `category`: UI/legacy classification; `novel` can label short prose or novelisations.
- `v2.media`: more granular evidence but not necessarily verified; includes `TV`, `Prose`, `Audio`, `Novel`, `Comic`, `Short story`, `Interactive`, `Other`, and footnote labels.
- `location`, `year`, `yearLabel`, `y`, `event`: **valuable beat-level work**; never collapse solely because stories match.
- `v2.sourceIds`, `v2.splitFrom`, `v2.masterRow`, provenance/status fields: preserve without rewriting during analysis.
- `v2.sceneAnalysis` may indicate story-level inference, not scene-confirmed chronology.

## Proposed target entities (illustrative, not final)

```text
Story: story_id, display_title, canonical_title, identity_status, notes
StoryAlias: alias_id, story_id, raw_alias, alias_type, evidence
StoryDoctor: story_id, doctor_id, involvement_type, evidence
Source: source_id, story_id, publication_title, edition, original_medium,
        source_type [original|adaptation|reading|edition|reference], evidence
TimelineBeat: beat_id, story_id?, appearance_id?, doctor_id, raw_legacy_id,
              raw_title, location, year, yearLabel, y, event, confidence,
              complete_legacy_payload
Appearance: appearance_id, story_id, doctor_id, appearance_type, evidence
LegacyCrosswalk: dataset_path, legacy_ordinal, legacy_id, new_story_id?,
                 new_beat_id?, new_source_id?, migration_status, evidence
Decision: case_id, candidate_ids, disposition, evidence, reviewer, approval
```

### Cardinality

One story may have multiple sources, aliases, Doctors/appearances and timeline beats. A source may be an adaptation, not a new adventure. A record that is a non-story or unresolved footnote may remain in quarantine without a canonical story ID. No beat is dropped because its source is derivative.

### Non-negotiable preservation

Retain full raw record JSON, original ordering, original IDs, all dates/locations, cast, confidence, evidence and source hashes. Use `(dataset_path, legacy_ordinal, legacy_id)` for a stable crosswalk **within a frozen input snapshot**; duplicate legacy IDs are possible in general and must be detected. No final ID assignments until reviewed.

### Unknowns requiring design review

How the UI consumes `beats`; whether story-to-beat links are optional for all footnotes; multi-Doctor canonical representation; original-source vs first-publication edge cases; migration versioning and compatibility. Validate against application code before adopting this schema.
