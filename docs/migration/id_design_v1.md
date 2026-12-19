# Story and beat ID design v1 (draft, nothing here is permanent until The Dude approves)

## Story IDs
- Format: series prefix, a hyphen and a 5-digit number, for example DW-00001. The number carries no meaning.
- Prefixes: DW (Doctor Who, including Variant Doctors and apocrypha), SJ (Sarah Jane), TW (Torchwood), GAL (Gallifrey), UNIT, BS (Bernice Summerfield), CA (companions' adventures, including Adric's one beat), RT (Rose Tyler), MT (Memory Tardis, Tales of the Tardis), K9 (the Australian K-9 series). RT, MT, K9 and Adric under CA are my proposals, not yet approved.
- A story is one title in one medium. The same title in another medium is another story. Multi-Doctor stories are one story with one beat per Doctor.
- IDs are opaque and never recycled. Retiring a story leaves a gap.
- Renaming a story changes only its display title (and adds an alias). It never changes the ID or moves beats.
- Merging two stories or splitting one is an explicit row in `identity_changes_v1.csv` (date, operation, old IDs, new IDs, reason, who). Rerunning the title grouping never changes an assigned ID.

## Beat IDs
- Format: `BT-` and a 6-digit number, for example BT-000001. Opaque and never recycled, and not built from the story ID, so moving a beat between stories keeps its ID.
- Each beat records its story ID. A beat belongs to exactly one story.
- Legacy beat IDs (NEW-1-052, row1036/r171Four and so on) are kept forever in `beat_story_crosswalk_v1.csv` as immutable lookup keys. The `/r…` rows that are second rows for the same beat map to the same new ID.
- Editor-created beats (GL-…) get IDs in the same way.

## Status
- Provisional story IDs and the legacy crosswalk exist (`story_register_v1.csv`, `beat_story_crosswalk_v1.csv`).
- Checked stories are recorded in `story_checks_v1.csv` so they are not flagged again.
- Not done, awaiting approval: allocating permanent story IDs, allocating beat IDs, migrating the app to the new IDs.
