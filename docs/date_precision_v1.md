# Date precision (v1, 15 Dec 2026, requested by The Dude)

Each beat now has two fields under `v2`, set by `build_v2.py` from the beat's label and date source:

- `datePrecision`: `day`, `month`, `year` or `approximate`.
  - day: the label gives a specific day (for example "5 June 1866" or an infobox setting day).
  - month: month but no day (an AHistory range such as August / September is stored as its earliest month).
  - year: the source gives only a year. The decimal in `year` is a sort position, not a date.
  - approximate: circa, a decade or century, a midpoint, or an inferred or interpolated year. A whole year that is a multiple of 50 and not marked as sourced is also treated as approximate.
- `dateOffsetDerived`: true when `year` carries a decimal that is only an ordering offset (year or approximate precision). A reader must not take 1995.75 as October 1995.

Display rule: show only the precision the source supports (year-only beats show the year, never a month or day).

The classification is by rule on the label text, so spot-check it; it errs towards `approximate` when the label says so.
