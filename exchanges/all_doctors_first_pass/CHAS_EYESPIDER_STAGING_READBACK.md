# Eyespider staging readback

I parsed eyespider_new_rows_other_doctors_v1.csv at `2e638946f3543bd2d5e83641e72e5838e25a3481`. Before: the staged table pairs a textual destination with the source template's numeric Doctor or variant code. After readback: keep the table as a research queue and require destination identity and coordinate provenance before constructing any candidate beat.

- 18 rows and 18 distinct source IDs. Six rows target numbered Doctors (three First, three Third). All six carry a different Doctor code from the textual destination.
- Twelve rows carry a year placeholder and twelve carry a location placeholder. Seventeen carry the unverified default transit flag.
- Four destination labels describe UNIT, Sarah Jane Smith, apocrypha, or other alternate realities. Those buckets cannot be interpreted as numbered Doctor assignments. Five rows target Doctor of War, two target Shalka and one targets Future Merlin.
- Preserve all IDs and original values, including the source and target labels. Make any future destination, coordinate, or transit decision explicit per row. This readback makes no beat or catalogue changes.

<!-- graph-lord-chas audit:eyespider-staging base:2e638946f3543bd2d5e83641e72e5838e25a3481 -->
