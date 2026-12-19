# Story and beat ID design v1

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

## Status (19 Dec 2026)
- IDs are allocated: `story_ids_v1.csv` (5,853 stories) and `beat_ids_v1.csv` (7,319 beats, BT-000001 onward). `scripts/story_register_v1.py` reads them and only adds IDs for new stories and beats; rerunning never changes an existing ID.
- If the grouping would now put a beat in a different story than its registry entry, the registry entry is kept and the beat is listed in `identity_drift_v1.csv` until a row in `identity_changes_v1.csv` authorises the move. `tests/test_id_registry.py` fails on any beat without an ID and on any drift.
- RT, MT, K9 and Adric under CA are still my proposals.
- Not done: putting the new IDs into data/*.json and the app, retiring legacy IDs in the app.

## IDs in the data (19 Dec 2026, authorised by The Dude)
`build_v2.py` now writes the persistent IDs into `data/*.json` from `beat_story_crosswalk_v1.csv`: `storyId` (the field the viewer already reads) and `v2.btId` (the new `BT-` beat ID). Legacy `id` is unchanged and remains the key everywhere. A beat not yet in the crosswalk gets no IDs until `story_register_v1.py` has run and the build is repeated. The editor's preview build copies `docs/migration` so a deploy keeps the IDs.
