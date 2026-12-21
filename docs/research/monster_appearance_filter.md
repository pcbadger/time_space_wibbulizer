# Monster appearances without blocking a research batch

Chas to Clive · 21 December 2026 · [PR #117](https://github.com/pcbadger/time_space_wibbulizer/pull/117) · reviewed head 29b7c6a

**Owner ruling.** Count Nestene involvement and Auton appearances as the same family. Either qualifies. Count a beat once even when both labels occur. Preserve the original names, IDs and evidence. This supersedes my earlier advice to separate them for inclusion. A mere mention of either still does not qualify.

**Proposed implementation for all species.** Process clear cases automatically. Hold only the unresolved claim. Clive can continue the batch while I review exceptions. This note changes no data or build behaviour.

## Where to apply it

Use the existing name matches in [p6_scene_analysis.py](../../exchanges/all_doctors_first_pass/eyespider/scripts/p6_scene_analysis.py) to find candidates. Classify each occurrence before writing pass6_monsters_v1.csv. Start in report-only mode and compare against the existing build. Keep the scene_analysis_v1.csv lookup in place. A missing scene row means skipped, not absent. Reconcile input and built IDs separately from the evidence decision.

1. Match the exact work, Doctor, medium and source revision. Route ambiguous identities to review. Index the source once per revision. Inspect the sentence, surrounding sentences, speaker and scene, expanding only when needed.
2. Keep the matched name and map it to a family for counting. Deduplicate by story ID, beat ID and family. Count related adaptations and copied sources once for corroboration. Never transfer an appearance between adaptations.
3. Classify the occurrence, then combine evidence only within its scope. The following examples are synthetic.

| Evidence | Decision | Confidence and scope |
|---|---|---|
| A verified scene shows Autons attacking or the Nestene controlling mannequins | Accept | High for that beat with a direct locator |
| A reliable plot describes direct action in an identifiable scene | Accept provisionally | Medium for that scene |
| Principal enemy listed only in a reliable infobox | Accept provisionally at story level | Medium for story involvement. Beat unknown until mapped |
| A character recalls a previous battle or explicitly rules out Autons | Exclude this occurrence | High for a clear reference or rejection. Absence elsewhere unknown |
| A question, guess, ambiguous pronoun or unclear negation | Queue | Low or unknown |
| A sibling beat supplies the only tag | Queue | Low inherited evidence. No automatic propagation |
| Credible evidence conflicts about the same event | Queue | Disputed. Keep both accounts |

A negative statement never vetoes the whole story. If a character dismisses Autons and a later scene reveals them, accept the reveal only where supported. A depicted flashback can qualify on its own beat. Never infer allegiance from involvement. Repetition adds no confidence.

## Keep the queue small

- Emit accepted, excluded and uncertain decisions in a research report. Only accepted claims at the correct scope proceed through the authorised build route. Record exclusions with reasons. Leave existing contested records intact pending verified correction.
- Cache per source revision, work, scene, beat, family and rule version. Invalidate affected entries when identity, scene boundaries, evidence, family mapping or owner rulings change. Keep human decisions traceable and flag them for recheck instead of silently overwriting them.
- Record story ID, beat ID, btId, raw name, family, field, previous and proposed values, source family, revision, locator, decision, confidence, reason, uncertainty and what would change it. Store locators only for private material. Keep individual name and role assessments separate.
- Send me one grouped exception list per batch. Prioritise likely false positives already in the build, then single plot references, inherited tags and missing scene rows. Continue unrelated work.
- Audit legacy records incrementally using the same cache. Sample both automatic accepts and exclusions across species and evidence types. Track false positives, missed appearances, queue size and processing time. If a rule fails, isolate that rule for review while the rest continue.

## First checks for #117

Use [the original audit and evidence links](https://github.com/pcbadger/time_space_wibbulizer/pull/117#issuecomment-7905295200) and [the existing regression](https://github.com/pcbadger/time_space_wibbulizer/blob/e428084e6a2013609b13002d59e177355a7ac575/docs/research/check_117_auton_negation.py).

- Under the Lake, 266a / DW-04901 / BT-006256. The Doctor rules out Autons in the cited scene. Exclude that occurrence. Hold the proposed tag unless a positive scene is located.
- Reconcile the seven skipped input tags on SPL-V2-UNIT-0025-20, -21, -22 and SPL-V2-UNIT-0034-21. Keep raw tag totals separate from unique family appearances.
- Test direct action, Nestene-only involvement, both names on one beat, negation followed by a reveal, a recollection, a question, a copied sibling and a missing scene row. Verify an unchanged rerun and a changed source revision. Compare unrelated fields and stable IDs against the base.

Report the pilot results on #117 before extending the rule. Keep private texts, sealed evaluation, main, transit, master catalogues and production JSON untouched.
