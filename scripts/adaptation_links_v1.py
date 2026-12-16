#!/usr/bin/env python3
"""Adaptation links (read-only). Same title + same Doctor group + different media = the same adventure in another medium
(novelisation, audio adaptation, comic adaptation). The best-placed beat is the parent; the others are references to it.
Independent versions (different Doctors, same title) are excluded: Ultimate Adventure, Human Nature, The Lodger, Star Beast
(The Dude, 16 Dec 2026: "I'm 99% sure those are the only ones").
Known and accepted limit (The Dude, 16 Dec 2026): two different stories can share a title, Doctor and medium (for example two Fourth Doctor annual stories called "A New Life"); those are rare and are ignored here. Links are only made across different media, so same-medium pairs are never linked.
Writes docs/eyespider_combined_list/adaptation_links_v1.csv. Run from repo root: python3 -I scripts/adaptation_links_v1.py"""
import csv, os, re, collections, sys
sys.path.insert(0, os.path.join(os.getcwd(), "scripts"))
import broad_class_v1 as bc
OUT = os.path.join(os.getcwd(), "docs/eyespider_combined_list")
INDEPENDENT = {"ultimateadventure", "humannature", "lodger", "starbeast"}

def key(t):
    t = re.sub(r"\(.*?\)", "", t.lower()); t = re.sub(r"^doctor who and the ", "", t); t = re.sub(r"^(the |dr who and the )", "", t)
    return re.sub(r"[^a-z0-9]", "", t)

def strength(b):
    v = b["v2"]; s = 0
    if v.get("placement") == "deliberate": s += 4
    if v.get("dateStatus") in ("sourced", "existing"): s += 2
    if not v.get("unknownLocationProxy"): s += 1
    if (v.get("media") or "") == "TV": s += 1
    return s

def main():
    g = collections.defaultdict(list)
    for b in bc.beats():
        k = key(b["title"])
        if len(k) > 4 and "untitled" not in k and not b["v2"].get("multiDoctorStory"): g[(k, b["v2"]["masterGroup"])].append(b)
    rows = []
    for (k, grp), bs in g.items():
        if k in INDEPENDENT or len({b["v2"].get("media") for b in bs}) < 2: continue
        parent = max(bs, key=strength)
        for b in bs:
            if b is not parent and b["v2"].get("media") != parent["v2"].get("media"):
                rows.append([b["id"], b["title"], b["v2"].get("media"), parent["id"], parent["title"], parent["v2"].get("media"), grp, strength(parent), strength(b)])
    with open(os.path.join(OUT, "adaptation_links_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["adaptation beat", "title", "media", "parent beat", "parent title", "parent media", "doctor group", "parent strength", "beat strength"]); w.writerows(rows)
    print(len(rows), "links;", sum(1 for r in rows if r[7] > r[8]), "where the parent is better placed than the adaptation")

if __name__ == "__main__":
    main()
