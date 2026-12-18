# Graph Lord — consolidated editorial decisions (questions 1–17)

**Authority:** The Dude, 2026-12-18. **Status:** confirmed editorial rules for migration planning, **not** approval to alter production data, allocate final IDs, merge or deploy. This document supersedes conflicting *proposals* in older migration-plan files. Existing build-guide rules (especially locations) remain authoritative; verify against the actual build guide before implementation.

## Identity, narrative and sources

1. A **canonical adventure is a distinct narrative**, not a publication, episode, title, source or beat. One narrative may have multiple separated beats.
2. *The Trial of a Time Lord* comprises **four adventures**, displayed as *The Mysterious Planet*, *Mindwarp*, *Terror of the Vervoids*, *The Ultimate Foe*. The trial framing belongs to *The Ultimate Foe*, spread across the season; there is **no fifth framing adventure**. The overall title is a grouping label.
3. Same-Doctor adaptations belong to **one adventure**. Additional scenes become ordinary beats; **do not label adaptation-derived beats in the timeline**. Retain adaptation/source details only for research. Exactly four known different-Doctor adaptations — *The Ultimate Adventure*, *The Star Beast*, *Human Nature*, *The Lodger* — are **different versions of the same adventure on divergent timelines**. Share adventure identity but keep version-specific Doctor involvement and beats separate. Any suggested `narrative_version` table is an implementation proposal, not an approved schema.
4. Each short story is its own adventure; anthologies, collections and box sets are containers/sources, not automatically adventures.
5. A separately titled framing narrative can be its own adventure (e.g. *Decalog 1*). Untitled framing normally belongs to the containing adventure (e.g. older Vicki narration in *Companion Chronicles*); handle beat-splitting and Doctor-less framing case by case.
6. Timeline title = **most commonly accepted narrative title**, subject to executive ruling. First Doctor titles follow the established disputed-title list; 2005 Tenth Doctor minisode = **Born Again**; 1996 Eighth Doctor film = **The TV Movie**. Preserve other title assertions and exact source titles for research.
7. The UI groups by adventure **even when its beats are interleaved with other adventures**. Selecting an adventure highlights **all its beats wherever they occur**; never coalesce their chronological positions.
8. Multi-Doctor adventures appear in **every participating Doctor's timeline**, sharing one canonical adventure identity, with Doctor-specific appearances/placements.

## Chronology, setting and geography

9. Place uncertain adventures on the timeline at a calculated point while **preserving the actual uncertainty**. A date or position range must not be overwritten by the rendered point; make uncertainty visible and inspectable. Do not fabricate a bounded range from open-ended evidence.
10. **Doctor chronology** (position in a Doctor's personal sequence) is **not** the **calendar date** of the fictional setting. Each is separately evidenced and rated. **Location** is a third independently rated claim. Source/publication is for research, not timeline display. Doctor attribution is normally definite (present/absent), with specific exceptions for **Telos novellas** and **The Shakespeare Notebooks**; do not impose arbitrary confidence percentages on ordinary attribution.
11. Each beat can have its **own chronological placement, calendar date/date range and location(s)**, with distinct confidence/provenance. One adventure can span many times and places.
12. Locations retain **verbatim evidence wording plus standardised linked place entities**; the detailed implementation is **already in the build guide**. Reuse that design, do not invent a competing one.
13. All TV stories are **immovable fixed anchors** in the Doctor timelines. Established internally consistent sequences (Virgin New Adventures, EDAs, many Big Finish ranges) retain order. Eyespider is the initial placement baseline; it has some gaps and **two known disputed points** (identify and document before making decisions). Support **both** before/after constraints and numerical/rendered ordering. Never encode chronology in permanent identity IDs.
14. New adventures may be **automatically proposed for insertion** where evidence is unambiguous and existing relative order is unchanged. Conflicts with fixed anchors, established sequences or prior decisions require The Dude's review. **No automatic production write** follows from automatic placement calculation.

## Evidence, contradictions and executive authority

15. **Eyespider is the gold baseline** for the initial adventure catalogue and chronology, despite incompleteness. A single Eyespider listing suffices as a starting entry; don't demand independent corroboration for every entry. Use weighted investigation for exceptions, gaps and contradictions. Absence from Eyespider is not grounds for deletion.
16. Source quality tiers:
    - **Tier 1:** actual story content — scripts, subtitles, OCR/text, panels, audio/video extracts.
    - **Tier 2:** references to that story in another story.
    - **Tier 3:** tardis.fandom.com, tardis.wiki, Eyespider, clivebanks.co.uk, Lance Parkin's *aHistory*, Paul Cornell's *The Discontinuity Guide*.
    - **Tier 4:** doctorwhochronology.com, *Doctor Who Magazine*, whoniverse.net, tardis.guide, tetrap.com/drwho/disccon.
    - **Tier 5:** other licensed nonfiction books, plus sites in tetrap.com/drwho/webguide/sec3.html not listed above.
17. These tiers are **not a rigid universal score**: coverage, specialist relevance, claim directness, independence of corroboration, internal consistency, precision, context, and scale of disagreement matter. Evaluate **each claim separately** (chronology, calendar date, location, identity, title). Avoid uncalibrated numerical 'probabilities'. Sources may contradict themselves. For contradictory Tier 1/2 claims, inspect Tier 3 interpretation, then the precise primary context. *aHistory* is especially trusted for **calendar dating** within its coverage (roughly through 2019), not infallible.
18. **The Doctor lies.** A character's statement is not automatically as reliable as precise independently observable evidence in the same story. Example: '29th century' spoken by the Doctor versus an on-screen calendar '3186' — **prefer 3186 absent contextual reason to doubt the calendar**. Precision alone is not proof; retain both claims, reasons and confidence.
19. **The Dude's executive ruling overrides evidence-derived recommendations**, with decision, rationale, alternatives and original evidence preserved for audit and reversal.

## Migration / UI acceptance checks

- Exactly four *Trial* adventures; framing beats linked to *The Ultimate Foe*, no extra framing adventure.
- *Born Again* and *The TV Movie* displayed exactly as ruled; raw titles remain searchable.
- One adventure with nonadjacent beats: select once and highlight every beat without reordering.
- Multi-Doctor adventure: shared identity, Doctor-specific placements; four divergent adaptations: shared identity but **no cross-version beat conflation**.
- Same-Doctor adaptation-only scenes render as ordinary beats, without adaptation badges.
- Fixed TV anchors never move during automatic insertion; existing established sequence order is preserved.
- Chronology, fictional calendar date/date range and location confidence are independent **per beat**; rendering a range as a point never destroys the range.
- Location representation conforms to **existing build guide**, to be checked before implementation.
- Evidence conflicts retain competing assertions and reasoned selection; executive overrides are explicit.
- Eyespider gaps trigger review, not automatic exclusion. Existing legacy beats/IDs are preserved by crosswalk.

## Outstanding implementation work (not editorial questions to re-ask)

- Read the actual build guide and map these rules onto its location and timeline structures.
- Identify the two known chronology disputes and create evidence-backed case records.
- Design and test a claim-specific evidence weighting / decision matrix on real contradictions; do not invent probability percentages.
- Design an interleaved-beat selection/highlight interaction and a divergent-version representation; both are **proposals** until reviewed.
- Verify exact fixed-anchor and established-range ordering against frozen input datasets before a dry run.
- No dataset edits, final IDs, production migration, merge or deployment without explicit approval.
