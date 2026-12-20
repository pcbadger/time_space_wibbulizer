# Migration acceptance criteria and rollback

**Status:** proposed gates; nothing here authorises execution. **Final approval:** The Dude. **Branches:** plan `chore/graph-lord-migration-plan`, baseline `chas/doctor-timeline-editor`.

## Entry criteria

- Freeze input commit SHAs and SHA-256 hashes for all Doctor JSON files and Eyespider CSV.
- Preserve a full byte-for-byte snapshot of the original dataset and schema.
- Define immutable crosswalk keys; detect duplicate legacy IDs and ambiguous mappings.
- Record every identity decision with source evidence, reviewer and status.
- Distinguish original story, adaptation, alternate edition, reading, non-story reference, footnote, and genuine distinct beats.
- No Eyespider absence alone triggers deletion; no source title or suffix alone proves Doctor attribution.
- Human approval required for every ambiguous merge, exclusion and ID assignment policy.

## Automated checks (must pass before a migration is proposed)

1. **Record conservation:** every input record maps to retained beat, source-only record, quarantined record or explicit approved exclusion; no silent loss.
2. **Beat conservation:** every independently meaningful time/location/event beat survives, even when story identities merge.
3. **ID integrity:** new story/beat/source IDs are unique, immutable and not recycled; legacy IDs preserved in crosswalk.
4. **Referential integrity:** every beat/story/source/appearance link resolves; no orphan links.
5. **Title integrity:** raw titles and aliases retained; parentheses, slash and part identifiers never destroyed in raw evidence.
6. **Source integrity:** adaptations linked to original stories where independently verified; original novels not incorrectly removed.
7. **Doctor integrity:** same-Doctor retrieval first; cross-Doctor appearances checked; no automatic wrong-Doctor verdict from IDs.
8. **Regression fixtures:** *The Visitation* two locations; *The Immortals* correct story/wrong source; Fourth Doctor *A New Life* distinct stories; Eighth Doctor *Eye of Darkness* split beats; First Doctor episode/serial collisions; unresolved slash titles.
9. **Determinism:** same input hashes and decisions produce identical mapping/output; document tool versions and seeds.
10. **UI parity:** before/after timeline counts, locations, date ordering, displayed title and scene details reviewed; approved removals explicitly reported.

## Review package

Produce `migration_manifest.json` (source SHAs/hashes, tool versions), `legacy_crosswalk.csv`, `story_catalogue.json`, `source_catalogue.json`, `appearance_catalogue.json`, `timeline_beats.json`, `unresolved_cases.csv`, `validation_report.md`, `rollback_plan.md`. Review counts by Doctor, story, source and beat. A proposed merge must enumerate *every* affected old record.

## Approval gates

**Gate 0:** read-only audit approved to run. **Gate 1:** canonical identity decisions reviewed. **Gate 2:** target schema and ID scheme approved. **Gate 3:** dry-run and parity reports accepted. **Gate 4:** explicit permission to write a migration branch. **Gate 5:** separate permission to merge/deploy. A previous gate never implies a later gate.

## Rollback

Keep frozen source branch/commit and full input snapshots; perform writes only on a separate migration branch. Before any merge, compare hashes and perform dry-run reverse mapping from new records to all legacy payloads. For rollback, revert the migration commit(s) or restore the pinned pre-migration commit; verify checksums, timeline rendering and referential integrity. Do not treat a `git revert` alone as proof of data recovery.

## Stop conditions

Stop for unexpected record-count change, missing raw payload, unresolved many-to-one merge, unverified source attribution used as deletion rationale, cross-Doctor collision, broken links, or failed parity tests. Report evidence; do not auto-fix.
