# Tech debt and deferred improvements

Items agreed as "later" so they are not lost. Add the date, who raised it and what would close it.

## Interface

* **JSON loader hardening** (Chas, PR 71 round 230; The Dude: log it, do not build now, 16 Dec 2026).
  * Check IDs before replacing the view: two differently named copies in one batch gave 10 rows with 5 unique IDs. Report conflicting files and keep the current view intact rather than silently picking a winner.
  * Count only files that contribute beats, and report empty, unsupported and unreadable inputs separately (five beats plus `{}` currently says "5 beats from 2 file(s)").
  * Clear the picker in `finally`, so an apply error also allows a retry.
  * `applyLoadedBeatArray` replaces beats but `mergeCompanionBranches` keeps earlier imports that the next file lacks. Test file A with a custom companion then file B without it, and restore the built-in baseline on replacement.
  * Keep Replace as the default; label the picker "Load JSON, replaces current view". Hold off on an Add mode until conflicts have an explicit policy.
* **Debug drawer hit targets**: test all three drawer buttons for real hit targets with the header wrapped at phone width; check grey-theme contrast of the emoji toggles (1963 and 1970 themes especially).
* **Full performance review** (The Dude, 15 Dec 2026): magnify and focus-slider drawing on low-spec machines; "draft mode" while moving is parked until this.
