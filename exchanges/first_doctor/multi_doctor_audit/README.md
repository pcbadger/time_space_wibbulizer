# First Doctor: multi-Doctor rows audit (bounded, research only)

Scope: the 12 First Doctor beats flagged `multi-doctor` in the reconciled candidate (stable IDs in `multi_doctor_audit.csv`). Nothing here edits production data, the accepted candidate or any other Doctor's files.

Method: for each ID, read the First Doctor row in `conformed_candidate.csv`; search `data/doctor_*.json` for beats with the same title (a title match is a pointer, not proof); read a source page where one could be found. Fields examined: `year`, `companions`, `confidence`, `sourceNote`, `plot_scope`.

Result: 4 of 12 audited, 8 not yet researched. Evidence is Tardis wiki or tardis.guide summaries plus rulings from The Dude (11 Dec 2026). Findings:
- *Echoes of Future Past*: both Doctors appear. Susan is not in the story: the First Doctor is on his way to meet her. Legacy `Solo` is supported on The Dude's ruling. The Seventh Doctor beat (MD-7-YB93, 1993.5 with Ace) does not match and needs checking.
- *The Juror's Story*: the First Doctor is the main Doctor. The Second, Third, Fifth and Eighth are also present, with no others. Single location, under a day: one beat per Doctor. Four beats are to be proposed in the other Doctors' work.
- *All-Consuming Fire*: the First Doctor and Susan appear briefly at the start and end as a framing device in Jabalhabad, India (meeting Siger Holmes, who is not tracked). The Seventh Doctor is not present in those scenes and they do not meet. Location and the 1843 year need confirming.
- *That Time I Nearly Destroyed the World Whilst Looking for a Dress* (the dataset's "Keys" is a misquote): only a beat for the older Polly. The other Doctors' appearances are scenes from stories already accounted for (for example Bide-a-Wee), so the First Doctor row is proposed as non-plot (source retained). Recorded in build guide 7.51.

Not claimed: that any legacy cast is verified. Source and field log: the `source_evidence` and `finding` columns.
