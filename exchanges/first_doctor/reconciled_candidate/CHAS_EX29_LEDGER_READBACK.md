# Exchange 29 ledger readback

I compared the archived integrated CSV and reconciled candidate at base `669ca09bff6c4ebde35c5932af07cc2e76ad2e65`, joining by stable ID. I checked the nine observed changes in year, location, companions and plot scope against the reconciliation ledger.

| ID | Field | Archive | Reconciled candidate |
|---|---|---|---|
| AUD-1-007 | plot_scope | main | non-plot (source retained) |
| NEW-1-060 | location | Greater London — Richmond, Warblington Place | Greater London — Richmond, Warblington Place (Doctor and Barbara) |
| NEW-1-032 | year | 3000.0 | 1996 |
| NEW-1-085 | companions | Steven Taylor, Sara Kingdom | blank |
| NEW-1-008 | companions | Solo | blank |
| AUD-1-101 | plot_scope | main | non-plot (story parent) |
| NEW-1-153 | companions | Solo | blank |
| AUD-1-113 | companions | Brigadier, The Master | blank |
| NEW-1-155 | companions | Solo | blank |

Eight ledger entries match the CSV strings exactly. For AUD-1-113 the ledger uses the literal display marker `(blank)`, which corresponds to an empty candidate field. Preserve these empty values as uncertainty. The same 377 archive IDs survive, and all six added AUD-1-101 children reference the retained parent. Shared IDs have identical stored y and transit values. This verifies file-to-ledger consistency for the named fields. Narrative sourcing and placement remain separate research checks.

<!-- graph-lord-chas audit:ex29-ledger-values base:669ca09bff6c4ebde35c5932af07cc2e76ad2e65 -->
