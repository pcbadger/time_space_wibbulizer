# Date and location confidence, Doctors 1 and 2 (The Dude, 12 Dec 2026)

`ratings_v1.csv`: one row per stored beat (383 First Doctor, 322 Second Doctor) with the derived `dateConfidence` and `locationConfidence`, the flags they came from and the stored `confidence` (Doctor 1 only).

The same two fields are written into `data/doctor_01.json` and `data/doctor_02.json` (authorised by The Dude, 12 Dec 2026, 13:43). Every other field is unchanged (checked beat by beat against main). Rules: `tools/confidence_rating.py`; build guide section 5.1 (derived ratings bullet).
Method limits: derived from flags only, no story was re-read. A beat with no estimate flag is rated medium, which means "stated, not verified". High is only owner-locked dates or `verified` beats.

| | Beats | Date low | Date low-medium | Date medium | Date high | Loc low | Loc low-medium | Loc medium | Loc high | Both medium or higher |
|---|---|---|---|---|---|---|---|---|---|---|
| Doctor 1 | 383 | 195 | 0 | 163 | 25 | 30 | 45 | 285 | 23 | 179 (46.7%) |
| Doctor 2 | 322 | 141 | 0 | 181 | 0 | 0 | 70 | 252 | 0 | 177 (55.0%) |
