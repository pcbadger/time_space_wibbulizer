# Story identity decisions and exceptions

**Status:** working register; no catalogue modifications approved. **Branches:** `chore/graph-lord-migration-plan` (plan), `chas/doctor-timeline-editor` (data source).

## Rules already agreed in discussion

| Rule | Status | Rationale |
|---|---|---|
| Eyespider is the preferred starting catalogue, not exhaustive | AGREED PRINCIPLE | Missing from Eyespider is a research question, not deletion evidence. |
| Story, source/publication, timeline beat and appearance are different identities | PROPOSED ARCHITECTURE | Preserve chronology while correcting story catalogue. |
| Publication metadata is mainly for research and same-title disambiguation | AGREED PRINCIPLE | Do not crowd timeline display. |
| Legacy IDs must survive as immutable crosswalk keys | AGREED PRINCIPLE | Existing IDs may encode wrong Doctor or source. |
| New IDs should be opaque, stable and never recycled | PROPOSED; AWAITING FINAL APPROVAL | Avoid embedding changeable attribution. |
| No automatic splitting of slash titles or merging same-title records | AGREED PRINCIPLE | Titles can be combined, episodic, or distinct stories. |
| Distinct scene/location beats within one story are retained | AGREED PRINCIPLE | Same story is not same event. |
| No mutation, canonical allocation, merge, deletion or deploy without The Dude's approval | MANDATORY GATE | Read-only migration development. |

## Case register

| Case | Legacy ID(s) | Current assessment | Verification/decision needed |
|---|---|---|---|
| *The Immortals* | `YB-95-3TH` | User independently verified genuine **Fifth Doctor short story** in *Short Trips*, **not** 1995 Yearbook. ID's `3TH` suffix is misleading. | Confirm exact bibliographic edition/anchor and retain story, flag source metadata for correction after approval. |
| *Whotopia: The Ultimate Guide to the Whoniverse* | `V2-FIFTHD-0423` | Reference-book candidate, not independently verified narrative adventure. | Confirm publication and classify as non-story reference if evidence supports. |
| *The Five Doctors: Special Edition* | `V2-FIFTHD-0398` | Possible edition/alternate version of existing story. | Verify distinct narrative content versus presentation/edit. |
| *The Constant Doctor* | `MD-5-STDP`, `MD-2-STDP`, `MD-3-STDP`, `MD-4-STDP`, `MD-6-STDP`, `MD-7-STDP` | Six Fifth Doctor dataset records normalise to one title but encode different incarnations. | Verify multi-incarnation appearance structure and distinct beats; do not bulk dedupe. |
| *The Visitation* | `121`, `SPL-121-2`, `V2-FIFTHD-0092` | Two legitimate TV location beats plus probable derivative prose adaptation. | Confirm adaptation, preserve both TV beats, source-link novelisation. |
| *Cold Fusion* | `VMA-29`, `V2-FIFTHD-0006` | Novel and audio same-title candidates. | Verify adaptation relationship; preserve original narrative and provenance. |
| *A New Life* (Fourth Doctor) | `P31-0636`, `P31-0636/r145Four` | Known genuine distinct same-title prose stories. | Regression fixture: **must not merge**. |
| *The Longest Story in the World* / *The Sleep of Reason* (Eighth Doctor) | `EDA-72` | Combined-title identity potentially joins unrelated Doctor stories. | Verify separately; no blind slash splitting. |
| *Dark Eyes 4: Eye of Darkness* | `BF-DE4-4a`, `BF-DE4-4b` | Same adventure with two meaningful beats. | Preserve both beats; prefix is series metadata. |
| *The Daleks* (First Doctor) | Multiple TV/novelisation titles | Known serial/episode/novelisation title collision. | Manual title mapping; do not rely on fuzzy match. |
| *Mission to the Unknown* | First Doctor TV/novelisation references | Novelisation may be embedded in a broader *The Daleks' Master Plan* title. | Check exact edition before source linking. |

**Do not infer:** The user noted that three earlier sample records comprised one legitimate story, one reference book and one alternative title, without identifying which three. This register deliberately does not assign those verdicts to specific records.

## New decision entry template

```yaml
case_id: GL-DEC-0001
legacy_ids: []
raw_titles: []
claim: story_identity | doctor | publication | adaptation | beat_uniqueness
status: PROPOSED
evidence: []
counter_evidence: []
proposed_action: ""
approved_by: null
approved_at: null
migration_commit: null
```
