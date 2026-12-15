# Tool organisation

Proposed 15 December 2026, 12:03 GMT.

- `tools/research/`: cross-reference sources, audit chronology, compare cast and locations, generate research proposals.
- `tools/build/`: active generators for application assets and production data.
- `tools/download/`: acquisition of source material.
- `tests/`: application regression tests and performance benchmarks.
- `archive/`: superseded scripts and associated legacy configuration, retained with provenance and replacement instructions.

Classify by actual behaviour and dependencies, not filename alone. Keep source material, research evidence and production data in their existing locations. Inventory scripts across tools and eyespider/scripts; update imports, root discovery, CI, docs and command references before moving. Preserve historical references where appropriate. Do not run legacy builders against production data. Verify build outputs unchanged and run regression tests. Mixed-purpose scripts should be documented before relocation.

Known examples: build_portrait_manifest.py belongs in build; bench_zoom.py belongs in tests; build_doctor_01.py is a legacy builder, archive only after dependency audit. Implementation pending.
