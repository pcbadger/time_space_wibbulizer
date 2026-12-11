# First Doctor: multi-Doctor rows audit (bounded, research only)

Scope: the 12 First Doctor beats flagged `multi-doctor` in the reconciled candidate (stable IDs in `multi_doctor_audit.csv`). Nothing here edits production data, the accepted candidate or any other Doctor's files.

Method: for each ID, read the First Doctor row in `conformed_candidate.csv`; search `data/doctor_*.json` for beats with the same title (a title match is a pointer, not proof); read a source page where one could be found. Fields examined: `year`, `companions`, `confidence`, `sourceNote`, `plot_scope`.

Result: 3 of 12 audited (one with a clear finding on each), 9 not yet researched. Evidence is Tardis wiki or tardis.guide summaries only, so it is story-level or listing-level, not scene-level. Findings:
- *Echoes of Future Past*: both Doctors appear; the legacy `Solo` for the First Doctor conflicts with Susan being with him; the Seventh Doctor beat date and companions need checking.
- *The Juror's Story*: five Doctors are listed, with no detail; other-Doctor presence is unconfirmed.
- *All-Consuming Fire*: only the Seventh Doctor is confirmed; the First Doctor and Susan are tags only.

Not claimed: that any legacy cast is verified. Source and field log: the `source_evidence` and `finding` columns.
