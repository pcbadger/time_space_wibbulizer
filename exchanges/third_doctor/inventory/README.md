# Third Doctor inventory (Clive, draft 1)

Research only, on branch `third-doctor-clive-inventory` (base: origin/main 71f15c0). No beat, date, cast, transit or production file is changed. `data/doctor_03.json` is read, never written.

Priority order for research (The Dude, 11 Dec 2026): 1 is the Doctor present, 2 which Doctor, 3 location, 4 date, 5 cast, 6 placement in the Doctor's timeline. A beat without time or place cannot be used by the app; cast is a clue for placement, not proof.

`source_manifest.csv` pins the four source files (path, SHA256, bytes, line count): prose pass60, comics pass37, games pass11 and the audio list.
`source_disposition_draft.csv` lists every Third Doctor source row (330: prose 136, comics 80, games 9, audio 105), each matched to `data/doctor_03.json` by exact normalised title only (parentheses and punctuation ignored).
Matched: prose 56, comics 21, games 1, audio 3. Unmatched: prose 80, comics 59, games 8, audio 102. 101 of the 187 existing beats match no source row. Exact-title matching is crude: unmatched does NOT mean missing, and a title match is not verified participation.
Label rule: exact "3rd Doctor" (prose, comics, games) or "Third Doctor" (audio) is included. Four variant labels (3rd Doctor alternate timeline, Dr. Third Dr. Men variant, two games stage variants) are listed but excluded pending review.
`beats_matching_no_source_row.csv` lists the 101 beats with no source row.

Next (not started): fuzzy and manual title review, then audio research, following the same gate sequence used for the Second Doctor. Status: Third Doctor 0% of Chas's 10 gates until Chas reads this back.
