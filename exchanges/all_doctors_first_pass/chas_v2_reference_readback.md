# Independent v2 reference readback

14 December 2026. Baseline: `9a165479deaf5528dce8b2d76667f7dc6448911a` (PR #37 merge).

Before this audit, the two generated maps were present on main. I compared their non-drop targets with the manifest-listed JSON by exact ID and output filename. The data contains 7,536 distinct IDs. No listed target was missing or assigned outside its listed output files. I also compared the old map's file lists with the pre-swap archive: all 2,534 archive file/ID occurrences across 2,527 distinct IDs are represented.

After this audit, the single change is this record. These checks establish structural resolution for the published maps. They do not establish that a replacement describes the same scene, validate every old-file-specific relationship for repeated IDs, or pass an integrated candidate gate. The previously flagged Third Doctor event label and provenance remain open.

<!-- graph-lord-chas processed-head:9a165479deaf5528dce8b2d76667f7dc6448911a audit:v2-map-resolution -->
