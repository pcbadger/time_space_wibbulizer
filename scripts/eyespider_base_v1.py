#!/usr/bin/env python3
"""Turn a pasted Eyespider "Complete Adventures" page into the base chronology CSV (The Dude, 26 Dec 2026, 10:04).
Usage: eyespider_base_v1.py "Second Doctor" page.txt out.csv. One row per line of the page, in page order.
kind: story | guest (this Doctor appears in another story) | unseen (an adventure only described) | during (which story a guest appearance falls inside)."""
import csv, re, sys
doc, src, out = sys.argv[1:4]
L = open(src, encoding="utf-8", errors="replace").read().splitlines()
a = next(i for i, l in enumerate(L) if l.startswith("Story Title")); z = next(i for i, l in enumerate(L) if l.startswith("Go to adventures"))
rows = []; box = ""
CONT = {"Trespassers 3.3", "DWM 411"}  # second lines of a location cell
BOX = {"Beyond War Games", "Conspiracy of Raven", "The Return of Jo Jones"}  # one cell over several stories
INBOX = {"Wrath of the Ice Warriors", "Catastrophe Theory", "The Vanishing Point", "The Conservitors", "The Iron Shore"}
W = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth) Doctor"
for l in L[a + 1:z]:
    if not l.strip(): continue
    c = [x.strip() for x in l.split("\t")]; c += [""] * (3 - len(c)); t, pub, note = c[:3]
    if t in CONT: rows[-1]["publication"] = (rows[-1]["publication"].rstrip("/: ") + " / " + t); continue
    if t.startswith("Features ") and not pub: rows[-1]["note"] = (rows[-1]["note"] + " " + t).strip(); continue
    if t == "Invasion of the Dinosaurs" and rows[-1]["title"] == "Invasion": rows[-1]["title"] = "Invasion of the Dinosaurs"; rows[-1]["note"] = "Episode 1 is titled Invasion."; continue
    r = dict(doctor=doc, kind="story", title=t, publication=pub, appears_in="", falls_during="", note=note)
    m = re.match(r"(?:Appearance|Flashback) of (?:the )?%s in (.+?)\.?$" % W, t, re.I)
    d = re.match(r"The %s's appearance in (.+?) occurs during this (?:adventure|story)" % W, t, re.I)
    story = next((x["title"] for x in reversed(rows) if x["kind"] == "story"), "")
    if d: r.update(kind="during", title="", appears_in=d[1], falls_during=story, note=t)
    elif m: r.update(kind="guest", title="", appears_in=m[1].split(". (Given")[0], note=t)
    elif not pub and (re.search(r"[.…]$", t) or len(t) > 70 or t.startswith("The Doctor defeats")) and not t.startswith("...'"):
        s = re.search(r"(?:seen|recounted)(?: in flashback)? in (?:the )?(.+?)\.?$|in the (Prelude to .+?)\.$|saving the Weave World in (.+?)\.$|burying Laika, in (.+?)\.$|visit to \w+ in (.+?)\.$|Stevens in (.+?)\.$", t)
        r.update(kind="unseen", title="", appears_in=next((g for g in (s.groups() if s else ()) if g), ""), note=t)
    if pub in BOX: box = pub
    if t in INBOX: r["publication"] = box
    rows.append(r)
for i, r in enumerate(rows, 1): r["position"] = i
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["doctor", "position", "kind", "title", "publication", "appears_in", "falls_during", "note"], lineterminator="\n"); w.writeheader(); w.writerows(rows)
from collections import Counter
print(doc, len(rows), Counter(r["kind"] for r in rows))
