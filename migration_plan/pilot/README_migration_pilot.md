# Fifth Doctor pilot — original bundle notes

The original downloadable pilot bundle included the migration proposal, this read-only Python prototype, eight automated tests and the Eyespider CSV. Its **text/source contents are expanded** in this Git folder instead of storing a redundant binary ZIP.

The original pilot ran a synthetic three-record integration fixture and normalisation tests, but was not executed end-to-end against a local copy of the 520-record Fifth Doctor dataset. The 520-record summary was separately computed from the connected GitHub branch.

From the repository root:

```bash
cd migration_plan/pilot
python -m unittest -v test_fifth_doctor_migration_pilot.py
python fifth_doctor_migration_pilot.py ../reference/eyespider_complete_adventures.csv ../../data/doctor_05.json --out fifth_audit_out
```

The script writes `A.jsonl`, `B.jsonl`, `LEDGER.jsonl` and `summary.json`; these are *candidate triage outputs*, not an approved migration. No IDs are allocated, and no source data is modified.

Limitations: no publication verification, aliases, adaptation reconciliation, episode-component verification, cross-Doctor resolution or authoritative duplicate adjudication.
