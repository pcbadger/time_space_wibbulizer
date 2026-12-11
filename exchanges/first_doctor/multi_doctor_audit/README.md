# First Doctor: multi-Doctor rows audit (bounded, research only)

This is a bounded flag audit of the 12 `multi-doctor` rows, and it is done. The wider encounter-cast audit is separate and still outstanding. It is not proof that every multi-Doctor story has been found: other flags and titles may exist.

Derived proposals (nothing applied): `field_disposition_proposal.csv` (exact before and after, basis, date, location, participation and cast confidences, and the ID, order and partition consequences) and `cross_doctor_obligations.csv` (by target Doctor, with matching existing IDs first; Second Doctor items go to PR #2). Net effect if applied: the 383-row candidate keeps all rows; NEW-1-050 and NEW-1-030 become non-plot (source retained), and one new row (proposed NEW-1-155a) is added, giving 384 rows with 2 non-plot.

Scope: the 12 First Doctor beats flagged `multi-doctor` in the reconciled candidate (stable IDs in `multi_doctor_audit.csv`). Nothing here edits production data, the accepted candidate or any other Doctor's files, and no proposal is applied.

Method: for each ID, read the First Doctor row in `conformed_candidate.csv`; search `data/doctor_*.json` for beats with the same title (a title match is a pointer, not proof); read a source page where one could be found; apply the rulings from The Dude (11 Dec 2026). Fields examined: `year`, `companions`, `confidence`, `sourceNote`, `plot_scope`. The `source_evidence` and `finding` columns are the source and field log.

Result: all 12 reviewed.
- **Previously ruled, closed (2):** Stormcage (NEW-1-085) and Sonic Adventure (NEW-1-157).
- **Ruled by The Dude (7):** Echoes of Future Past (Solo supported; the Seventh Doctor beat needs checking); The Juror's Story (five Doctors, one beat each); All-Consuming Fire (framing device only); Looking for a Dress (older Polly only; the First Doctor row proposed as non-plot); The Golden Door (a Sixth Doctor story with shape-shifters posing as the First Doctor, so the First Doctor row is proposed as non-plot); The Glass Princess (First to Eighth Doctors each visit Clio separately, without companions, and never meet: one beat per Doctor and Solo for the First); Do You Smell Carrots? (Reading, 1982).
- **Changes proposed (2):** Five Card Draw (five Doctors meet in a 12th-century English castle; dates and the Fifth Doctor's companion disagree) and Life from Lifelessness (First Doctor with Susan in the Prague golem tale; date to research).
- **Ruled, with changes proposed (1):** Doctor Who: Legacy (the Doctors meet in 2024; the First Doctor also goes to Snowcap Base in 1986; two First Doctor beats proposed).

Evidence is Tardis wiki or tardis.guide summaries, so story-level or listing-level, not scene-level. Not claimed: that any legacy cast is verified.
