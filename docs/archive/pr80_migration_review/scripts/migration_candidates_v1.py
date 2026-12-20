#!/usr/bin/env python3
"""Read-only review lists for the migration: adaptation-linked beats and footnote beats.
Nothing here recommends removal. A beat with no difference in the checked fields still needs manual identity and beat review
(same-Doctor adaptations are one adventure but their extra beats stay ordinary timeline beats; every legacy beat stays in the crosswalk).
Usage (repo root): python3 -I scripts/migration_candidates_v1.py ADAPTATION_LINKS_CSV
Writes docs/migration_review/: adaptation_beats_review_v1.csv, footnote_beats_review_v1.csv, duplicate_ids_v1.csv, divergent_adaptation_checks_v1.csv, migration_review_summary_v1.md."""
import csv, glob, json, os, re, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLOT_ONLY = re.compile(r"not verified|inferred|proxy|interpolat|midpoint|placeholder|not a story date|plotting", re.I)
EVIDENCED = ("sourced", "researched", "pass 2", "pass 5", "matched")   # dateStatus / locationStatus prefixes that name a source claim
DIVERGENT = ("The Ultimate Adventure", "The Star Beast", "Human Nature", "The Lodger", "Shada")
# The Dude's definitive list (18 Dec 2026, 16:56): (title, Doctor, medium words, role). Any other beat with the same title and Doctor is an adaptation.
DEFINITIVE = (("The Ultimate Adventure", "3rd Doctor", ("live", "stage"), "divergent"), ("The Ultimate Adventure", "6th Doctor", ("live", "stage"), "canon"),
              ("The Star Beast", "4th Doctor", ("comic",), "divergent"), ("The Star Beast", "14th Doctor", ("tv",), "canon"),
              ("Human Nature", "7th Doctor", ("novel",), "divergent"), ("Human Nature", "10th Doctor", ("tv",), "canon"),
              ("The Lodger", "10th Doctor", ("prose",), "divergent"), ("The Lodger", "11th Doctor", ("tv",), "canon"),
              ("Shada", "4th Doctor", ("tv", "video"), "canon"), ("Shada", "8th Doctor", ("tv", "video"), "divergent"))
def story_key(t):
    t = norm(t)
    for pre in ("doctor who and the ", "doctor who and ", "dr who and the "):
        if t.startswith(pre): t = t[len(pre):]; break
    return t[4:] if t.startswith("the ") else t
def divergent_role(b, B=None):
    """Role of a beat under the definitive list: canon, divergent, adaptation (same title and Doctor, another medium), or not covered (another Doctor)."""
    t = story_key(b.get("title")); media = str(v2(b).get("media", "")).lower()
    if not media and B and b["id"][-1:].isalpha() and (b["id"][:-1] + "a") in B: media = str(v2(B[b["id"][:-1] + "a"]).get("media", "")).lower()   # later beats of a multi-beat story take the first beat's medium
    for title, doc, words, role in DEFINITIVE:
        if t.startswith(story_key(title)) and b.get("doctor") == doc:
            return role if any(w in media for w in words) else "adaptation (same title and Doctor as the %s entry)" % role
    return "not covered by the list (other Doctor or different title)"

def load_beats(root):
    """All beats from data/*.json in file order. Returns (by_id, order, duplicates) where duplicates lists (id, file, ordinal) for every repeat."""
    by_id, order, dups, first = {}, [], [], {}
    for f in sorted(glob.glob(os.path.join(root, "data", "*.json"))):
        if os.path.basename(f) == "manifest.json": continue
        d = json.load(open(f, encoding="utf-8"))
        for n, b in enumerate(d.get("beats", []) if isinstance(d, dict) else []):
            i = b["id"]
            if i in by_id: dups.append((i, os.path.basename(f), n, first[i]))
            else: by_id[i] = b; order.append(i); first[i] = "%s #%d" % (os.path.basename(f), n)
    return by_id, order, dups

def v2(b): return b.get("v2") or {}
def evidenced_date(b):
    """A date is independently evidenced only if its status names a source AND the label is not a plot-only value."""
    return str(v2(b).get("dateStatus", "")).startswith(EVIDENCED) and not PLOT_ONLY.search(str(b.get("yearLabel", "")))
def evidenced_location(b):
    return str(v2(b).get("locationStatus", "")).startswith(EVIDENCED) and not v2(b).get("unknownLocationProxy")
def cast(b): return {x.strip().lower() for k in ("companions", "friends", "foes", "monsters") for x in str(b.get(k) or "").replace(";", ",").split(",") if x.strip()}
def norm(s): return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower()).strip()

def compare(b, p):
    """Fields where the adaptation-linked beat differs from its parent. An empty list means no difference was detected in the checked fields only."""
    d = []
    if not p: return ["parent beat not found"]
    if b.get("doctor") != p.get("doctor"): d.append("different Doctor (version, never merged across versions)")
    if norm(b.get("event")) != norm(p.get("event")) and (b.get("event") or p.get("event")): d.append("event text differs")
    if isinstance(b.get("year"), (int, float)) and isinstance(p.get("year"), (int, float)) and abs(b["year"] - p["year"]) > 1: d.append("calendar year differs" + (" (evidenced)" if evidenced_date(b) else " (not evidenced)"))
    if norm(b.get("location")) != norm(p.get("location")): d.append("location differs" + (" (evidenced)" if evidenced_location(b) else " (not evidenced)"))
    if b.get("mainlineOrder") != p.get("mainlineOrder"): d.append("Doctor chronology order differs")
    if (v2(b).get("sourceIds") or []) != (v2(p).get("sourceIds") or []) and (v2(b).get("masterRow") != v2(p).get("masterRow")): d.append("source identity differs")
    extra = sorted(cast(b) - cast(p))
    if extra: d.append("cast not in parent: " + ", ".join(extra[:6]))
    return d

def link_status(l):
    """Candidate status only. Nothing in the links file is verified or disputed yet."""
    return "tied (candidate, undirected)" if l.get("direction", "").lower().startswith("tie") or l.get("direction", "") in ("", "tied", "tie") else "directed (candidate, unverified)"

def main(links_path, root=ROOT):
    out = os.path.join(root, "docs", "migration_review"); os.makedirs(out, exist_ok=True)
    B, ORDER, dups = load_beats(root)
    links = list(csv.DictReader(open(links_path, encoding="utf-8")))
    hdr = ["beat id", "title", "media", "doctor", "year label", "location", "parent beat id", "parent title", "link status", "date claim status", "date evidenced",
           "location claim status", "location evidenced", "differences detected", "review result"]
    rows = []; st = collections.Counter()
    for l in links:
        b = B.get(l["adaptation beat"]); p = B.get(l["parent beat"])
        if not b: continue
        diff = compare(b, p)
        res = "differences detected: manual review" if diff else "no difference detected in checked fields: manual identity and beat review required"
        st["differences" if diff else "no difference"] += 1; st[link_status(l)] += 1
        rows.append([b["id"], b.get("title"), v2(b).get("media"), b.get("doctor"), b.get("yearLabel"), b.get("location"), l["parent beat"], l["parent title"], link_status(l),
                     v2(b).get("dateStatus"), "yes" if evidenced_date(b) else "no", v2(b).get("locationStatus"), "yes" if evidenced_location(b) else "no", "; ".join(diff), res])
    with open(os.path.join(out, "adaptation_beats_review_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(sorted(rows, key=lambda r: (r[3] or "", r[1] or "")))
    fn = [B[i] for i in ORDER if "footnote" in str(v2(B[i]).get("media", "")).lower()]
    with open(os.path.join(out, "footnote_beats_review_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["beat id", "title", "doctor", "year label", "location", "event (first 100)", "date evidenced", "location evidenced", "default"])
        for b in fn: w.writerow([b["id"], b.get("title"), b.get("doctor"), b.get("yearLabel"), b.get("location"), (b.get("event") or "")[:100], "yes" if evidenced_date(b) else "no", "yes" if evidenced_location(b) else "no", "keep (The Dude, 18 Dec); merge into host story pending host identification"])
    with open(os.path.join(out, "duplicate_ids_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["beat id", "repeat in file", "repeat ordinal", "first seen at"]); w.writerows(dups)
    linked = {l["adaptation beat"] for l in links} | {l["parent beat"] for l in links}
    with open(os.path.join(out, "divergent_adaptation_checks_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["divergent title", "beat id", "beat title", "doctor", "media", "in links file", "role under the definitive list", "note"])
        for t in DIVERGENT:
            hit = [B[i] for i in ORDER if norm(t) in norm(B[i].get("title"))]
            if not hit: w.writerow([t, "", "", "", "", "", "", "no beat with this title in the data"])
            for b in hit: w.writerow([t, b["id"], b.get("title"), b.get("doctor"), v2(b).get("media"), "yes" if b["id"] in linked else "no", divergent_role(b, B), "same adventure, separate versions and Doctor-specific beats; no cross-version merging"])
    with open(os.path.join(out, "migration_review_summary_v1.md"), "w", encoding="utf-8") as f:
        f.write("# Migration review lists v1 (read-only, no removal recommended)\n\nBeats in data: %d. Duplicate IDs found: %d (see duplicate_ids_v1.csv).\n\n## Adaptation-linked beats\n\n%d candidate links from PR 72 (%d tied, %d directed; none verified or disputed). Differences detected in checked fields: %d. No difference detected in checked fields (manual identity and beat review required, not removable): %d.\n\n## Footnote beats\n\n%d beats carry the footnote media label. They are appearances in another story and may be genuine chronology beats; the label is not evidence of redundancy. Kept, to be merged into the host story (The Dude, 18 Dec 2026).\n"
                % (len(B), len(dups), len(rows), st["tied (candidate, undirected)"], st["directed (candidate, unverified)"], st["differences"], st["no difference"], len(fn)))
    return open(os.path.join(out, "migration_review_summary_v1.md")).read()

if __name__ == "__main__": print(main(sys.argv[1]))
