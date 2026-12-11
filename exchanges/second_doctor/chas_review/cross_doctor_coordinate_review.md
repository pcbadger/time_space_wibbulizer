# Cross-incarnation baseline coordinate review

Pinned source 07466a2. Read-only parse of doctor_01 through doctor_15. `docs/build_guide.md` §3.2/3.2.1 defines floor(y) bands -03..13 but permits -3.9 lower bound; arithmetic maps y<-3 to -4. `docs/spatial_band_placement_rules.md` defines personal vortex spots at -2.11, -2.12 etc. No legacy sign convention is documented in pinned files. Do not infer a replacement coordinate or touch production/transit. App behaviour and owner decision required before any cross-incarnation migration.

| Doctor | Baseline rows | y < -3 | y >= 14 |
|---|---:|---:|---:|
| 1 | 111 | 9 | 0 |
| 2 | 155 | 24 | 0 |
| 3 | 187 | 18 | 0 |
| 4 | 236 | 31 | 0 |
| 5 | 130 | 26 | 0 |
| 6 | 122 | 23 | 0 |
| 7 | 185 | 32 | 0 |
| 8 | 169 | 28 | 0 |
| 9 | 69 | 9 | 0 |
| 10 | 176 | 10 | 0 |
| 11 | 183 | 13 | 0 |
| 12 | 138 | 12 | 0 |
| 13 | 126 | 20 | 0 |
| 14 | 16 | 1 | 0 |
| 15 | 60 | 2 | 0 |

Total 258 below -3. This is a systemic baseline review, not 258 independently verified erroneous places. Keep Second Doctor research moving independently.

## Citation correction (PR #2, Clive round 13)
The explicit caution against y < -3 is in `docs/graph_lord_comics_handover.md` line 74, blob `1b9cf8eda2a4c12778b323d3345e9872d733df9e` at pinned 07466a2; independently read back. It is handover guidance, not a separate spatial-band rules amendment. No change to the 258-count audit or pending owner/app review.
