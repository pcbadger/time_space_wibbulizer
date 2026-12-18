#!/usr/bin/env python3
"""Read-only review list for the migration: adaptation beats and footnote beats, and the data each would lose if removed.
Usage (repo root): python3 -I scripts/migration_candidates_v1.py ADAPTATION_LINKS_CSV
Writes docs/migration_review/adaptation_beats_review_v1.csv, footnote_beats_review_v1.csv and migration_review_summary_v1.md. Changes no data."""
import csv, glob, json, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "docs", "migration_review"); os.makedirs(OUT, exist_ok=True)
B = {}; ORDER = []
for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for b in d.get("beats", []) if isinstance(d, dict) else []:
        B[b["id"]] = b; ORDER.append(b["id"])
def cast(b): return {x.strip().lower() for k in ("companions", "friends", "foes", "monsters") for x in str(b.get(k) or "").replace(";", ",").split(",") if x.strip()}
def sourced(b, f): return (b.get("v2") or {}).get(f + "Status") not in (None, "", "unknown", "default", "missing")
def row(b): return [b["id"], b.get("title"), (b.get("v2") or {}).get("media"), b.get("doctor"), b.get("yearLabel"), b.get("year"), b.get("location")]
links = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
hdr = ["beat id", "title", "media", "doctor", "year label", "year", "location", "parent beat id", "parent title", "link direction", "same Doctor", "parent year", "parent location",
       "year differs from parent (more than 1 year)", "location differs", "cast not in parent", "has own sourced date", "has own sourced location", "unique data to carry over before removal"]
rows = []; stat = collections.Counter()
for l in links:
    b = B.get(l["adaptation beat"]); p = B.get(l["parent beat"])
    if not b: continue
    same = "yes" if p and b.get("doctor") == p.get("doctor") else ("no" if p else "")
    yd = bool(p and isinstance(b.get("year"), (int, float)) and isinstance(p.get("year"), (int, float)) and abs(b["year"] - p["year"]) > 1)
    ld = bool(p and (b.get("location") or "").strip().lower() != (p.get("location") or "").strip().lower())
    extra = sorted(cast(b) - cast(p)) if p else []
    carry = []
    if yd and sourced(b, "date"): carry.append("own sourced date")
    if ld and sourced(b, "location"): carry.append("own sourced location")
    if extra: carry.append("extra cast")
    if same == "no": carry.append("different Doctor version (keep as a version, not removable)")
    if not p: carry.append("parent beat not found")
    stat["no carry" if not carry else "carry"] += 1; stat["different Doctor"] += same == "no"
    rows.append(row(b) + [l["parent beat"], l["parent title"], l["direction"], same, p.get("yearLabel") if p else "", p.get("location") if p else "", "yes" if yd else "", "yes" if ld else "", "; ".join(extra[:8]), "yes" if sourced(b, "date") else "", "yes" if sourced(b, "location") else "", "; ".join(carry)])
with open(os.path.join(OUT, "adaptation_beats_review_v1.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(sorted(rows, key=lambda r: (r[3] or "", r[1] or "")))
fn = [B[i] for i in ORDER if "footnote" in str((B[i].get("v2") or {}).get("media", "")).lower()]
with open(os.path.join(OUT, "footnote_beats_review_v1.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["beat id", "title", "doctor", "year label", "location", "event (first 100)", "has own sourced date", "has own sourced location", "same title elsewhere (ids)"])
    byt = collections.defaultdict(list)
    for i in ORDER: byt[(B[i].get("title") or "").lower()].append(i)
    for b in fn: w.writerow([b["id"], b.get("title"), b.get("doctor"), b.get("yearLabel"), b.get("location"), (b.get("event") or "")[:100], "yes" if sourced(b, "date") else "", "yes" if sourced(b, "location") else "", "; ".join(i for i in byt[(b.get("title") or "").lower()] if i != b["id"])[:120]])
with open(os.path.join(OUT, "migration_review_summary_v1.md"), "w", encoding="utf-8") as f:
    f.write("# Migration review lists v1 (read-only)\n\nBeats in data: %d.\n\n## Adaptation beats\n\n%d linked adaptation beats (from the adaptation links file). Removable without carry-over: %d. Carry data over first: %d. Different-Doctor versions (not removable): %d.\n\n## Footnote beats\n\n%d beats are marked 'footnote (scene in another story)'.\n" % (len(B), len(rows), stat["no carry"], stat["carry"], stat["different Doctor"], len(fn)))
print(open(os.path.join(OUT, "migration_review_summary_v1.md")).read())
