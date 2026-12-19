# Divergent branches, flags and the editor: plan (draft for review; design only)

Follows PR 91 (Chas, 19 Dec 2026) and The Dude's rulings: most but not all divergent timelines feature variant Doctors; some divergent timelines reconnect with the main timeline and some just stop; most but not all companion-only stories are spin-offs.

## What exists
- Beats carry an optional `branchId` (217 beats, 12 branch IDs) and `branchFromId`; the viewer draws each branch as its own line. A branch has no name, end state or description anywhere.
- Story IDs are now in the data (`storyId`), so classifications can be keyed by story.

## Proposed (nothing below is applied by this PR)
1. **Branch table** `docs/migration/divergent_branches_v1.csv`: one row per branch ID with display name, where it splits off, end state (reconnects / ends / unknown), rejoin reference, evidence. A first draft of the 12 existing branches is included with names marked DRAFT and every end state `unknown` unless the data already says so. Stories link to a branch by `branchId`; a divergent story without one stays "divergent, branch not mapped".
2. **Classification table** keyed by story ID with beat overrides (columns as in PR 91: story_id, classification, value true/false/unknown, source/evidence, decided_by, decision_date). Tokens: existing `spinoff` and `variant` kept; add `divergent-timeline`, `companion-only`, `apocryphal`. `divergent-timeline` does not require a variant Doctor; `companion-only` and `spinoff` are independent; explicit false beats inherited true; absent is not false.
3. **Build** projects the tables into the data (read-only projection), with a test that every classified story ID exists and every branch ID used by a beat has a row.
4. **Viewer**: badges and filters only, no navigation edges from a flag alone.
5. **Editor** (separate, later step): a branch dropdown and the three new flag checkboxes on a beat, saved as ordinary corrections. Editing the branch table itself stays a CSV edit at first; an editor screen for it would be a further step.

## Size
Steps 1 to 4 are a modest data and test change. Step 5 (beat-level branch dropdown and flags) is small because it reuses the corrections route; a branch-table editor is medium because it needs a new write route and its own validation.

## Decisions needed from The Dude
Branch display names and end states; whether the three new tokens are wanted as named; the order of the 28-group review.
