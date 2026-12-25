#!/usr/bin/env python3
"""Sonic Sweep batch 5 (The Dude, 22 Dec 2026). Method and rules: docs/research/unrated_batch5_twelfth_v1.py; plan: docs/unrated_confidence_plan_v1.md.
Checks: every decision is on file and matches the data; only rating and review-note fields were corrected (stored dates, places, IDs untouched); skipped fields stay unknown with a reason;
flagged disagreements are none; nothing is above medium; the rules behave as written; the number of unknown ratings may never rise (ratchet)."""
import csv, glob, importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("pilot", os.path.join(ROOT, "docs", "research", "unrated_batch5_twelfth_v1.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if not f.endswith("manifest.json"):
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
dec = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "unrated_batch5_twelfth_decisions_v1.csv"), encoding="utf-8")))
check("the decisions file lists each beat and field once", len({(r["beat id"], r["field"]) for r in dec}) == len(dec) and len(dec) > 150, len(dec))
KEY = {"date": "dateRating", "place": "placeRating"}
# Supersession (Chas, rounds 476 and 481): a decision is superseded for a field only by a genuinely later row: a non-pilot correction row on that rating field that stands after the pilot's own row for it in the append-only corrections file. Earlier non-pilot rows never supersede.
def superseded_set(rows):
    """rows: correction rows in file order; returns {(beat id, rating field)} that a later non-pilot row changed after the pilot row."""
    pilot_at = {}
    for i, r in enumerate(rows):
        if len(r) > 3 and r[1] in ("v2.dateRating", "v2.placeRating") and r[3].startswith("Unrated review batch 5, Twelfth Doctor"): pilot_at[(r[0], r[1])] = i
    return {(r[0], r[1]) for i, r in enumerate(rows) if len(r) > 3 and (r[0], r[1]) in pilot_at and i > pilot_at[(r[0], r[1])] and not r[3].startswith("Unrated review batch 5, Twelfth Doctor")}
CORR = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig"))]
SUPERSEDED = superseded_set(CORR)
# Skipped fields have no row of their own (Chas, round 487): they are superseded by any later non-batch row on that rating field after the batch's last row.
def superseded_skipped(rows):
    last = max((i for i, r in enumerate(rows) if len(r) > 3 and r[3].startswith("Unrated review batch 5, Twelfth Doctor")), default=-1)
    return {(r[0], r[1]) for i, r in enumerate(rows) if len(r) > 3 and i > last and r[1] in ("v2.dateRating", "v2.placeRating") and not r[3].startswith("Unrated review batch 5, Twelfth Doctor")}
SUPERSEDED_SKIPPED = superseded_skipped(CORR)
def later(r): return (r["beat id"], "v2." + KEY[r["field"]]) in (SUPERSEDED if r["rating"] else SUPERSEDED_SKIPPED)
# Retired beats (Chas): a decision for a beat that was later retired keeps its historical assertions; only the live-data comparison is skipped, and only if the registry says the beat is retired (never a silent disappearance).
RETIRED = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
def gone(r): return r["beat id"] not in B
check("every decision for a beat no longer in the data is for a beat the registry shows as retired", all(r["beat id"] in RETIRED for r in dec if gone(r)), [r["beat id"] for r in dec if gone(r) and r["beat id"] not in RETIRED][:5])
def live(r): return not later(r) and not gone(r)
rated = [r for r in dec if r["rating"]]; skipped = [r for r in dec if not r["rating"]]
bad = [(r["beat id"], r["field"]) for r in rated if live(r) and (B[r["beat id"]]["v2"].get(KEY[r["field"]]) != r["rating"] or B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Basis"))]
check("each rated decision is in the data as an explicit rating (no migration note), unless a later correction superseded it", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in rated if live(r) and not (P.LOOKED in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review")) and r["source family"] in B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review"))]
check("each rated decision carries a review note naming the source and the date looked at", not bad, bad[:5])
bad = [(r["beat id"], r["field"]) for r in skipped if live(r) and B[r["beat id"]]["v2"].get(KEY[r["field"]]) != "unknown" or not r["flag"] or not r["finding"]]
check("each skipped field is still unknown and says why", not bad, bad[:5])
check("nothing is rated above medium from one source family; a high needs The Dude's own information", all(r["rating"] in ("medium", "low", "none") or (r["rating"] == "high" and "The Dude" in r["finding"]) for r in rated))
fl = [r for r in dec if r["flag"] == "wiki disagrees"]
check("flagged disagreements are rated none and are date findings", all(r["rating"] == "none" and r["field"] == "date" for r in fl), len(fl))
# only rating fields and their notes were corrected for these beats
reasons = [r for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")) if len(r) > 3 and r[3].startswith("Unrated review batch 5, Twelfth Doctor")]
check("a hand reading of The Dude's is credited to The Dude, not to wiki metadata", all(r["source family"].startswith("The Dude") for r in rated if r["finding"].startswith("hand reading: The Dude")) and all((live(r) and "The Dude" in str(B[r["beat id"]]["v2"].get(KEY[r["field"]] + "Review"))) or not live(r) for r in rated if r["finding"].startswith("hand reading: The Dude")))
check("the pilot's correction rows touch only the four rating and review fields", {r[1] for r in reasons} == {"v2.dateRating", "v2.dateRatingReview", "v2.placeRating", "v2.placeRatingReview"}, sorted({r[1] for r in reasons}))
check("one rating row and one note row per rated decision", len(reasons) == 2 * len(rated), (len(reasons), len(rated)))
# rerun: nothing new to apply
again = P.run()
check("rerunning the method on the data finds nothing more to rate", all(not r[5] for r in again), [r[0] for r in again if r[5]][:5])
check("every skipped decision still open in the data is still open in the rerun (later batches may rate others)", {(r["beat id"], r["field"]) for r in skipped if live(r)} <= {(r[0], r[3]) for r in again})
check("second pass: every hand reading is a rated decision, and says so", all(any(r['beat id'] == k[0] and r['field'] == k[1] and r['rating'] == v[0] and r['finding'].startswith('hand reading') for r in dec) for k, v in P.HAND.items()))
check("second pass: hand readings never exceed medium and only the listed words are used", all(v[0] in ('medium', 'low', 'none') or (v[0] == 'high' and 'The Dude' in v[1]) for v in P.HAND.values()))
# the rules
def ev(years="", ranges="", cen="", places="", note="Somewhere", page="Page (TV story)", src="Tardis Wiki (local dump)"):
    return [{"story": "S", "medium": "TV", "source": src, "page": page, "setting note": note, "years stated": years, "year ranges stated": ranges, "century ranges stated": cen, "places stated": places}]
def bt(year, loc, label=""): return {"id": "X", "year": year, "location": loc, "title": "S", "yearLabel": label, "v2": {}}
check("date: a stated year written in the stored label is medium, a match to the plotting year only is low", P.decide_date(bt(1813.45, "x", "1813 CE"), ev("1813"))[0] == "medium" and P.decide_date(bt(1813.45, "x", "early 19th century"), ev("1813"))[0] == "low")
check("date: inside a stated range or decade is low", P.decide_date(bt(2007.7, "x", "2007 CE"), ev(ranges="2000-2009"))[0] == "low" and P.decide_date(bt(2035.0, "x", "2035 CE"), ev("2024", "2024-2080"))[0] == "low")
check("date: within 1% counts only when the source gives the date as approximate", P.decide_date(bt(501950.0, "x"), ev("500000"))[0] != "low" and P.decide_date(bt(501950.0, "x", "501,950 CE"), dict(ev("500000")[0], **{"years approximate": "1"}) and [dict(ev("500000")[0], **{"years approximate": "1"})])[0] == "low")
check("date: a BCE label is compared as a negative year; a relative label gives no false conflict; a century label gives a range; 'about 5 Billion' is a written year", P.decide_date(bt(-2500.0, "x", "2500 BCE"), ev("-2500"))[0] == "medium" and P.decide_date(bt(-2500.0, "x", "2500 BCE"), ev("2009"))[0] == "none" and P.decide_date(bt(-1e10, "x", "Dark Times (relative)"), ev("2009"))[0] is None and P.decide_date(bt(5250.0, "x", "53rd century"), ev("5250"))[0] == "low" and P.decide_date(bt(5e9, "x", "~5 Billion CE"), ev("5000000000"))[0] == "medium")
# Chas, 23 Dec 2026 (advisory backlog, done): a floor, issue or part number written in the label is not a year
r = P.decide_date(bt(5210.0, "x", "Far Future (Floor 507 Solar Farm)"), ev("507")); check("date: a floor number in the label ('Floor 507') is not a year, so a page stating 507 gives no medium rating", r[0] is None, r[:1])
r = P.decide_date(bt(2025.0, "x", "Issue 1813 (2025 CE)"), ev("1813")); check("date: an issue number in the label is not a year", r[0] != "medium", r[:1])
r = P.decide_date(bt(1813.45, "x", "1813 CE"), ev("1813")); check("date: a real year in the label is still medium (the floor/issue exclusion does not remove years)", r[0] == "medium", r[:1])
r = P.decide_date(bt(2025.35, "x"), ev("2019")); check("date: a different stated year is none and flagged", r[0] == "none" and r[3] == "wiki disagrees")
r = P.decide_date(bt(2025.35, "x"), ev("1966;2323")); check("date: a page with several other years is left unknown (multi-setting), never none", r[0] is None and r[3] == "skipped: multi-setting page")
r = P.decide_date(bt(3850, "x"), ev()); check("date: a page with no year is none and not flagged", r[0] == "none" and r[3] == "")
check("place: a specific word is medium, a region word only is low", P.decide_place(bt(1, "England — Bath (1813)"), ev(note="Pemberton manor; Bath", places="Bath"))[0] == "medium" and P.decide_place(bt(1, "Greater London — UNIT Headquarters"), ev(note="UNIT HQ, City of London", places="London"))[0] == "low")
check("place: a page with an empty setting field is skipped (nothing was really looked up); a place we cannot match is skipped, never none", P.decide_place(bt(1, "Earth — x"), ev(note="", places=""))[0] is None and P.decide_place(bt(1, "Earth — Ruby Road"), ev(note="Torcaldi", places="Torcaldi"))[0] is None)
# regression examples for supersession
P1 = "Unrated review batch 5, Twelfth Doctor (The Dude, 22 Dec 2026): x"
ex = [["a", "v2.placeRating", '"high"', "earlier non-pilot row"], ["a", "v2.placeRating", '"medium"', P1], ["a", "v2.dateRating", '"low"', P1], ["b", "v2.placeRating", '"low"', P1], ["b", "v2.placeRating", '"high"', "later batch"], ["a", "v2.dateRatingReview", '"n"', "later batch"]]
check("supersession example: only a non-pilot row after the pilot row supersedes; earlier rows and review-note rows do not", superseded_set(ex) == {("b", "v2.placeRating")}, superseded_set(ex))
ex2 = ex + [["c", "v2.dateRating", '"medium"', "a later batch"], ["a", "v2.placeRating", '"none"', "even later"]]
check("supersession example: a skipped field (no row of its own) is superseded only by a non-batch row after the batch's last row", superseded_skipped(ex2) == {("b", "v2.placeRating"), ("c", "v2.dateRating"), ("a", "v2.placeRating")}, superseded_skipped(ex2))
# ratchet with separate accounting (Chas, round 481): cap = baseline - unknowns of beats retired since + unknowns of explicitly approved new or restored beats, so dropping a beat never frees room to un-rate another
BASE = {"date": 1518, "place": 1970}   # provenance rating (The Dude, 23 Dec 2026, 17:58): 15 dates and 14 places from original JSON beats rated low, so 1518 dates and 1970 places unknown. Before that: owner ruling (The Dude, 23 Dec 2026, 17:14): 1 more distant-future beats (Cyber and Trenzalore settings count as human) entered as ranges and rated low, so 1533 dates unknown. Before that: owner ruling (The Dude, 23 Dec 2026, 16:59): 7 far/distant-future beats entered as ranges from the vague-period table and rated low, so 1534 dates unknown. Before that: band pass (The Dude, 23 Dec 2026): nine generic or band places rated low, so 1,984 (1,993 less nine); pass 3 (23 Dec 2026): 1,541 because the two-wiki audit withdrew one date rating (The Doctor Falls BT floor-number false positive); rolling baseline recomputed on the integration base 23 Dec 2026 (main with batches 2 and 3 and the catalogue PRs) after the second pass on this batch: 1,540 unknown dates and 1,986 unknown places in the data; the place figure is 1,986 plus the seven places PR 157 retires, because the cap subtracts the seven ratchet adjustments (retired beats, none of them in this batch)
ADJ = os.path.join(ROOT, "docs", "research", "ratchet_adjustments_v1.csv")
adj = list(csv.DictReader(open(ADJ, encoding="utf-8-sig"))) if os.path.exists(ADJ) else []
def cap(adjustments, field): return BASE[field] + sum(int(a[field + " unknown"]) * (1 if a["kind"] == "added" else -1) for a in adjustments)
check("ratchet example: a retirement lowers the cap and an approved addition raises it", cap([{"kind": "retired", "date unknown": "1", "place unknown": "0"}, {"kind": "added", "date unknown": "2", "place unknown": "1"}], "date") == BASE["date"] + 1 and cap([{"kind": "retired", "date unknown": "1", "place unknown": "0"}, {"kind": "added", "date unknown": "2", "place unknown": "1"}], "place") == BASE["place"] + 1)
check("each ratchet adjustment says who approved it", all(a["kind"] in ("added", "retired") and a["approval"].strip() for a in adj), len(adj))
REG = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
LEG = {r["legacy beat id"]: r for r in REG.values()}
def adj_problems(adjustments, beats):
    """Adjustment validation (Chas, round 487): one adjustment per beat and kind, canonical registry ids, unknown counts 0 or 1 (a beat has one date and one place), a retired beat must be retired in the registry, an added beat must exist in the data."""
    bad, seen = [], set()
    for a in adjustments:
        rid = a["beat id"].strip(); row = REG.get(rid) or LEG.get(rid)
        if not row: bad.append((rid, "not a registry id")); continue
        if (row["beat id"], a["kind"]) in seen: bad.append((rid, "adjusted twice")); continue
        seen.add((row["beat id"], a["kind"]))
        if a["date unknown"] not in ("0", "1") or a["place unknown"] not in ("0", "1"): bad.append((rid, "unknown counts must be 0 or 1")); continue
        if a["kind"] == "retired" and not row["status"].startswith("retired"): bad.append((rid, "not retired in the registry"))
        if a["kind"] == "added" and row["legacy beat id"] not in beats: bad.append((rid, "not in the data"))
    return bad
check("ratchet adjustments pass validation (registry ids, once per beat and kind, counts 0 or 1, status matches)", not adj_problems(adj, B), adj_problems(adj, B)[:5])
_rg = next(iter(REG.values())); _ex = {"kind": "retired", "beat id": _rg["beat id"], "date unknown": "1", "place unknown": "0", "approval": "x"}
check("adjustment validation example: a made-up id, a double adjustment, a count of 2 and a wrong status are all caught", len(adj_problems([dict(_ex, **{"beat id": "BT-999999"})], B)) == 1 and len(adj_problems([_ex, _ex], B)) >= 1 and len(adj_problems([dict(_ex, **{"date unknown": "2"})], B)) >= 1 and len(adj_problems([dict(_ex, **{"kind": "added"})], {})) >= 1)
ud = sum(1 for b in B.values() if b["v2"].get("dateRating") == "unknown"); up = sum(1 for b in B.values() if b["v2"].get("placeRating") == "unknown")
check(f"ratchet: unknown ratings stay within the cap (baseline on this branch {BASE['date']:,} dates and {BASE['place']:,} places, derived from BASE; main carries more until this batch merges; plus separately listed adjustments)", ud <= cap(adj, "date") and up <= cap(adj, "place"), (ud, up, cap(adj, "date"), cap(adj, "place")))
# band pass (The Dude, 23 Dec 2026): every rated row is low, band level, and on file; unrated rows are still unknown
import csv as _csv
_bp = list(_csv.DictReader(open(os.path.join(ROOT, "docs", "research", "unrated_batch5_band_pass_decisions_v1.csv"), encoding="utf-8")))
_bad = [r["legacy beat id"] for r in _bp if not str(B[r["legacy beat id"]]["v2"].get("locationSource")).startswith("Written places (The Dude, 24 Dec") and ((r["rating (blank = left unknown)"] and (r["rating (blank = left unknown)"] != "low" or B[r["legacy beat id"]]["v2"].get("placeRating") != "low")) or (not r["rating (blank = left unknown)"] and B[r["legacy beat id"]]["v2"].get("placeRating") not in ("unknown", "low")))]
check("band pass: 9 places rated low (band level, no new field), 6 left unknown with a reason, all matching the data", len(_bp) == 15 and sum(1 for r in _bp if r["rating (blank = left unknown)"]) == 9 and not _bad and all(r["finding"] for r in _bp), _bad[:5])
# Chas, round 491 (PR 145): source ranges are compared with the label's own interval, never the plotting year; signed ranges and BCE billions parse; unnamed-vs-unnamed is not evidence; step attribution is asserted
r = P.decide_date(bt(1972.0, "x", "Ancient Atlantis"), ev("-1500", "1970-1979")); check("date: a relative label never takes low from a source range that merely contains the plotting year (Time Monster Atlantis case)", r[0] is None, r[0])
check("date: a decade range that overlaps a written label decade is low", P.decide_date(bt(1975.0, "x", "the 1970s"), ev(ranges="1970-1979"))[0] == "low")
check("spans: signed endpoints parse", P.spans("-2600--2500;1970-1979;-1500-100") == [(-2600, -2500), (1970, 1979), (-1500, 100)], P.spans("-2600--2500;1970-1979;-1500-100"))
check("date: a BCE billion label is a negative year", P.decide_date(bt(-5e9, "x", "5 Billion BCE"), ev("-5000000000"))[0] == "medium")
bad = [k for k in P.HAND if "unnamed" in str(P.HAND[k][1]).split("our wording is")[0] and "unnamed" in str(P.HAND[k][1]).split("our wording is")[-1]] if True else []
check("hand readings: no 'unnamed planet vs unnamed world' reading counts as evidence (Fugitives from Chance, Speed of Flight)", not bad, bad)
ALLOWED = {"sweep", "triage 1 (wikis)", "triage 2 (wider sources)", "Chas (sourced)", "The Dude"}
rated = [r for r in dec if r["rating"]]
check("step: every rated decision records a known step", all(r.get("step") in ALLOWED for r in rated) and len(rated) > 100, [r["beat id"] for r in rated if r.get("step") not in ALLOWED][:5])
check("step: Chas-sourced and hand-reading rows carry the matching step and source", all((r["step"] == "Chas (sourced)") == r["source family"].startswith("Chas") for r in rated) and all(r["step"] != "sweep" for r in rated if r["finding"].startswith("hand reading")), "")
# Chas, round 492 (PR 145): the approximate branch compares label years, never the plotting year or a relative label; a summary-only conflict stays unknown
check("date: the approximate-year branch never uses the plotting year for a relative label", P.decide_date(bt(501950.0, "x", "Ancient era"), dict(ev("500000")[0], **{"years approximate": "1"}) and [dict(ev("500000")[0], **{"years approximate": "1"})])[0] is None)
check("date: a page-summary-only conflict is left unknown, not none", P.decide_date(bt(2025.35, "x", "2025 CE"), [dict(ev("2019")[0], **{"source": "Tardis Wiki (local dump), page summary"})])[0] is None)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
