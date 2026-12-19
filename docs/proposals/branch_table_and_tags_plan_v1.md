# Divergent branches, flags and the editor: plan (draft for review; design only)

Follows PR 91 (Chas, 19 Dec 2026) and The Dude's rulings: most but not all divergent timelines feature variant Doctors; some divergent timelines reconnect with the main timeline and some just stop; most but not all companion-only stories are spin-offs.

## What exists
- Beats carry an optional `branchId` (217 beats, 12 branch IDs) and `branchFromId`; the viewer draws each branch as its own line. A branch has no name, end state or description anywhere.
- Story IDs are now in the data (`storyId`), so classifications can be keyed by story.

## Proposed (nothing below is applied by this PR)
1. **Branch table** `docs/migration/divergent_branches_v1.csv`: one row per branch ID with display name, where it splits off (a resolvable beat ID; prose goes in the description column), end state (reconnects / ends / unknown), rejoin reference, evidence. A first draft of the 12 existing branches is included with names (now approved) and every end state `ends` as The Dude's default (see below; a default, not evidence). Stories link to a branch by `branchId`; a divergent story without one stays "divergent, branch not mapped".
2. **Classification table** keyed by story ID with beat overrides (columns as in PR 91: story_id, classification, value true/false/unknown, source/evidence, decided_by, decision_date). Tokens: existing `spinoff` and `variant` kept; add `divergent-timeline`, `companion-only`, `apocryphal`. `divergent-timeline` does not require a variant Doctor; `companion-only` and `spinoff` are independent; explicit false beats inherited true; absent is not false.
3. **Build** projects the tables into the data (read-only projection), with a test that every classified story ID exists and every branch ID used by a beat has a row.
4. **Viewer**: badges and filters only, no navigation edges from a flag alone.
5. **Editor** (separate, later step): a branch dropdown and the three new flag checkboxes on a beat, saved as ordinary corrections. Editing the branch table itself stays a CSV edit at first; an editor screen for it would be a further step.

## Rulings and refinements (The Dude, 19 Dec 2026, 14:50 onwards)
- **Apocryphal** means the story is displayed but not connected to the timeline (no line or navigation edge to or from the main sequence). It is not applied to any story currently in the data without careful review; the token exists, unused, until the 28-group review decides which groups qualify. File membership of variants_apocrypha.json does not decide it, and `variant` is not `apocryphal`.
- **Divergent timeline** is derived from a beat or story having a `branchId`; a separate explicit flag is only for known-divergent stories whose branch is not mapped yet, so the two cannot contradict.
- **Companion-only** is derived where every beat of a story has `v2.doctorsPresent` empty ("No Doctor"), with a per-story override. Unknown doctorsPresent counts as unknown, never as companion-only. It stays independent of `spinoff`; the exceptions (companion-only but not spin-off, and the reverse) are listed for review.
- Open implementation check: whether the viewer already has a "display without connecting" state that apocryphal can reuse (plotScope values and the unmapped-branch state are the candidates) before adding a new one.

## Aliases
`eighth-A` and `8th-eda` are documented legacy aliases (Chas, PR 95 review). Both raw IDs stay as they are and the relationship is recorded in both rows' notes before any navigation work; no ID rewrite.

## End state default (The Dude, 19 Dec 2026, 15:06)
Every branch defaults to end state `ends` (does not rejoin the main timeline). It is a default, recorded as such in each row's note, not a verified fact; a branch that reconnects is changed individually, with its rejoin reference.

## Size
Steps 1 to 4 are a modest data and test change. Step 5 (beat-level branch dropdown and flags) is small because it reuses the corrections route; a branch-table editor is medium because it needs a new write route and its own validation.

## Decisions needed from The Dude
Branch end states (display names approved by The Dude, 19 Dec 2026); whether the three new tokens are wanted as named; the order of the 28-group review.
