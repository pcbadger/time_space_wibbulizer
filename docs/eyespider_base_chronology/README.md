# Eyespider base chronology

The running order from Eyespider's "Complete Adventures" (http://eyespider.org.uk/drwho/), one CSV per Doctor, from pages The Dude pasted on 26 December 2026. Saved so far: the Second and Third Doctors.

- `second_doctor.csv`, `third_doctor.csv`: one row per line of the page, in page order. `kind` is `story`, `guest` (this Doctor appears in another story), `during` (which story a guest appearance falls inside) or `unseen` (an adventure or event that is only described).
- `matches_v1.csv`: the entry in our data for each line. Rebuilt by `scripts/eyespider_match_v1.py`, checked by `tests/test_eyespider_base.py`.

To add a Doctor: paste the page into a text file, run `scripts/eyespider_base_v1.py`, then add the file to `FILES` in `scripts/eyespider_match_v1.py`.
