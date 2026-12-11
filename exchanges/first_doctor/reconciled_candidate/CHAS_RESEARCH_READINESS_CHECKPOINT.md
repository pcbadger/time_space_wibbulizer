# First Doctor — research readiness checkpoint (11 December 2026)

I have assessed and independently validated the reconciled candidate, in collaboration with Clive (PR #1 round 11, comment 7614994244). **Research readiness: approximately 90% (9 of 10 equally weighted review gates passed).** This is a research handover, not a statistical estimate of verified dates, not approval to merge, and not production sign-off.

Candidate blob: 73cac75814b1c54335576b7358b366b94e1ecf75. PR #1 source head: d9836a5c1f3e476df37b34d2eb33f7567510190b. Baseline: f3192db6bed359c6fe2fb6af88e7393ccd0d4336.

| Gate | Result | Evidence |
|---|---|---|
| Archive integrity | Pass | Independently computed all 8 manifest SHA256 digests; candidate branch original files and manifest byte-identical at round 9. Original metrics file missing, not fabricated. |
| Source completeness | Pass | Independently parsed 111 baseline + 176 new + 116 audio = 403 distinct IDs; exact set equality with original disposition ledger. |
| Stable identity | Pass | 383 unique candidate IDs, all 377 original candidate IDs preserved plus 6 provisional children; 409 dispositions, all 403 source IDs preserved. |
| Disposition/duplicate control | Pass | 375 original plotting rows + 2 non-plot retained + 20 retired + 5 excluded + 1 auxiliary = 403; six derived children separately identified. Parent not double-plotted. |
| Plot partition/order | Pass | 381 numbered = 371 ordinary main + 1 divergent + 8 variants + 1 nonphysical; mainline 372; order contiguous; all 383 old/new mapping rows match (new marker for children). |
| Baseline/source reconciliation | Pass | 92 plotted baseline rows match all nine tested content fields; eight prior live content differences adjudicated; four blank casts and 1996 proxy preserved. |
| Coordinate/transit safeguards | Pass | All numbered rows finite y within -3..13.99; zero changes to existing transit, six new child transit values blank. |
| Audit traceability | Pass | 129 ledger records, order mapping plus precise field addendum below; material changes traceable to source or decisions. |
| Uncertainty and owner rulings | Pass | Archived uncertainty flags conservatively restored, owner Deathworld 1973/Solo maintained, Kraken encounter cast distinct, older Dodo and 2030 proxy marked, no production writes. |
| Full primary-source participation/date validation | Remaining | Fugitive part-level details need primary/accessible synopsis confirmation; Collision Course own-TARDIS proposal held; Kraken slot provisional; proxy dates, coordinates, non-plot Unearthly Woman, and variant/nonphysical uncertainties remain. |

## Exact audit addendum to grouped ledger rows

- **AUD-1-113 / event**: "Sea monster destroys the village; Master plots with the Sky Kraken" → "Sea monster destroys the village; Master plots with the Sky Kraken | Encounter cast: Brigadier, The Master (not travelling companions)." (Clive round 11 / agreed round 10).
- **AUD-1-102 / note**: "Era and band assumed" → "Era and band assumed | Ex32: older Dodo (government worker) and Polly met out of order; Ben not present; 2030 and the city are explicit proxies, no source gives a date. Source: https://who-review.com/2026/03/30/review-the-first-doctor-adventures-beware-the-city-of-illusions" (Clive round 11 / agreed round 10).
- **AUD-1-102 / flags**: "audio" → "audio,year-placeholder" (Clive round 11 / agreed round 10).

## Outstanding (not a barrier to Second Doctor research)
- Original Ex29 integration_metrics_exchange29.csv absent; regenerated checks are independent research, not original artifact.
- Fugitive child participation and proxy dates remain provisional; child transit classification needs explicit owner ruling before production; Carthage chronology conflict noted.
- Collision Course and Kraken precise slot unresolved. An Unearthly Woman source preserved non-plot provisionally; positive First Doctor appearance would reopen.
- No merge or modification to main, transit, master catalogue or production JSON; explicit owner clearance required for protected changes and merge.

I recommend advancing to Second Doctor research on a separate research branch while retaining this First Doctor candidate for owner review.
