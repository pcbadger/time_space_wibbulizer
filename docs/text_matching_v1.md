# Text matching and scene check (14 Dec 2026)

New private texts (never committed): 148 BBC script PDFs converted to text (Series 1 to 13, specials, Children in Need), and epubs for the Telos novellas, New Series Adventures, Benny New Adventures, Benny audio prose, Decalogs and Short Trips.

`text_matches_v1.csv`: each text matched to a master-list story (script file names, a series/episode map for series 10 to 13, reviewed overrides, title-page text; novel/novella file names; anthology volumes by story titles appearing as a line inside the volume). Facts only.

`text_scene_findings_v1.csv` and `text_scene_summary_v1.csv`: proposals from comparing each matched text with the story's beats. Nothing is applied; `data/*.json` is untouched.
- cast: a beat cast name found nowhere in the whole text (all parts of a multi-part story searched; name variants and Master/Missy aliases allowed). The Dude's rule applies: a cast member is removed only once confirmed not in the beat, so these are candidates to confirm. Scripts rate medium; novels, anthologies low.
- cast addition: a character with 4+ speaking lines whose name belongs to this Doctor's cast but is in no beat of the story.
- location: scene headings used 3+ times that no beat location reflects; and candidate locations for placeholder beats. Low confidence; many are sub-locations of a beat that is correct.
- date: on-screen years (supers and captions) with no beat within a year; inferred-year beats with an on-screen year.

Scripts: `exchanges/all_doctors_first_pass/eyespider/scripts/text_match.py` and `text_scene_check.py` (need the private text folder).

## Rulings applied (The Dude, 14 Dec 2026)
`cast_removals_v1.csv` (read by `build_v2.py`) removes six confirmed cast/monster entries: Daleks from Born Again (180a), Donna Noble from Utopia (200a), Time Lords from Deep Breath (253b) and Before the Flood (266b, 266c), Cyberleader from The Power of the Doctor (305e). Not applied: Wilfred Mott stays in Voyage of the Damned; Cyberleader stays in Rise of the Cybermen / The Age of Steel (the Cyber Controller is the same role). Legend of the Sea Devils flags are not removals: beats 304b/c (The Giggle) and 304b/c-2 (The Church on Ruby Road) sit under that story's master row, so their cast is right for the stories they show. The Dude confirmed the other names are correct, and that Wilfred Mott last appears in The Star Beast, so Wilfred is removed from beat 304b/c (The Giggle). Open data issue: those two beats are filed under the wrong master row.
