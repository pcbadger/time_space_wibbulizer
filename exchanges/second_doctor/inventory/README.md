# Second Doctor inventory (Clive, draft 1)
`source_disposition_draft.csv`: every Second Doctor row in prose pass60 (124), comics pass37 (74), games pass11 (6) and the audio list (92), matched to `data/doctor_02.json` by exact normalised title only.
Matched: prose 47, comics 15, games 1, audio 1. Unmatched: prose 77, comics 59, games 5, audio 91. 84 of 155 beats match no source row.
Exact-title matching is crude: unmatched does NOT mean missing. The next pass is fuzzy and manual review of prose and comics, then audio research. No dates or casts are asserted here.

## Draft 2 (`source_disposition_draft2.csv`)
Adds substring and close-match (0.85) matching. Prose 47 exact + 2 fuzzy, 75 unmatched (74 labelled "2nd Doctor", 1 "Dr. Second (Dr. Men variant)"); comics 15 + 5, 54 unmatched; games 1, 5 unmatched; audio 1 + 2, 89 unmatched. 77 of 155 beats still match no source row.
Open question: the 74 unmatched prose rows labelled "2nd Doctor" (e.g. Future Imperfect, uPVC, The End, Extraction Point) may be other-Doctor stories with a Second Doctor cameo, or genuine omissions. Needs a per-row look at `appearance type` in pass60. Not decided here.

## Draft 2 follow-up: appearance type of the 75 unmatched prose rows
Medium: Prose 61, Short story 5 (+3 variants), Novel 4. Verification: all bibliography/attribution-supported.
Appearance type: "Listed incarnation; full text not checked" 27, blank 9, "Doctor listed; physical appearance not separately checked" 8, "Not assessed" 4, bibliography main/narrative 8, multi-Doctor 5, other 14.
Reading: about 48 of 75 are listed-only or unassessed. They are candidates for new beats only after the Doctor's presence is confirmed. About 27 have a narrative-role label and are the likelier genuine omissions. This is a triage, not a ruling.
