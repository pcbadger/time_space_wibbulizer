# Doctor Who novelisation titles: matching conventions and explicit exceptions

**Status:** user-supplied primary research, recorded 2026-12-18. Not independently checked against publication scans or bibliographic databases. **Authority:** The Dude. **Branches:** `chore/graph-lord-migration-plan` (documentation) from `chas/doctor-timeline-editor` (source dataset).

## Human-readable summary

Most TV novelisations use one of three titles: `Doctor Who and the <story title>`, `Doctor Who and <story title>`, or `Doctor Who - <story title>`. The exceptions are concentrated in early Doctors and are enumerated in [the exception crosswalk](novelisation_title_exceptions.csv). A novelisation title is **source metadata**, not a new timeline adventure. Publication collections, reprints, junior editions and split volumes do not automatically create new stories.

## AI matching rules

1. Preserve `raw_title` verbatim. Match the **whole prefix**, case-insensitively, including optional spaces around the hyphen, but **only in the context of an identified adaptation/novelisation**. Never strip a meaningful title prefix globally from every source type.
2. Resolve explicit exception rows **before** generic prefix rules. `Doctor Who and the Silurians` is a notable exceptional television title and must not be rewritten indiscriminately.
3. Store aliases with a type: `tv_serial`, `tv_episode`, `novelisation_title`, `alternate_serial_title`, `volume_title`, `edition_title`, `container_title`, `bibliographic_catalogue_title`. A match across types is a **candidate relationship**, not identity proof.
4. Use Doctor attribution, original source, publication/edition, and plot/story evidence to disambiguate identical titles.
5. Preserve the *Daleks* novelisation reprint in *The Dalek Omnibus* as a source/edition relationship, not a new adventure.
6. *Invasion* applies only to episode 1 of *Invasion of the Dinosaurs*, not the full serial.
7. *The Daleks' Master Plan* is a single TV serial novelised as two books: *Mission to the Unknown* and *The Mutation of Time*. The cover also uses *The Daleks Master Plan: Part 1* / *Part 2*. The title *Mission to the Unknown* **also collides with a separate TV episode**. Do not automatically map one to the other or manufacture a second original adventure.
8. Keep spelling/punctuation variations (e.g. *Sea-Devils*) and unusual variants (e.g. supplied `1,00,000 BC`) as evidence. Flag uncertain typography for research, not automatic correction.
9. Do not classify a novelisation as a new original adventure just because its title fails a standard-prefix match.
10. Retain provenance and unresolved bibliographic disagreement; never auto-delete or merge.

## Explicit exception list

See [`novelisation_title_exceptions.csv`](novelisation_title_exceptions.csv). Columns distinguish the television title, deliberately changed novelisation title, and other common titles. `N/A` means no deliberate changed title was supplied for that case, **not** that no novelisation exists.

## Interference: original novel in two physical books

This is an **original novel**, **not a novelisation**. The user reports directly inspecting both physical volumes. Preserve the exact evidence as separate source-title assertions:

| Source surface | Volume 1 | Volume 2 |
| --- | --- | --- |
| Cover | `Doctor Who Interference Book One` | `Doctor Who Interference Book Two` |
| Spine | `Interference - Book One` | `Interference - Book Two` |
| First inside page | `Doctor Who Interference Book One: The Hour of the Geek` | `Doctor Who Interference Book Two: Shock Tactic` |
| ISBN lookup (as reported by user) | `Interference` | `Shock Tactic` |

Other sources reportedly omit the colon and put *The Hour of the Geek* / *Shock Tactic* in brackets. These are **formatting variants of title/subtitle**, not new story identities.

**Recommended model:** one canonical story `Interference`; two `SourceVolume` objects (Book One and Book Two); each volume stores cover, spine, title-page, catalogued title and observed subtitle as separate claims with evidence type. Preserve original chronological beats separately. Do not decide which bibliographic title is officially definitive from an ISBN lookup alone.

## Open questions

- Confirm whether the supplied `1,00,000 BC` variant is intentional or a transcription typo, without overwriting it.
- Verify specific edition titles for the *Daleks' Master Plan* books and junior editions if they become migration blockers.
- Confirm any Doctor 4–8 exceptions not included here; do not assume this is an exhaustive worldwide bibliography.
- Do not treat this exception list as a full episode-title index. The existing seasons 1–3 CSV is separate and incomplete for the First Doctor's fourth season.
