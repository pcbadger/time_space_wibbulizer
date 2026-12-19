# Proposal (review only): story/beat classification and date-range plotting

**Status:** DESIGN PROPOSAL ONLY — no implementation, migration, schema decision or merge approval. Owner review required.  
**Scope:** Four new classifications — divergent timeline, companion only, spin off, apocryphal — and consistent date-range storage/point rendering for beats and stories.

## Existing behaviour to preserve

- Beat flags are stored in `flags` (e.g. `regen`, `flashback`, `flashforward`); existing flags and explicit manual clearings must survive saves/rebuilds.
- Divergence is already described as a **branch**: `branchId` on beats, with Eighth Doctor `eighth-A` / legacy `8th-eda`. This is not yet a generic user-facing classification system.
- Companion-only beats are already a documented concept. `data/spinoffs.json` and `data/variants_apocrypha.json` are separate datasets, outside the ordinary editor's edit scope; don't silently widen write permissions.
- **Beat ranges already partly exist**: `v2.yearFrom`, `v2.yearTo`, numeric `year`, `yearLabel`. The editor guide says Year is the start, Date range end is optional, and the build plots the midpoint; `editor/timeline.py` implements this. This proposal is to make range semantics consistent across the app and story layer, **not** to introduce a competing range schema.
- Preserve existing stable IDs, story/beat relationships, original records, provenance, confidence, uncertainty, and owner rulings. No silent classification or date promotion.

## Proposed classification model

Prefer a **single controlled vocabulary** for the four new flags, rather than four independent bespoke UI systems. Suggested canonical beat tokens (names for review, not final schema): `divergent-timeline`, `companion-only`, `spin-off`, `apocryphal`. Provide display labels with spaces. The editor should offer checkboxes/chips, the viewer should offer filters and clear badges/tooltips, and search/export should retain them. Allow multiple applicable flags; they are **not mutually exclusive**. Never infer Doctor presence merely from a companion flag.

### 1. Divergent timeline

**Why:** Avoid presenting alternative events as though they happened on the main Doctor timeline; enable readers to follow a branch and return to its divergence point; support Doctors other than Eight without hard-coded title lists.

**How:** Use `divergent-timeline` as a **classification/visibility flag**, but retain `branchId` as the actual structural identity. For a navigable branch, require a stable branch identifier plus optional parent/branch-point reference (prefer existing beat/story stable IDs). The flag alone must **not** create or move a branch. An unassigned divergent flag may be displayed as 'divergent — branch not yet mapped'. Avoid assuming every alternate Doctor is a distinct branch. Preserve `eighth-A` / `8th-eda` compatibility until an approved migration. A later generic branch registry may be appropriate, but do not implement it as a prerequisite to classification.

### 2. Companion only

**Why:** Show independent companion journeys without implying that the Doctor participated; improve filtering and chronology while preserving the difference between a Doctor's route and a companion's.

**How:** `companion-only` means **no Doctor physically present in this beat**. Store actual companion participants using existing cast/presence fields, and retain their own chronology/group context. A story can contain both companion-only and Doctor-present beats; do not automatically mark every beat in such a story. Show a badge and filter, and omit these beats from Doctor-presence calculations. Distinguish 'Doctor absent' from 'Doctor presence unknown' (unknown must not be auto-flagged).

### 3. Spin off

**Why:** Let viewers include/exclude related series while keeping canonical story identity and source medium intact; avoid conflating a spin-off production with a companion-only scene.

**How:** `spin-off` is best treated as **story/series classification**, inherited for display by its beats when appropriate, rather than duplicating a manually editable flag across thousands of beats. Derive from an explicit series/master-group mapping with an override for edge cases; preserve `spinoffs.json` and its existing grouping. A Doctor can appear in a spin-off, and a companion-only beat need not be in a spin-off. Viewer filters should work across the main and spin-off datasets; editor changes to separate spin-off files require explicit scope approval.

### 4. Apocryphal

**Why:** Distinguish alternative, parody, non-canonical or disputed continuity without deleting records or asserting that the events belong on the primary timeline.

**How:** `apocryphal` should be a provenance/continuity classification, not a judgement derived mechanically from media or branch status. Preserve source, evidence and owner decision. Default classification at story level where appropriate, with beat-level override only when a story mixes scopes. Keep `variants_apocrypha.json` distinct. A story can be both apocryphal and divergent; the concepts are not synonyms. Provide clear viewer badges and include/exclude filters.

## Story-level vs beat-level semantics

Recommend canonical story classification stored on the persistent story record **once the story registry is adopted**, with beat-level overrides and effective labels computed for display. Until then, do not invent story IDs or rewrite the existing catalogue: define a backward-compatible mapping/derivation using existing stable identity and source metadata. For mixed stories, show 'contains companion-only beats' rather than declaring the whole story companion-only. Explicitly define whether story badges mean 'all beats', 'some beats', or 'story provenance'. Preserve manually cleared flags and distinguish absent from explicitly false.

## Date ranges stored; single point plotted

**Why:** A date often is only constrained to an interval. A single asserted year falsely implies precision; a full visual span could clutter the timeline. Storing the range while plotting one point keeps evidence and the current visual language.

**How (beat):**
- Reuse `v2.yearFrom` and `v2.yearTo` as inclusive endpoints; `year` remains a **derived display/plot coordinate**, not the source of truth when a range exists. Preserve `yearLabel`, date confidence, date source and precision.
- Exact date: no range end (or equal endpoints if legacy data requires); range: both endpoints required and start <= end. Reject malformed or reversed intervals. Preserve unknown/unbounded dates as unknown, not fabricated endpoints.
- Default plot point = arithmetic midpoint, using a numerically safe implementation and existing date-coordinate conventions. For asymmetric evidence, consider a future explicitly sourced preferred point, but do not silently replace the midpoint with a guessed event date.
- On hover/selection/search/export, show the **full range** and an indication that the dot is its midpoint, e.g. '1980–1990 (plotted at 1985)'. A dot must not visually imply that 1985 is the confirmed event year.
- Moving a range in batch moves **both** endpoints; editing the plotted point should not silently collapse the range. Rebuilding must be deterministic and preserve manually entered endpoints.

**How (story):**
- Prefer deriving a **story date envelope** (earliest known beat start to latest known beat end) from its constituent beats, and storing/caching it only if needed for performance; never overwrite beat dates with the envelope. Stories with multiple time-travel settings may span enormous intervals: the envelope is an index, **not** an assertion that the whole story happens continuously throughout it.
- For story-level point placement, choose and document a policy: preferred story anchor/lead beat when known; otherwise midpoint of the story envelope with an explicit 'derived' label. Do not replace personal Doctor chronology with calendar midpoint.
- Where the story has an independently evidenced publication or narrative date range, keep it separate from the derived beat envelope and separate **fictional calendar date** from **publication date**.

## UI / implementation route (suggested, not authorised)

1. **Inventory and contract:** identify existing flag parser/allowlists, editor save/rebuild, app filtering/search, branch routing, story aggregation, and date parsing/plotting. Confirm current coverage before coding.
2. **Data schema:** specify flag names, story/beat precedence, unknown vs false, source/provenance, `branchId` semantics, date endpoints and story envelope. Provide a compatibility reader for old JSON; no bulk rewrite by default.
3. **Viewer:** badges, legend, independent filters and search for all four; branch navigation only where branch links exist; range tooltip and midpoint marker; preserve current visual order and stable IDs.
4. **Editor:** opt-in controls for editable Doctor beats; date range end already exists, so improve clarity/validation rather than duplicate it. Keep spin-off/variant datasets read-only unless The Dude explicitly expands scope. Preserve cleared flags through save/preview/rebuild.
5. **Tests and rollout:** audit existing tests first; add only missing cases for combined flags, mixed-story inheritance, absent vs unknown, branch aliases, single-date/range/unknown, reversed endpoints, deterministic midpoint, story envelope, filter/search, stable IDs and rebuild idempotence. Use fixtures and a read-only dry run before any data migration.

## Decisions requested from reviewers

- Confirm proposed canonical flag tokens and whether story classifications should live in a story registry versus derived metadata until registry adoption.
- Decide whether a divergent flag without a `branchId` is allowed as a visible 'unmapped' classification.
- Confirm story point policy: explicit anchor first, midpoint fallback; and whether huge/non-contiguous story envelopes should suppress the point or carry a warning.
- Confirm separate-dataset edit permissions remain unchanged.

**Non-goals:** No data cleanup or re-adjudication of existing story identities; no implementation of a general branch registry now; no new permanent IDs; no automatic canon rulings; no deployment or merge.
