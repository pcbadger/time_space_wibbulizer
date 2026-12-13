#!/usr/bin/env python3
"""Derived date and location confidence for First and Second Doctor beats (The Dude, 12 Dec 2026).

Adds two fields to each beat: dateConfidence and locationConfidence, each one of
low, low-medium, medium, high. They are derived from the flags the beats already carry, so they can be
reproduced; they are not a new reading of any story. Rules (also in docs/build_guide.md):

Date
  high        date-owner-locked, or confidence "verified" with no date-negative flag
  low         any of year-placeholder, date-estimate, year-interpolated, chronology-estimate, band-estimate,
              band-unconfirmed, order-window-only, unit-date, year-floored
  low-medium  year-chained (date follows from a neighbouring beat)
  medium      none of the above (a stated date that has not been checked against the story)
Location
  low         location-estimate, location-unconfirmed, band-estimate, band-unconfirmed
  low-medium  setting-inferred, coordinate-estimate, location-candidate, location-partial
  high        confidence "verified" with no location-negative flag
  medium      none of the above (a stated place that has not been checked against the story)
The first matching rule wins, in the order listed (negative flags before verified; owner-locked first).
Nothing here upgrades an evidence level: the existing confidence, flags and notes are left as they are.
"""
DATE_LOW = {"year-placeholder", "date-estimate", "year-interpolated", "chronology-estimate", "band-estimate",
            "band-unconfirmed", "order-window-only", "unit-date", "year-floored"}
DATE_LOWMED = {"year-chained"}
LOC_LOW = {"location-estimate", "location-unconfirmed", "band-estimate", "band-unconfirmed"}
LOC_LOWMED = {"setting-inferred", "coordinate-estimate", "location-candidate", "location-partial"}


def rate(beat):
    fl = set(beat.get("flags") or [])
    ver = beat.get("confidence") == "verified"
    if "date-owner-locked" in fl:
        d = "high"
    elif fl & DATE_LOW:
        d = "low"
    elif fl & DATE_LOWMED:
        d = "low-medium"
    elif ver:
        d = "high"
    else:
        d = "medium"
    if fl & LOC_LOW:
        l = "low"
    elif fl & LOC_LOWMED:
        l = "low-medium"
    elif ver:
        l = "high"
    else:
        l = "medium"
    return d, l


def apply(beats):
    for b in beats:
        b["dateConfidence"], b["locationConfidence"] = rate(b)
    return beats
