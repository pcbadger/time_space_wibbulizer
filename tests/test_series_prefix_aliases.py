#!/usr/bin/env python3
"""A beat titled "Series: Title" whose stripped title matches an owner-list beat (id OL-...) of the same Doctor is a likely alias of that beat
(same work, same Doctor, same series part). The fifteen pairs known on 21 Dec 2026 (Hornet's Nest, Demon Quest and Serpent Crest arcs; the titles are arc parts, often wrongly quoted by the anthology title (The Dude)) are
pinned below. They are an open identity question (Chas, PR 125), so none of them may be given a researched date of its own until the
identity is settled. A NEW pair fails this test until someone reviews it and adds it to PINNED."""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINNED = {('row1220', 'OL-AG-HN1'), ('row1221', 'OL-AG-HN2'), ('row1222', 'OL-AG-HN3'), ('row1223', 'OL-AG-HN4'), ('row1224', 'OL-AG-HN5'),
          ('row1225', 'OL-AG-DQ1'), ('row1226', 'OL-AG-DQ2'), ('row1227', 'OL-AG-DQ3'), ('row1228', 'OL-AG-DQ4'), ('row1229', 'OL-AG-DQ5'),
          ('row1230', 'OL-AG-SC4'), ('row1231', 'OL-AG-SC2'), ('row1232', 'OL-AG-SC1'), ('row1233', 'OL-AG-SC3'), ('row1234', 'OL-AG-SC5')}
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
beats = []
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")): beats += json.load(open(f, encoding="utf-8"))["beats"]
key = lambda b, t: (b["doctor"], re.sub(r"[^a-z0-9]", "", t.lower()))
ol = {key(b, b["title"]): b for b in beats if b["id"].startswith("OL-")}
pairs = {}
for b in beats:
    if ": " in b["title"] and not b["id"].startswith("OL-"):
        o = ol.get(key(b, b["title"].split(": ", 1)[1]))
        if o: pairs[(b["id"], o["id"])] = (b, o)
check("no new series-prefixed alias pair beyond the pinned fifteen", set(pairs) <= PINNED, sorted(set(pairs) - PINNED))
check("the pinned pairs are still found (update PINNED if one is merged or split)", set(pairs) == PINNED, sorted(PINNED ^ set(pairs)))
bad = [p for p, (b, o) in pairs.items() if str(b["v2"].get("dateStatus", "")).startswith("researched") and not str(o["v2"].get("dateStatus", "")).startswith("researched")]
check("no pinned alias carries a researched date its owner-list counterpart lacks", not bad, bad)
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
