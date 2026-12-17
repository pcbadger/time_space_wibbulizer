#!/usr/bin/env python3
"""Broad-class review for weak or default-placed beats (read-only report; writes no data files).

Order (The Dude, 16 Dec 2026): setting (earth / space / outside) -> species (space only) -> era (earth, and alien space).
Outside space/time needs neither species nor era. Human-in-space is future. Present = 1960-2030.
Run from the repo root:  python3 -I scripts/broad_class_v1.py
Writes docs/eyespider_combined_list/broad_class_review_v1.csv and broad_class_summary_v1.md
"""
import csv, glob, json, re, collections, os
ROOT = os.getcwd()
OUT = os.path.join(ROOT, "docs/eyespider_combined_list")

# ---- evidence tables -------------------------------------------------------------------------
# Characters who stay on present-day Earth (cast clue). Not anchors: travellers (Jack Harkness, Sarah Jane, K9).
STAY_PUT = [
    "Liz Shaw", "Sergeant Benton", "Mike Yates", "Kate Stewart", "Osgood", "Colonel Mace", "Harriet Jones",
    "Jackie Tyler", "Wilfred Mott", "Sylvia Noble", "Geoff Noble", "Rose Noble", "Francine Jones", "Clive Jones",
    "Tish Jones", "Leo Jones", "Tabetha Pond", "Augustus Pond", "Brian Williams", "Dave Oswald", "Ellie Oswald",
    "Danny Pink", "Carla Sunday",
    # spin-off casts (present-day Earth series)
    "Luke Smith", "Maria Jackson", "Clyde Langer", "Rani Chandra", "Sky Smith", "Mr Smith",
    "Gwen Cooper", "Rhys Williams", "Ianto Jones", "Owen Harper", "Toshiko Sato", "Andy Davidson",
    "Rex Matheson", "Esther Drummond", "April MacLean", "Charlie Smith", "Ram Singh", "Tanya Adebayo", "Miss Quill",
]
# Weaker hint only (he also time-travels): reported, not used as a rule.
HINT_ONLY = ["Brigadier Lethbridge-Stewart"]
# Series blankets, matched on the beat's era/series string. (setting, species, era, note)
SERIES = [
    (r"Jago ?& ?Litefoot|Paternoster", ("earth", "", "past", "Victorian London series")),
    (r"Churchill Years", ("earth", "", "past", "WW2 London series")),
    (r"Gallifrey|Time War", ("space", "alien", "", "Gallifrey / Time War series; era from data if any")),
    (r"Sarah Jane Adventures|\bSJA\b|Torchwood|Class\b", ("earth", "", "present", "present-day Earth spin-off series")),
]
EXCEPT_ERA = re.compile(r"Torchwood.*(1899|Victorian)|The Victorian Age", re.I)
OUTSIDE = re.compile(r"\b(tardis interior|inside the tardis|time vortex|the vortex|land of fiction|matrix|dream|mindscape|the void|limbo|"
                     r"pocket universe|afterlife|nowhere|outside (space|time)|between universes)\b", re.I)
EARTH_PLACE = re.compile(r"\b(london|england|earth|britain|uk|wales|scotland|ireland|paris|france|new york|america|usa|cardiff|oxford|cornwall|atlantic)\b", re.I)
EARTH_WORDS = re.compile(r"\b(london|england|earth|britain|uk|wales|scotland|ireland|paris|france|new york|america|usa|cardiff|oxford|"
                         r"cornwall|city|village|town|island|island|sea|ocean|desert|mountain|forest|school|hospital|castle|abbey)\b", re.I)
SPACE_WORDS = re.compile(r"\b(planet|alien|world|spacecraft|space station|starship|asteroid|moon|mars|orbit|solar system|colony|galaxy|"
                         r"nebula|black hole|star system|space)\b", re.I)
HUMAN_SPACE = re.compile(r"\b(human|humans|earth colony)\b", re.I)
NEAR_EARTH = re.compile(r"\b(mars|moon|lunar|earth orbit|orbit|space station|outer solar system|solar system)\b", re.I)
ALIEN_SPACE = re.compile(r"\b(alien|unnamed (alien )?(planet|world)|jungle world|forest planet)\b", re.I)

def beats():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data/*.json"))):
        if f.endswith("manifest.json"): continue
        d = json.load(open(f)); out += d["beats"] if isinstance(d, dict) else d
    return out

def planet_types():
    t = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "docs/planets_visited_high_confidence_v5.csv"))):
        t.setdefault(r["Planet"].strip().lower(), r["Type"].strip().lower())
    return t

def era_of(y): return "past" if y < 1960 else ("present" if y <= 2030 else "future")

# One interval rule for every period expression, whichever source it comes from (beat label, story text, wiki category).
# A period gives a year only if its whole span lies in one era; otherwise it is held open (Chas, PR 72 round 237).
BC_AFTER = r"(?!\s*(?:BCE?|B\.C\.E?)(?![A-Za-z]))"   # a year or period followed by BC or BCE (any case) is not an AD date
def century_span(c): return (c - 1) * 100 + 1, c * 100
def decade_span(d): return d, d + 9
def period_mid(lo, hi):
    """Midpoint of lo..hi if the whole span is in one era (1960 and 2030 are the boundaries), else None (held open)."""
    return None if era_of(lo) != era_of(hi) else (lo + hi) / 2

def year_evidence(b):
    v = b["v2"]; yl = b.get("yearLabel") or ""
    if v.get("dateStatus") in ("interpolated", "inferred", "placeholder"): return None
    if re.search(r"inferred, not a story|INTERPOLATED|placeholder|not verified", yl): return None  # unverified matches are leads, not evidence
    m = re.match(r"the (\d{1,2})(?:st|nd|rd|th) century" + BC_AFTER, yl, re.I)
    if m: return period_mid(*century_span(int(m.group(1))))   # a century is a period: held open if it crosses 1960 or 2030
    m = re.match(r"the (\d{3,4})s\b" + BC_AFTER, yl, re.I)
    if m: return period_mid(*decade_span(int(m.group(1))))
    y = b.get("year")
    return y if isinstance(y, (int, float)) and abs(y) < 10 ** 6 else None

def classify(b, ptypes):
    v = b["v2"]; loc = b.get("location") or ""; locq = "" if v.get("unknownLocationProxy") else loc
    m = re.search(r'infobox setting: "([^"]+)"', b.get("yearLabel") or "")
    if m and not locq:
        locq = re.sub(r"[,\s]*\d[\d\s\w-]*$", "", m.group(1)).strip() or m.group(1); r_src = "wiki infobox setting"
    else: r_src = "location text"
    cast = " ; ".join(filter(None, [b.get("friends"), b.get("companions")]))
    series = (b.get("era") or "")
    r = dict(setting="unknown", setting_rule="", species="", species_rule="", era="", era_rule="", conf="", anchors="", notes="")
    anchors = [n for n in STAY_PUT if n.lower() in cast.lower()]
    r["anchors"] = "; ".join(anchors)
    if any(n.lower() in cast.lower() for n in HINT_ONLY): r["notes"] = (r["notes"] + " HINT: Brigadier in cast (no vote)").strip()
    sblank = None
    for pat, val in SERIES:
        if re.search(pat, series, re.I) or (pat.startswith("Gallifrey") and v.get("masterGroup") == "Gallifrey"):
            sblank = val; break
    # master-list groups are looser than series: Torchwood is a safe blanket, UNIT is low confidence,
    # Sarah Jane Smith is NOT used (she and K9 travel).
    grp_low = False
    if v.get("masterGroup") == "Torchwood" and not sblank: sblank = ("earth", "", "present", "Torchwood group")
    elif v.get("masterGroup") == "UNIT" and not sblank: sblank = ("earth", "", "present", "UNIT group (low)"); grp_low = True
    # 0. group rules from The Dude (16 Dec 2026)
    if (v.get("masterGroup") or "").startswith("Memory Tardis"):
        r.update(setting="outside", setting_rule="group: Memory Tardis is outside space and time (ruling)", conf="high"); return r
    if "Cushing" in (v.get("masterGroup") or ""):
        r.update(setting="deferred", setting_rule="Cinematic Doctor (Peter Cushing) has a special placement rule, to be agreed with the variants", conf=""); return r
    # 1. setting
    if OUTSIDE.search(locq): r.update(setting="outside", setting_rule=r_src); r["conf"] = "medium"
    elif sblank: r.update(setting=sblank[0], setting_rule="series: " + sblank[3]); r["conf"] = "low" if grp_low else "medium"
    elif locq and (ptypes.get(locq.split("—")[0].strip().lower()) is not None): r.update(setting="space", setting_rule=r_src + " + planet table"); r["conf"] = "high"
    elif locq and locq.lower() == "outer solar system":
        r["notes"] = "LEAD: space (band label 'Outer solar system' only; no independent placement), setting left unknown"; return r
    elif locq and SPACE_WORDS.search(locq) and EARTH_PLACE.search(locq):
        r["notes"] = "LEAD: both an Earth place and an off-world word in the location; left unknown pending scene evidence"; return r
    elif locq and SPACE_WORDS.search(locq): r.update(setting="space", setting_rule=r_src + " (off-world words; scenery words ignored)"); r["conf"] = "medium"; r["notes"] = ("NEAR-EARTH: orbit, review" if re.search(r"orbit", locq, re.I) else "")
    elif locq and EARTH_WORDS.search(locq): r.update(setting="earth", setting_rule=r_src + " (words)"); r["conf"] = "medium"
    elif anchors: r.update(setting="earth", setting_rule="stay-put cast: " + anchors[0]); r["conf"] = "medium"
    if r["setting"] == "unknown":
        y0 = year_evidence(b)
        if y0 is not None and y0 < 1960: r.update(setting="earth", setting_rule="probable: dated before 1960, no humans in space then", conf="low")
    if r["setting"] != "unknown" and anchors and r["setting"] == "space":
        r["notes"] = "CONFLICT: stay-put cast but location says space (location kept)"
    if r["setting"] == "unknown": return r
    if r["setting"] == "outside": return r  # no species, no era
    # 2. species (space only)
    if r["setting"] == "space":
        key = locq.split("—")[0].strip().lower(); pt = ptypes.get(key)
        if pt in ("human", "alien"): r.update(species=pt, species_rule="planet table")
        elif sblank and sblank[1]: r.update(species=sblank[1], species_rule="series")
        elif ALIEN_SPACE.search(locq): r.update(species="alien", species_rule="location words")
        elif HUMAN_SPACE.search(locq): r.update(species="human", species_rule="location words")
        else: r.update(species="unknown")
    # 3. era
    if r["setting"] == "space" and r["species"] == "human":
        r.update(era="future", era_rule="human in space is future")
        if NEAR_EARTH.search(locq): r["notes"] = (r["notes"] + " NEAR-EARTH: may be present day").strip()
    elif r["setting"] in ("earth",) or (r["setting"] == "space" and r["species"] == "alien"):
        y = year_evidence(b)
        if y is not None:
            r.update(era=era_of(y), era_rule="existing dated evidence (%s)" % b.get("yearLabel", "")[:30])
            if sblank and sblank[2] and sblank[2] != r["era"]: r["notes"] = (r["notes"] + " CONFLICT: series blanket says %s, dated evidence says %s (evidence kept)" % (sblank[2], r["era"])).strip()
        elif r["setting"] == "earth" and sblank and sblank[2]:
            e = "past" if EXCEPT_ERA.search(series + " " + (b.get("title") or "")) else sblank[2]
            r.update(era=e, era_rule="series: " + sblank[3])
            y1 = year_evidence(b)
            if y1 is not None and era_of(y1) != e: r["notes"] = (r["notes"] + " CONFLICT: series blanket says %s but dated evidence says %s" % (e, era_of(y1))).strip()
        elif r["setting"] == "earth" and anchors: r.update(era="present", era_rule="stay-put cast: " + anchors[0])
        else: r.update(era="unknown")
    return r

def main():
    pt = planet_types(); allb = beats()
    weak = [b for b in allb if (b["v2"].get("placement") == "default" or b["v2"].get("unknownLocationProxy")) and not b["v2"].get("parked")]  # parked beats are not revisited
    rows = []
    for b in weak:
        c = classify(b, pt)
        rows.append([b["id"], b["v2"].get("masterGroup"), b["title"], b.get("location"), c["setting"], c["setting_rule"], c["species"],
                     c["species_rule"], c["era"], c["era_rule"], c["conf"], c["anchors"], c["notes"]])
    hdr = ["beat id", "group", "title", "existing location", "setting", "setting rule", "species", "species rule", "era", "era rule",
           "confidence", "stay-put cast", "notes"]
    with open(os.path.join(OUT, "broad_class_review_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    n = len(rows); C = collections.Counter
    st = C(r[4] for r in rows); sp = C((r[4], r[6]) for r in rows if r[4] == "space"); er = C((r[4], r[6], r[8]) for r in rows)
    resolved = sum(1 for r in rows if r[4] == "outside" or (r[4] == "earth" and r[8] in ("past", "present", "future"))
                   or (r[4] == "space" and r[6] == "human" and r[8] == "future") or (r[4] == "space" and r[6] == "alien" and r[8] in ("past", "present", "future")))
    L = ["# Broad-class review v1 (read-only)", "", "Population: %d weak or default-placed beats (of %d)." % (n, len(allb)), "",
         "Fully resolved to a broad class: %d (%.0f%%)." % (resolved, 100.0 * resolved / n), "", "## Setting", ""]
    L += ["* %s: %d" % (k, v) for k, v in st.most_common()]
    L += ["", "## Space beats by species", ""] + ["* %s: %d" % (k[1] or "not yet", v) for k, v in sp.most_common()]
    L += ["", "## Era by setting and species", ""] + ["* %s / %s / %s: %d" % (k[0], k[1] or "-", k[2] or "-", v) for k, v in sorted(er.items(), key=lambda kv: -kv[1])]
    L += ["", "## Still open", "",
          "* unknown setting: %d" % st["unknown"],
          "* earth with era unknown: %d" % er[("earth", "", "unknown")],
          "* space with species unknown: %d" % sp[("space", "")] if False else "* space with species unknown: %d" % sum(v for k, v in er.items() if k[0] == "space" and k[1] == "unknown"),
          "* alien space with era unknown: %d" % er[("space", "alien", "unknown")],
          "* conflicts / near-Earth flags: %d" % sum(1 for r in rows if r[12])]
    open(os.path.join(OUT, "broad_class_summary_v1.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
