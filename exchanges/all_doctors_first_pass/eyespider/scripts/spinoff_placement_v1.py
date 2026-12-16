#!/usr/bin/env python3
"""Spin-off placement from The Dude's bearings (16 Dec 2026 20:07, rule refined 20:15 and 20:16).

Writes rows into docs/eyespider_combined_list/beat_corrections_v1.csv (the sanctioned data-edit route; build_v2.py
applies them).  Re-running removes the rows this script wrote earlier and writes them again, so it is idempotent.
Also writes docs/eyespider_combined_list/spinoff_placement_v1.csv (one line per beat: old value, new value, rule).

Rule (The Dude): the bearings win, except that a specific date (wiki infobox, wiki single year tag, AHistory, owner
entry) at least ten years outside the bearing's range is used instead.  Weak dates (inferred, interpolated,
placeholder, century/decade midpoints) never count as specific.

Run from a repo worktree (reads the beats from GL_BASE, default origin/main):  GL_REPO=$PWD python3 -I exchanges/all_doctors_first_pass/eyespider/scripts/spinoff_placement_v1.py
Then rebuild:  build_v2.py, id_maps.py.
"""
import csv, glob, io, json, os, sys

ROOT = os.environ.get("GL_REPO", os.getcwd())
D = os.path.join(ROOT, "docs", "eyespider_combined_list") + os.sep
TAG = "Spin-off bearings (The Dude, 16 Dec 2026 20:07)"
CORR = D + "beat_corrections_v1.csv"

# The beats are read from the base commit (default origin/main), not from the working tree, so that a re-run after
# build_v2.py has already applied these corrections still sees the original values (idempotent).
import subprocess
BASE = os.environ.get("GL_BASE", "origin/main")
beats = {}
names = subprocess.check_output(["git", "-C", ROOT, "ls-tree", "--name-only", BASE, "data/"]).decode().split()
for f in sorted(names):
    if not f.endswith(".json") or f.endswith("manifest.json"): continue
    d = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", "%s:%s" % (BASE, f)]).decode("utf-8")); d = d["beats"] if isinstance(d, dict) else d
    for b in d: beats.setdefault(b["id"], b)

rows = []      # corrections: (beat id, field, json value, reason)
report = []    # (beat id, title, series, what, old, new, rule)
def need(bid, title_start):
    b = beats[bid]; assert b["title"].startswith(title_start), (bid, b["title"], title_start); return b

def put(bid, field, value, why):
    rows.append((bid, field, json.dumps(value, ensure_ascii=False), "%s: %s" % (TAG, why)))

def old_date(b): return "%s %s" % (b.get("year"), b.get("yearLabel"))

def set_date(bid, title, series, year, label, source, why, status="interpolated", conf="ruling"):
    b = need(bid, title)
    put(bid, "year", year, why); put(bid, "yearLabel", label, why); put(bid, "dateConfidence", conf, why)
    put(bid, "v2.dateStatus", status, why); put(bid, "v2.dateSource", source, why)
    put(bid, "v2.dateBeforeCorrection", old_date(b), why)
    report.append((bid, b["title"], series, "date", old_date(b)[:90], "%s %s" % (year, label[:70]), why))

def set_loc(bid, title, series, loc, y, source, why, status=None, conf="ruling"):
    b = need(bid, title)
    put(bid, "location", loc, why); put(bid, "y", y, why); put(bid, "locationConfidence", conf, why)
    put(bid, "v2.locationSource", source, why)
    if status: put(bid, "v2.locationStatus", status, why)
    report.append((bid, b["title"], series, "location", "%s (y %s)" % ((b.get("location") or "")[:60], b.get("y")), "%s (y %s)" % (loc, y), why))

def yr(bid, title):
    b = need(bid, title); return float(b["year"])

def lab(y, text): return "~%.2f (PLACED: %s; plotting proxy, not a story date)" % (y, text)

# ---- anchors read from the data ------------------------------------------------------------
TALONS = yr("93", "The Talons of Weng-Chiang")           # 1892.5
BOOM = yr("178", "Boom Town")                              # 2006.5
UTOPIA = yr("200a", "Utopia")                              # 2007.48 (Cardiff Rift scene)
STOLEN = yr("211a", "The Stolen Earth")                    # 2009.5
VICTORY = yr("218", "Victory of the Daleks")               # 1941.3
GALLIFREY_800 = 2363.0   # Gallifrey time follows the Doctor's age (build guide 3.1: 1963 at about 400, 2263 at about 700, 3363 at about 1800), so age 800 is 2363

# ---- 1. K9 (Australian series): London 2050, settled -----------------------------------------
for b in sorted([b for b in beats.values() if b["v2"].get("masterGroup") == "K9 (Australian series)"], key=lambda x: x["v2"]["masterOrder"]):
    why = "K9 series: London, 2050, settled (The Dude 16 Dec 2026 20:07: put it there and do not raise it again)"
    bid = b["id"]
    assert b["location"] == "London (2050)" and 2050 <= b["year"] < 2051, b
    put(bid, "dateConfidence", "high", why); put(bid, "v2.dateStatus", "sourced", why)
    put(bid, "v2.dateSource", "The Dude ruling 16 Dec 2026: K9 series is London 2050; order inside the year follows the episode number (plotting offset)", why)
    put(bid, "locationConfidence", "high", why); put(bid, "v2.locationStatus", "sourced", why)
    put(bid, "v2.locationSource", "The Dude ruling 16 Dec 2026: K9 series is London 2050", why)
    report.append((bid, b["title"], "K9", "status", "researched: one wiki page", "sourced: The Dude ruling", why))

# ---- 2. The Churchill Years: first half in the two years before Victory of the Daleks, second half after, London --
CH = "The Churchill Years"
first_lo, first_hi = VICTORY - 2.0, VICTORY
# 1.1 The Oncoming Storm (London, Dec 1939 = 1939.96) already inside the first-half window: unchanged.
need("row1714", "The Oncoming Storm")
why = "Churchill Years first half sits in the two years before Victory of the Daleks (%.2f to %.2f), London" % (first_lo, first_hi)
set_date("row1715", "Hounded", CH, 1940.60, lab(1940.60, "Churchill Years 1.2, first half before Victory of the Daleks %.1f; wiki infobox says autumn 1941, within ten years so the bearing wins" % VICTORY),
         "The Dude ruling 16 Dec 2026 (Churchill Years bearing); earlier value was the wiki category year 1941", why)
set_loc("row1715", "Hounded", CH, "London", 1.0, "wiki infobox London (autumn 1941) and The Dude's Churchill bearing (London)", why)
# 1.3 Living History: wiki infobox Britain, 55 BC: a specific date 1,990 years outside the range, so it is used
set_date("row1716", "Living History", CH, -55, "55 BCE (Tardis Wiki infobox setting: Britain, 55 BC; story-level; replaces the inferred ~2171)",
         "Tardis Wiki infobox setting Britain, 55 BC (category 'Stories set in 55 BC'); a specific date at least ten years outside the Churchill bearing, so used (The Dude 16 Dec 2026 20:15)",
         "Living History (Churchill Years 1.3): wiki says Britain, 55 BC, far outside the bearing range, so the wiki date is used", status="researched: one wiki page", conf="researched, one wiki page")
set_loc("row1716", "Living History", CH, "Britain (55 BC)", 3.5, "Tardis Wiki infobox setting Britain, 55 BC (England band middle, vague)",
        "Living History: wiki place Britain, 55 BC used with the wiki date", status="researched: one wiki page", conf="researched, one wiki page")
set_date("row1717", "The Chartwell Metamorphosis", CH, 1941.10, lab(1941.10, "Churchill Years 1.4, first half before Victory of the Daleks %.1f" % VICTORY),
         "The Dude ruling 16 Dec 2026 (Churchill Years bearing); no dated wiki information (setting Chartwell only)", why)
set_loc("row1717", "The Chartwell Metamorphosis", CH, "London (Chartwell is Churchill's home in Kent)", 1.0,
        "The Dude's Churchill bearing (London); the wiki infobox names Chartwell, Kent only", why)
# 2.1 Young Winston: wiki infobox Cuba, 1895; specific date 44 years before the range: unchanged
need("row1721", "Young Winston")
report.append(("row1721", "Young Winston", CH, "kept", "1895.5 London", "unchanged", "wiki infobox Cuba, 1895: specific date at least ten years outside the second-half range, kept"))
set_date("row1718", "Human Conflict", CH, 1941.50, "1941 CE (Tardis Wiki infobox setting: London, 1941; ordered after Victory of the Daleks %.1f by the Churchill bearing)" % VICTORY,
         "The Dude ruling 16 Dec 2026 (Churchill Years bearing: second half after Victory of the Daleks); wiki year 1941 kept, offset only",
         "Churchill Years second half sits after Victory of the Daleks %.1f; the wiki year 1941 is kept and only the offset inside the year changes" % VICTORY, status="interpolated")
for bid, t in (("row1719", "I was Churchill's Double"), ("row1720", "Churchill Victorious")): need(bid, t)   # inside the second-half range already

# ---- 3. Jago & Litefoot: start 6 months after The Talons of Weng-Chiang, spread over three years, London -------
JL = "Jago & Litefoot"
jl_start, jl_end = TALONS + 0.5, TALONS + 3.5
jl = [("The Jago & Litefoot Revival (Revival)", ["row1591", "row1592"], "The Jago & Litefoot Revival"), ("Chronoclasm", ["row1680"], "Chronoclasm"),
      ("Jago In Love", ["row1681"], "Jago In Love"), ("Beautiful Things", ["row1682"], "Beautiful Things"), ("The Lonely Clock", ["row1683"], "The Lonely Clock"),
      ("The Hourglass Killers", ["row1684"], "The Hourglass Killers"), ("Masterpiece", ["row1679"], "Masterpiece"), ("Jago & Litefoot Forever", ["row1686"], "Jago & Litefoot Forever")]
for k, (name, ids, t) in enumerate(jl):
    y = round(jl_start + k * (jl_end - jl_start) / (len(jl) - 1), 2)
    for bid in ids:
        why = "Jago & Litefoot bearing: start 6 months after The Talons of Weng-Chiang (%.1f), spread over three years in series order, London" % TALONS
        set_date(bid, t, JL, y, lab(y, "Jago & Litefoot series order, %s to %s after The Talons of Weng-Chiang %.1f" % ("+0.5", "+3.5", TALONS)),
                 "The Dude ruling 16 Dec 2026 (Jago & Litefoot bearing); replaces the wiki 1890s midpoint or infobox year", why)
        if "Unknown location" in beats[bid]["location"]:
            set_loc(bid, t, JL, "London", 1.44, "The Dude's Jago & Litefoot bearing (London); wiki infobox London", why)
need("row1250", "Voyage to Venus"); need("row1251", "Voyage to the New World")   # Venus 'far future' and Roanoke 1590: specific, far outside, kept
report.append(("row1250", "Voyage to Venus", JL, "kept", "far future Venus", "unchanged", "specific place and date far outside the bearing range"))
report.append(("row1251", "Voyage to the New World", JL, "kept", "Roanoke 1590", "unchanged", "specific place and date far outside the bearing range"))

# ---- 4. Paternoster Gang: start 2 years after The Talons of Weng-Chiang, London -----------------------------------
PG = "Paternoster Gang"
pg = [("row1747", "The Houseguest"), ("row1749", "Till Death Us Do Part"), ("row1750", "Anne of a Thousand Light Years"), ("row1748", "The Final Poblom")]
for k, (bid, t) in enumerate(pg):
    y = round(TALONS + 2.0 + 0.75 * k, 2)
    why = "Paternoster Gang bearing: start 2 years after The Talons of Weng-Chiang (%.1f), then 0.75 year apart in series order, London" % TALONS
    set_date(bid, t, PG, y, lab(y, "Paternoster Gang order from Talons +2 years (%.1f); wiki 1889/1890/1890s are within ten years so the bearing wins" % TALONS),
             "The Dude ruling 16 Dec 2026 (Paternoster bearing)", why)
    if "Unknown location" in beats[bid]["location"]:
        set_loc(bid, t, PG, "London", 1.44, "The Dude's Paternoster bearing (London); the wiki infobox names Warminster Priory, Cumbria for this story", why)

# ---- 5. Class: episode 1 is present day (broadcast date), all Coal Hill School -----------------------------------
need("273.5", "Class: For Tonight We Might Die"); need("V2-TWELFT-0213", "For Tonight We Might Die")   # Oct 2016 already
set_loc("V2-COMPAN-0036", "In Remembrance", "Class", "Greater London — Coal Hill School, Shoreditch", 1.05,
        "The Dude's Class bearing (all Coal Hill School); wiki category Shoreditch", "Class bearing: Coal Hill School")
report.append(("V2-COMPAN-0036", "In Remembrance", "Class", "kept", "1963 (wiki category)", "unchanged", "wiki 'Stories set in 1963' is a specific date more than ten years outside present day, kept"))

# ---- 6. Torchwood TV: S1 from Boom Town to Utopia, S2 from there to just before The Stolen Earth, CoE 2009 ---------
TW = "Torchwood"
s1 = [("V2-TORCHW-0005", "Everything Changes"), ("V2-TORCHW-0006", "Day One"), ("V2-TORCHW-0007", "Ghost Machine"), ("V2-TORCHW-0011", "Cyberwoman"),
      ("V2-TORCHW-0012", "Small Worlds"), ("V2-TORCHW-0014", "Countrycide"), ("V2-TORCHW-0015", "Greeks Bearing Gifts"), ("V2-TORCHW-0016", "They Keep Killing Suzie"),
      ("V2-TORCHW-0017", "Random Shoes"), ("V2-TORCHW-0018", "Out of Time"), ("V2-TORCHW-0019", "Combat"), ("V2-TORCHW-0020", "Captain Jack Harkness"),
      ("V2-TORCHW-0021", "End of Days")]
s2 = [("V2-TORCHW-0026", "Kiss Kiss, Bang Bang"), ("V2-TORCHW-0027", "Sleeper"), ("V2-TORCHW-0028", "To the Last Man"), ("V2-TORCHW-0031", "Meat"), ("V2-TORCHW-0033", "Adam"),
      ("V2-TORCHW-0036", "Reset"), ("V2-TORCHW-0037", "Dead Man Walking"), ("V2-TORCHW-0038", "A Day in the Death"), ("V2-TORCHW-0040", "Something Borrowed"),
      ("V2-TORCHW-0042", "From Out of the Rain"), ("V2-TORCHW-0043", "Adrift"), ("V2-TORCHW-0044", "Fragments"), ("V2-TORCHW-0045", "Exit Wounds")]
def tw_loc(bid, t, why):
    if "Unknown location" in beats[bid]["location"] or beats[bid]["location"].startswith("Cathedral"):
        set_loc(bid, t, TW, "Cardiff", 4.166, "The Dude's Torchwood bearing (all Cardiff)", why)
for k, (bid, t) in enumerate(s1, start=1):
    why = "Torchwood series 1 episode %d: series 1 runs from Boom Town (%.2f) to the Cardiff Rift scene of Utopia (%.2f); End of Days is concurrent with that scene" % (k, BOOM, UTOPIA)
    tw_loc(bid, t, why)
    if t == "Captain Jack Harkness":
        report.append((bid, t, TW, "kept", "1941 (AHistory)", "unchanged", "specific AHistory date 66 years outside the range, kept (and AHistory dates are applied after corrections)")); continue
    y = UTOPIA if k == 13 else round(BOOM + k * (UTOPIA - BOOM) / 13.0, 2)
    set_date(bid, t, TW, y, lab(y, "Torchwood series 1 episode %d of 13, between Boom Town %.2f and Utopia %.2f" % (k, BOOM, UTOPIA)),
             "The Dude ruling 16 Dec 2026 (Torchwood bearing: series 1 end concurrent with the first scene of Utopia, the rest spread back to Boom Town)", why)
exit_wounds = round(STOLEN - 0.02, 2)
for k, (bid, t) in enumerate(s2, start=1):
    why = "Torchwood series 2 episode %d: series 2 runs from the end of series 1 (%.2f) to just before The Stolen Earth (%.2f)" % (k, UTOPIA, exit_wounds)
    tw_loc(bid, t, why)
    y = exit_wounds if k == 13 else round(UTOPIA + k * (exit_wounds - UTOPIA) / 13.0, 2)
    set_date(bid, t, TW, y, lab(y, "Torchwood series 2 episode %d of 13, between the end of series 1 %.2f and just before The Stolen Earth %.2f" % (k, UTOPIA, STOLEN)),
             "The Dude ruling 16 Dec 2026 (Torchwood bearing: series 2 ends just before The Stolen Earth, the rest spread back to the end of series 1)", why)
coe = round(STOLEN + 0.1, 2)
why = "Children of Earth: a week or so in 2009, Cardiff (The Dude); placed after The Stolen Earth (%.2f), before The End of Time" % STOLEN
set_date("V2-TORCHW-0065", "Children of Earth", TW, coe, "~%.2f (PLACED: Children of Earth, a week or so in 2009, after The Stolen Earth %.1f; the exact days are not given; plotting proxy)" % (coe, STOLEN),
         "The Dude ruling 16 Dec 2026 (Torchwood bearing: Children of Earth is a week or so in 2009); the order after The Stolen Earth is Clive's placement", why)
tw_loc("V2-TORCHW-0065", "Children of Earth", why)

# Torchwood in other media: Cardiff where the place is unknown and the wiki names Cardiff or South Wales
for bid, t, wiki in (("V2-TORCHW-0010", "Slow Decay", "Cardiff, mid 2000s"), ("V2-TORCHW-0013", "Hidden", "South Wales, 2008; category Cardiff"), ("V2-TORCHW-0049", "The Sin Eaters", "Cardiff, 2009"),
                     ("V2-TORCHW-0055", "The Wrong Hands", "Cardiff 2009"), ("V2-TORCHW-0056", "Virus", "Cardiff 2009"), ("V2-TORCHW-0060", "Consequences", "Cardiff 2009"),
                     ("V2-TORCHW-0064", "Department X", "G.R. Owen's, 2009; category Cardiff")):
    set_loc(bid, t, TW, "Cardiff", 4.166, "The Dude's Torchwood bearing (all Cardiff); Tardis Wiki infobox: %s" % wiki, "Torchwood in other media: all Cardiff")
# stories with Tosh or Owen are series 1 or 2: weak dates only (specific wiki dates are kept), spread across both series
tw_other = [("V2-TORCHW-0008", "Another Life"), ("V2-TORCHW-0010", "Slow Decay"), ("V2-TORCHW-0048", "Almost Perfect"), ("V2-TORCHW-0029", "Something in the Water"), ("V2-TORCHW-0050", "Into the Silence")]
lo, hi = BOOM, exit_wounds
for k, (bid, t) in enumerate(tw_other, start=1):
    y = round(lo + k * (hi - lo) / (len(tw_other) + 1.0), 2)
    why = "Torchwood novel with Tosh and Owen on its wiki page: series 1 or 2 (%.2f to %.2f); the existing date was only a century/decade midpoint or inferred" % (lo, hi)
    set_date(bid, t, TW, y, lab(y, "Torchwood novel with Tosh and Owen, spread across series 1 and 2 (%.1f to %.2f)" % (lo, hi)),
             "The Dude ruling 16 Dec 2026 (Torchwood bearing: stories with Tosh or Owen are series 1 or 2); Tosh and Owen named on the Tardis Wiki page", why)

# ---- 7. Sarah Jane Adventures: TV already matches (pilot Jan 2007, series 3 ends Nov 2009 = 2009.91 before The End of Time); weak website items get Ealing -
SJ = "Sarah Jane Adventures"
for bid, t in (("V2-SARAHJ-0061", "Monster Hunt"), ("V2-SARAHJ-0065", "Return of the Krulius"), ("V2-SARAHJ-0070", "Defending Bannerman Road"), ("V2-SARAHJ-0079", "Farewell, Sarah Jane")):
    set_loc(bid, t, SJ, "Greater London — Bannerman Road, Ealing", 1.339, "SJA series is present-day Ealing (The Dude); Tardis Wiki category 'Stories set in Ealing'",
            "SJA bearing: present-day Ealing for the website and mini-episode items with no place")

# ---- 8. Gallifrey series: on Gallifrey, dated from the Doctor aged 800 (2363); Time War and War Room volumes by the Time War ruling ---------------
GA = "Gallifrey"
GBF = "V2-GALLIF-"
def gb(n): return GBF + "%04d" % n
# series proper: (series number, episode order, beat number, title, place rule)  place: 'G' set Gallifrey, 'N' no place change
proper = [(1, 1, 2, "Weapon of Choice", "G", "keep"), (1, 2, 4, "Square One", "G", "date"), (1, 3, 6, "The Inquiry", "G", "date"),
          (2, 1, 9, "Lies", "G", "date"), (2, 2, 12, "Spirit", "N", "date"), (2, 3, 14, "Pandora", "G", "date"), (2, 4, 15, "Insurgency", "G", "date"), (2, 5, 18, "Imperiatrix", "G", "date"),
          (3, 1, 20, "Fractures", "G", "date"), (3, 2, 22, "Warfare", "G", "date"), (3, 3, 23, "Appropriation", "G", "date"), (3, 4, 25, "Mindbomb", "G", "date"), (3, 5, 27, "Panacea", "G", "date"),
          (4, 1, 30, "Reborn", "G", "date"), (4, 2, 31, "Disassembled", "G", "date"), (4, 3, 33, "Annihilation", "G", "date"), (4, 4, 35, "Forever", "G", "date"),
          (5, 1, 37, "Emancipation", "G", "date"), (5, 3, 41, "Arbitration", "G", "date"),
          (6, 1, 43, "Extermination", "G", "date"), (6, 2, 46, "Renaissance", "G", "date"), (6, 3, 47, "Ascension", "G", "date"),
          (8, 1, 3, "Enemy Lines", "G", "date")]
by_series = {}
for s, e, n, t, pl, dt in proper:
    if dt == "date": by_series.setdefault(s, []).append((e, n, t))
for s, items in sorted(by_series.items()):
    for i, (e, n, t) in enumerate(sorted(items)):
        y = round(GALLIFREY_800 + (s - 1 if s < 8 else 7) + (i + 0.5) / len(items), 2)
        why = "Gallifrey series %d: on Gallifrey, dated from the Doctor aged 800 = %.0f (Gallifrey time follows the Doctor's age), one year per series, evenly spaced" % (s, GALLIFREY_800)
        set_date(gb(n), t, GA, y, lab(y, "Gallifrey series %d, from the Doctor aged 800 = %.0f; one year per series" % (s, GALLIFREY_800)),
                 "The Dude ruling 16 Dec 2026 (Gallifrey bearing: Doctor aged 800, Gallifrey time follows the Doctor's age, build guide 3.1)", why)
for s, e, n, t, pl, dt in proper:
    if pl == "G" and ("Unknown location" in beats[gb(n)]["location"] or n == 4):
        # Square One (n == 4) carried London from a mismatched 2010s category; its own wiki infobox names only a planetoid, so the bearing (Gallifrey) is used
        set_loc(gb(n), t, GA, "Gallifrey", 13.15, "The Dude's Gallifrey bearing (the Gallifrey stories are on Gallifrey); wiki infobox Gallifrey / the Capitol / the Matrix / Time Lord Academy" if n != 4 else "The Dude's Gallifrey bearing; the wiki infobox names only an unnamed planetoid and the earlier London came from a 2010s category, so no real contrary place",
                "Gallifrey series: on Gallifrey")
# Weapon of Choice keeps its specific wiki/Theory Timeline date (3653, about 1,300 years outside); other specific-date exceptions are unchanged
report.append((gb(2), "Weapon of Choice", GA, "kept", "3653 (Theory Timeline; wiki 3553)", "unchanged", "specific date more than ten years outside the Gallifrey bearing, kept"))
set_date(gb(1), "Intervention Earth", GA, 2015, "2015 CE (Tardis Wiki category \"Stories set in 2015\"; year only; story-level, scene not checked)",
         "Tardis Wiki single year tag 'Stories set in 2015' (and England); specific date more than ten years outside the Gallifrey bearing, so used (The Dude 16 Dec 2026 20:15)",
         "Intervention Earth: wiki says England 2015, outside the Gallifrey bearing, so the wiki date is used", status="pass 2: fan wiki", conf="pass 2 (fan wiki)")
set_loc(gb(1), "Intervention Earth", GA, "England", 3.5, "Tardis Wiki category 'Stories set in England' (England band middle, vague)", "Intervention Earth: England 2015", status="pass 2: fan wiki", conf="pass 2 (fan wiki)")
set_date(gb(7), "A Blind Eye", GA, 1939, "1939 CE (Tardis Wiki category \"Stories set in 1939\"; year only; story-level, scene not checked)",
         "Tardis Wiki single year tag 'Stories set in 1939' (and Vienna); specific date more than ten years outside the Gallifrey bearing, so used (The Dude 16 Dec 2026 20:15)",
         "A Blind Eye: wiki says Vienna 1939, outside the Gallifrey bearing, so the wiki date is used", status="pass 2: fan wiki", conf="pass 2 (fan wiki)")
set_loc(gb(7), "A Blind Eye", GA, "Vienna", 5.43, "Tardis Wiki category 'Stories set in Vienna' (gazetteer Vienna)", "A Blind Eye: Vienna 1939", status="pass 2: fan wiki", conf="pass 2 (fan wiki)")
for n, t in ((39, "Evolution"), (52, "Resistance"), (51, "Propaganda")): need(gb(n), t)
report.append((gb(39), "Evolution", GA, "kept", "1882.5 England", "unchanged", "specific date and place more than ten years outside, kept"))
report.append((gb(52), "Resistance", GA, "kept", "1944 Vichy France", "unchanged", "specific date more than ten years outside, kept"))
report.append((gb(51), "Propaganda", GA, "kept", "2020s Eastern Europe", "unchanged", "wiki decade and place more than ten years outside, kept"))

# Time War and War Room volumes (wiki category 'Stories set in the Last Great Time War'): The Dude's Time War ruling, 3363 to 4063
tw_war = [5, 8, 10, 11, 13, 16, 17, 19, 21, 24, 26, 28, 29, 32, 34, 36, 38, 40, 42, 44, 45, 48, 49, 50, 53, 54]
titles = {5: "Celestial Intervention", 8: "Soldier Obscura", 10: "The Devil You Know", 11: "Desperate Measures", 13: "Havoc", 16: "Partisans", 17: "Collateral", 19: "Assassins",
          21: "Hostiles", 24: "Nevernor", 26: "Mother Tongue", 28: "Unity", 29: "Deception", 32: "Dissolution", 34: "Beyond", 36: "Homecoming", 38: "The Last Days of Freme",
          40: "The Passenger", 42: "Collateral Victim", 44: "The First Days of Phaidon", 45: "Collaborators", 48: "Remnants", 49: "Transference", 50: "Ambition's Debt", 53: "Hope", 54: "Eye For an Eye"}
for k, n in enumerate(tw_war):
    y = round(3363 + 700 * (k + 0.5) / len(tw_war), 2)
    why = "Gallifrey: Time War and War Room volumes (wiki category 'Stories set in the Last Great Time War'): The Dude's Time War ruling, 3363 to 4063, evenly spaced in series order"
    set_date(gb(n), titles[n], GA, y, lab(y, "Gallifrey Time War / War Room volume, evenly spaced between 3363 and 4063 in series order"),
             "The Dude ruling 16 Dec 2026 (Time War runs 3363 to 4063); Gallifrey Time War and War Room volumes are tagged 'Stories set in the Last Great Time War' on the wiki", why)
for n in (5, 16, 17, 29, 38, 50):
    if "Unknown location" in beats[gb(n)]["location"]:
        set_loc(gb(n), titles[n], GA, "Gallifrey", 13.15, "The Dude's Gallifrey bearing; wiki infobox Gallifrey / the Capitol" if n not in (16, 17) else "The Dude's Gallifrey bearing; wiki infobox unreadable, no contrary place",
                "Gallifrey Time War volume: on Gallifrey")

# ---- write ----------------------------------------------------------------------------------
assert len({(r[0], r[1]) for r in rows}) == len(rows), "a beat/field was written twice"
raw = open(CORR, "rb").read()
lines = raw.split(b"\r\n")
while lines and (not lines[-1] or TAG.encode() in lines[-1]): lines.pop()
base = b"\r\n".join(lines) + b"\r\n"
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\r\n")
for r in rows: w.writerow(r)
open(CORR, "wb").write(base + buf.getvalue().encode("utf-8"))
with open(D + "spinoff_placement_v1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["beat id", "title", "series", "change", "old", "new", "rule or reason"])
    for r in report: w.writerow(r)
print("correction rows written:", len(rows), "| beats touched:", len({r[0] for r in rows}), "| report lines:", len(report))
