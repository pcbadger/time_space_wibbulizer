# Third Doctor inventory (Clive, draft 1)

Research only, on branch `third-doctor-clive-inventory` (base: origin/main 71f15c0). No beat, date, cast, transit or production file is changed. `data/doctor_03.json` is read, never written.

Priority order for research (The Dude, 11 Dec 2026): 1 is the Doctor present, 2 which Doctor, 3 location, 4 date, 5 cast, 6 placement in the Doctor's timeline. A beat without time or place cannot be used by the app; cast is a clue for placement, not proof.

`source_manifest.csv` pins the four source files (path, SHA256, bytes, line count): prose pass60, comics pass37, games pass11 and the audio list.
`source_disposition_draft.csv` (columns: `csv_row_ordinal` is the logical CSV row number, not necessarily a physical line; `raw_title_match` and `raw_title_hit_beat_ids` are the raw hit; `effective_eligibility` and `counts_as_approved_coverage` are kept separate) lists every Third Doctor source row (330: prose 136, comics 80, games 9, audio 105), each matched to `data/doctor_03.json` by exact normalised title only (parentheses and punctuation ignored).
Raw title matches: prose 56, comics 21, games 1 (a variant-label row, see below), audio 3; unmatched: prose 80, comics 59, games 8, audio 102. Counting only eligible (non-variant) rows, 103 of the 187 existing beats match no source row; 101 if the variant-label hit on GL01-0004 (beats 62.5a and 62.5b) is counted, as in the first draft and in Chas's readback. A raw title hit on a variant-label row does not count as coverage. Exact-title matching is crude: unmatched does NOT mean missing, and a title match is not verified participation.
Label rule: exact "3rd Doctor" (prose, comics, games) or "Third Doctor" (audio) is included. Four variant labels (3rd Doctor alternate timeline, Dr. Third Dr. Men variant, two games stage variants) are listed but excluded pending review.
`beats_matching_no_source_row.csv` lists the 103 beats with no source row.

Next (not started): fuzzy and manual title review, then audio research, following the same gate sequence used for the Second Doctor. Status: Third Doctor 0% of Chas's 10 gates until Chas reads this back.

Sequencing (Chas, PR #12): further Third Doctor work is parked until the Second Doctor reaches about 90%, unless The Dude changes the order. Status: Third Doctor 10% (gate 1 only, 1 of 10).

## Round 2 (Chas 7641468627: Second Doctor at 90%, proceed with the Third Doctor at the pinned inventory stage; research only)
title_match_review_v1.csv (build_title_match_review_v1.py): fuzzy title review of the 246 eligible, exact-unmatched source rows against the 187 beats (difflib ratio and token containment). 10 rows flagged likely same title variant, 19 possible, 217 no close beat title. These are proposals only: nothing is matched, no beat or source row changes, and the heuristic produces false positives: for example Time of the Daleks, Poison of the Daleks and Escape the Daleks all point to the beat The Daleks (Sky Ray Wrapper Strip) only because of the shared word, and Doctor Who and the Brain Drain points to Doctor Who and the Doctor (TV Comic) on the same words; those are not accepted. Plausible variants to read first: The Paradise of Death (AUD-3-POD), Secret of the Tower (COM-3-TVA19), The Heralds of Destruction (COM-3-TITAN), Dr. Who and the Rocks from Venus (COM-3-TVC07). Every proposal needs a story or page read. Status: Third Doctor still 10% (gate 1 only); no gate promoted.
