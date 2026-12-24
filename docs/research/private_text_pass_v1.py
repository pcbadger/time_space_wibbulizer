"""Private-library pass over every beat whose date or place was still none or unknown (The Dude, 24 Dec 2026 07:50: "check all the private texts including wiki dumps, scripts, OCR, etc").
Sources read for each story: the full Tardis Wiki dump page (plot and reference sections, not only the infobox), sentences on other wiki pages that cite the story, the story's own private text
(novels, novelisations, anthologies, audio transcripts, subtitles, comic OCR) and the AHistory OCR. No source text is in the repo: private_text_pass_decisions_v1.csv holds facts and short findings only.
Rules: a placeholder is replaced (owner ruling 23 Dec 2026 19:47); a real stored value is never changed (it is supported, or listed as a question); a year only mentioned is not a setting;
present-day Earth with no stated year takes the release year plus or minus one (The Dude, 24 Dec 2026 07:58 and 08:09: present-day EARTH only; withdrawn where the beat is stored on a named other world or is not plainly on Earth), except Third Doctor UNIT-era stories, which take UNIT dating, 1970 to 1975 (build guide 7.3);
an unfamiliar world is never assumed alien: a named place whose class is not shown is a question. Low unless the story's own text states it (medium).
Run once from the repo root after a build; it appends to beat_corrections_v1.csv and the evidence ledger."""
import csv, glob, hashlib, json, statistics, collections
D = "docs/eyespider_combined_list/beat_corrections_v1.csv"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Private text pass (24 Dec 2026)"
WEAK = {"year-placeholder", "year-inferred", "year-interpolated"}
B = {}
for f in glob.glob("data/*.json"):
    if "manifest" not in f:
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
known = collections.defaultdict(list)
for b in B.values():
    if b.get("y") is not None: known[(b.get("location") or "").strip().lower()].append(b["y"])
def coord(place, band):
    k = [y for y in known.get(place.strip().lower(), []) if band < 0 or int(y // 1) == band]
    if k: return round(statistics.median(k), 3)
    h = int(hashlib.sha1(place.encode()).hexdigest(), 16) % 80 / 100
    if band == -3: return -2.1 if "tardis" in place.lower() else round(-3.0 - h / 2.7, 3)
    if band == -2: return -2.5
    if band == -1: return round(-1.4 + h / 4, 3)
    return round(band + 0.1 + h, 3)
def yr(y): return "%d BCE" % -y if y < 0 else "%d CE" % y
SRC = {"wiki story page": "Tardis Wiki story page (dump, full text)", "wiki other page": "Tardis Wiki, another page citing the story (dump)", "private text": "the story's own text (private copy)", "AHistory": "AHistory (OCR)"}
rows, led = [], []
for r in csv.DictReader(open("docs/research/private_text_pass_decisions_v1.csv", encoding="utf-8")):
    i, fld, out = r["beat id"], r["field"], r["outcome"]; b = B[i]
    if out in ("no answer", "parked, left alone"): continue
    src = "%s: %s" % (SRC.get(r["source"], r["source"]), r["page"]) if r["page"] else SRC.get(r["source"], r["source"])
    led.append([r["title"], i, fld, r["stored value (before)"], r["finding"], src, "%s, private text pass%s" % (out, " (rating %s)" % r["rating"] if r["rating"] else "")])
    if out not in ("apply", "support"): continue
    why = "%s: %s [%s]" % (TAG, r["finding"], src); key = "dateRating" if fld == "date" else "placeRating"; vals = []
    if out == "apply" and fld == "date":
        lo, hi = int(r["year from"]), int(r["year to"]); basis = r["basis"]
        lab = yr(lo) if lo == hi else "%s to %s" % (yr(lo), yr(hi))
        tail = "UNIT dating" if basis == "UNIT dating" else "present-day story, %s" % basis if basis else {"private text": "stated in the story", "AHistory": "AHistory"}.get(r["source"], "Tardis Wiki")
        vals = [("year", float(lo) if lo == hi else (lo + hi) / 2), ("yearLabel", "%s (%s%s)" % (lab, tail, "" if lo == hi else "; range, midpoint plotted")), ("dateConfidence", "low"),
                ("v2.yearBeforeCorrection", r["stored value (before)"]), ("v2.dateStatus", "researched: private text pass"), ("v2.dateSource", src + ("; UNIT dating" if basis == "UNIT dating" else "; " + basis if basis else ""))]
        if lo != hi: vals += [("v2.yearFrom", lo), ("v2.yearTo", hi), ("v2.datePrecision", "range")]
        fl = b.get("flags") or []; nf = [x for x in fl if x not in WEAK] + (["unit-date"] if basis == "UNIT dating" and "unit-date" not in fl else [])
        if nf != fl: vals.append(("flags", nf))
    if out == "apply" and fld == "place":
        vals = [("location", r["place"]), ("y", coord(r["place"], int(r["band"]))), ("v2.locationBeforeCorrection", r["stored value (before)"]), ("v2.locationStatus", "researched: private text pass"), ("v2.locationSource", src)]
        if "placeholder-location" in (b.get("flags") or []): b["flags"] = [x for x in b["flags"] if x != "placeholder-location"]; vals.append(("flags", b["flags"]))
    vals += [("v2." + key, r["rating"]), ("v2.%sReview" % key, "24 Dec 2026: looked at the private library (%s); %s %s" % (src, r["finding"], "The placeholder was replaced." if out == "apply" else "The stored value is supported and was not changed."))]
    for k, v in vals: rows.append([i, k, json.dumps(v, ensure_ascii=False), why])
with open(D, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
print(len(rows), "correction rows,", len(led), "ledger rows")
