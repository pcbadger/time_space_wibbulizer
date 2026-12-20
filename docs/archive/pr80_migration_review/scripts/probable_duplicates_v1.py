#!/usr/bin/env python3
"""Read-only list of probable duplicate beats for the migration. Nothing is merged or deleted; every group needs manual review.
A group is two or more beats with the same normalised story title and the same Doctor. Normalising strips bracketed text, the 'Doctor Who and the' / 'Dr Who and the' prefixes and a leading 'The'
(The Dude's title rule, 18 Dec 2026; exceptions The Man Who (Nearly) Killed Christmas and The Man from Doct(or) are kept as written).
Beats of one multi-beat story (ids sharing a stem such as 302a, 302b) are one story, not duplicates, and are excluded from a group unless another beat joins them.
Usage (repo root): python3 -I scripts/probable_duplicates_v1.py   Writes docs/migration_review/probable_duplicates_v1.csv and probable_duplicates_summary_v1.md"""
import csv, collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import migration_candidates_v1 as mc
ROOT = mc.ROOT; OUT = os.path.join(ROOT, "docs", "migration_review")
KEEP_BRACKETS = ("the man who (nearly) killed christmas", "the man from doct(or)")
def key(title):
    t = str(title or "")
    if t.lower().strip() in KEEP_BRACKETS: return mc.norm(t)
    t = re.sub(r"\s*\([^)]*\)", "", t); t = re.sub(r"\s+[—-]\s+.*$", "", t) if " — " in t else t
    return mc.story_key(t)
def stem(i):
    """Family of a beat id: the parts of one multi-beat story share it (302a, 302b; 211e1, 211e2; SPL-CM01-0362-2 and CM01-0362; X/r295Tent and X)."""
    i = re.sub(r"/r\d+\w*$", "", i)
    m = re.match(r"^SPL-(.+)-\d+$", i)
    if m: i = m.group(1)
    m = re.match(r"^(.+?\d)(?:[a-z]+\d*)+$", i)   # 302e2b -> 302, PDA-37a -> PDA-37, AUD-1-101c -> AUD-1-101
    return m.group(1) if m else i
def media_of(b): return str(mc.v2(b).get("media", "")).lower() or "(blank)"
def main(root=ROOT):
    B, order, _ = mc.load_beats(root)
    g = collections.defaultdict(list)
    for i in order: g[(key(B[i].get("title")), B[i].get("doctor"))].append(i)
    rows = []; st = collections.Counter()
    for (k, doc), ids in g.items():
        if len(ids) < 2 or not k: continue
        if len({stem(i) for i in ids}) < 2: continue   # one multi-beat story
        media = [media_of(B[i]) for i in ids]
        fam = {}
        for i, m in zip(ids, media):
            if m != "(blank)" and "footnote" not in m: fam.setdefault(stem(i), m)   # one medium per family: parts of one story are not repeats
        real = list(fam.values())   # blank media is a later part of a multi-beat story; footnotes are appearances
        kinds = []
        if any("footnote" in m for m in media): kinds.append("includes footnote beat(s): appearance in another story")
        if len(set(real)) < len(real): kinds.append("same medium repeated: probable duplicate")
        if len(set(real)) > 1: kinds.append("different media: version or adaptation pair, check against the definitive list")
        raw = {str(B[i].get("title")) for i in ids}
        if len(raw) > 1: kinds.append("titles differ before normalising (prefix, brackets or case)")
        cls = "probable duplicate" if any(x.startswith("same medium") for x in kinds) else ("version or adaptation pair" if any(x.startswith("different media") for x in kinds) else "footnote or appearance only")
        st[cls] += 1
        yrs = sorted({str(B[i].get("year")) for i in ids}); locs = {mc.norm(B[i].get("location")) for i in ids}
        rows.append([k, doc, len(ids), "; ".join(ids), " | ".join(sorted(raw))[:200], "; ".join(media), "; ".join(yrs)[:80], "same" if len(locs) == 1 else "differ", "; ".join(kinds), cls])
    rows.sort(key=lambda r: (r[9], str(r[1]), r[0]))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "probable_duplicates_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["normalised title", "Doctor", "beats", "beat ids", "titles as written", "media", "years", "locations", "why grouped", "class"]); w.writerows(rows)
    s = "# Probable duplicates v1 (read-only)\n\nBeats: %d. Groups (same normalised title and Doctor, not just one multi-beat story): %d. Probable duplicate (same medium repeated): %d. Version or adaptation pair (different media): %d. Footnote or appearance only: %d.\n\nEvery group needs manual review; nothing is merged or deleted. A match is not proof: the same title can be a different story (same title is not the same story).\n" % (len(B), len(rows), st["probable duplicate"], st["version or adaptation pair"], st["footnote or appearance only"])
    open(os.path.join(OUT, "probable_duplicates_summary_v1.md"), "w", encoding="utf-8").write(s); return s
if __name__ == "__main__": print(main())
