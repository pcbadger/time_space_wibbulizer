# Graph Lord migration plan — index

**Status:** design and read-only pilot only. **No catalogue edits, ID reassignment, merges, deletions, or deployments are authorised by this branch.**

## Branch provenance

- **This documentation branch:** `chore/graph-lord-migration-plan`
- **Created from:** `chas/doctor-timeline-editor` (the active Graph Lord timeline editor branch, as it stood when this branch was created on 2026-12-18).
- **Fifth Doctor dataset used for investigation:** `data/doctor_05.json` on `chas/doctor-timeline-editor`.
- **Original source of the migrated planning files:** the conversation's attached/generated documents and user-provided Eyespider CSV.
- **Important:** because this is a branch off the timeline editor branch, it contains that branch's pre-existing code/data as well. The migration-specific additions are confined to `migration_plan/`. Future changes to the editor branch are **not** automatically reflected here.

## Confirmed editorial policy (2026-12-18)

**Start with [the consolidated editorial rules](decisions/consolidated_editorial_rules.md)** (questions 1–17): canonical adventure identity, narrative beats, fixed chronology anchors, date/location confidence, source-evidence tiers, UI highlighting, adaptation exceptions and executive authority. These confirmed decisions **supersede conflicting speculative wording in earlier planning documents**. In particular, *The Trial of a Time Lord* is **exactly four adventures**, with the framing narrative belonging to *The Ultimate Foe*; *Born Again* and *The TV Movie* are executive display-title rulings. The location model is already specified in the **build guide** and must be consulted before implementing location changes.

No production data modification, permanent ID allocation, merge or deployment is authorised.

## Human starting point

Read [the proposal](proposal/graph_lord_migration_proposal_v1.md) **from the top** for the human-readable summary, architectural choice, safety constraints and Fifth Doctor pilot findings.

## AI / implementation starting point

1. Read [the consolidated editorial rules](decisions/consolidated_editorial_rules.md) first; they supersede conflicting older proposals.
2. Read [the migration proposal](proposal/graph_lord_migration_proposal_v1.md) in full: its human summary and AI-optimised technical specification are **both in the same document**.
3. Read [the AI-optimised reference audit specification](audit/graph_lord_reference_audit_ai_spec_v1.md).
4. Read the **latest** [matching rules v4](matching_rules/graph_lord_matching_rules_v4.md); older rules are archived for provenance, not competing instructions.
5. Read [the handover](handover/Graph_Lord_Handover.md) and [research method](handover/Graph_Lord_research_method.txt).
6. Use [the complete Eyespider catalogue](reference/eyespider_complete_adventures.csv) as the highly reliable initial identity reference, not as a guarantee of completeness.
7. Use [the Fifth Doctor pilot](pilot/fifth_doctor_migration_pilot.py) and [its tests](pilot/test_fifth_doctor_migration_pilot.py) to reproduce deterministic **candidate** queues against a snapshot of `data/doctor_05.json`. The script does not approve or execute a migration.

## File inventory

| Path | Purpose |
| --- | --- |
| `proposal/graph_lord_migration_proposal_v1.md` | Human-readable summary **and** AI-optimised migration plan in one file |
| `audit/graph_lord_reference_audit_ai_spec_v1.md` | AI-optimised Eyespider matching / exception-audit rules |
| `audit/fifth_doctor_reference_audit_initial.md` | Earlier Fifth Doctor preliminary audit and limitations |
| `matching_rules/graph_lord_matching_rules_original.md` | Original matching rules |
| `matching_rules/graph_lord_matching_rules_updated.md` | Intermediate revised matching rules |
| `matching_rules/graph_lord_matching_rules_v3.md` | v3 rules |
| `matching_rules/graph_lord_matching_rules_v4.md` | v4 rules; latest archived revision |
| `handover/Graph_Lord_Handover.md` | Human/agent handover |
| `handover/Graph_Lord_research_method.txt` | Research-method notes |
| `reference/eyespider_complete_adventures.csv` | Complete user-supplied Eyespider reference list |
| `reference/eyespider_sample_reference_table.md` | Earlier reference-list sample / example table |
| `reference/doctor_who_seasons_1_3_episode_titles.csv` | Supplemental episode-title reference |
| `pilot/fifth_doctor_migration_pilot.py` | Read-only stdlib Python triage prototype |
| `pilot/test_fifth_doctor_migration_pilot.py` | Eight unit/integration tests (the folder has 22 documentation and reference files plus these two Python files) |
| `pilot/README_migration_pilot.md` | Original pilot bundle readme and reproducibility notes |

## Reproduce the pilot

From the repository root, with Python 3:

```bash
python -m unittest discover -s migration_plan/pilot -v
python migration_plan/pilot/fifth_doctor_migration_pilot.py \
  migration_plan/reference/eyespider_complete_adventures.csv \
  data/doctor_05.json --out /tmp/graph_lord_fifth_audit
```

Run the tests with the pilot directory on `PYTHONPATH`, or run them from inside `migration_plan/pilot/`:

```bash
cd migration_plan/pilot
python -m unittest -v test_fifth_doctor_migration_pilot.py
```

**Reproducibility note:** the 520 figure is a historical editor snapshot (December 2026, before later splits, drops and ID work); `data/doctor_05.json` on main now has 476 beats with 476 distinct legacy IDs. The pilot leaves new IDs unset and does not carry through the current `storyId` or `v2.btId`, so its output is for candidate review only. The original 520-record analysis was run in memory against the connected GitHub editor branch. The standalone script had eight tests passing against a synthetic fixture; it had **not** been executed end-to-end against a locally exported 520-record snapshot at the time of the proposal. Re-running on this branch's inherited JSON may differ if the editor branch was updated before branch creation.

## Review and authority

- Eyespider is a strong baseline, not exhaustive; absence is a review trigger, **not** proof of fabrication.
- Verify story identity, Doctor attribution and publication/source **separately**. Publication is mainly research metadata, not timeline display text.
- Keep legitimate separate beats and cross-Doctor appearances; don't automatically merge same-title stories, adaptations, or source containers.
- Preserve every original record and legacy ID in an auditable crosswalk.
- Do not allocate final canonical IDs or alter frozen datasets until **The Dude** explicitly approves the migration.
- Treat automated queue classifications as leads, not verdicts.


## Decision, schema and validation addenda

- [Confirmed consolidated editorial rules](decisions/consolidated_editorial_rules.md) — authoritative user decisions from questions 1–17; read before older design proposals.
- [Decision governance](decisions/README.md) — The Dude's authority and how decisions are recorded.
- [Identity decisions and known exceptions](decisions/identity_decisions.md) — evidence-led case register; confirmed versus proposed findings.
- [Current and target schema](schema/current_and_target_schema.md) — observed JSON fields and proposed story/source/beat/appearance/crosswalk structure.
- [Migration acceptance criteria](validation/migration_acceptance_criteria.md) — conservation, regression, approval and rollback gates.

## First Doctor episode titles and variant novelisation titles

- **Episode titles:** [Season 1–3 episode title CSV](reference/doctor_who_seasons_1_3_episode_titles.csv) is present; its scope is First Doctor television seasons 1–3, **not** the entire First Doctor run.
- **Variant novelisation titles:** [Matching rules v4](matching_rules/graph_lord_matching_rules_v4.md) discusses the `Doctor Who and` prefix and *Mission to the Unknown* / *The Daleks' Master Plan* exception. The Eyespider CSV contains story and publication data. **There is not yet a dedicated, verified, exhaustive First Doctor TV-to-novelisation variant-title crosswalk.** Do not infer one automatically from normalised title collisions. This remains a planned research deliverable.

## User-supplied novelisation exceptions and original novel volumes (2026-12-18)

- [Novelisation title matching rules and Interference bibliographic evidence](reference/novelisation_title_matching_rules.md) — human summary and AI-optimised exception policy, including *The Daleks' Master Plan* two-book novelisation and the *Interference* original novel's two volumes.
- [Explicit TV-to-novelisation title exception crosswalk](reference/novelisation_title_exceptions.csv) — user-supplied Doctor 1–4 exceptions and alternate names; **not** an exhaustive all-Doctor catalogue.

**Supersedes the previous statement that no variant-title crosswalk exists:** a targeted exception crosswalk now exists, but the complete First Doctor season 4 episode list and a fully verified all-serial adaptation mapping remain outstanding.

- [Disputed TV story titles and finite exception policy](reference/disputed_tv_story_titles.md) — First Doctor retrospective serial titles; *Trial of a Time Lord*'s 14-episode umbrella and four chapters; the untitled 1996 movie and 2005 mini-episode; regression checks. Based on the user-supplied saved Tardis Fandom article and corrections, with evidence caveats.
