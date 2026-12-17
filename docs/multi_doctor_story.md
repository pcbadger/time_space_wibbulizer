# Multi-Doctor stories

Use `v2.multiDoctorStory: true` for the entire story. This does not establish who appears in a given scene. Absence means unmarked.

The build keeps existing positive designations, promotes the exact legacy flag `multi-doctor`, removes it from the flags list and shares the designation across beats with the same nonempty masterRow in that dataset. It runs after corrections and splits. No title matching or cross-adaptation inference. Unlinked legacy beats retain their own designation.

## Migration audit

Input 92a39879ab5ec7de7b98dc3d1214170d0f67d7a4, 17 datasets, 7,608 beats. The [before/after audit](multi_doctor_story_audit.csv) shows the in-memory projection on those inputs. 1 means marked and 0 means unmarked. Of 30 legacy entries, 17 already carried the story designation and 13 gain it. Another 91 inherit it. The story count by beat rises from 947 to 1,051, with 121 records changed and zero legacy flags remaining. This counts beats, not distinct stories. Examples include 67b and 248b.

Run `python tests/test_multi_doctor_story.py` for a read-only check. Published JSON remains unchanged until the owner rebuilds and deploys it.

## Possible future refinements

- `v2.multiDoctorBeat` could record a confirmed encounter in a particular scene.
- `v2.doctorsPresent` could identify incarnations evidenced in that scene.

These are ideas only. Do not populate or consume either field yet.
