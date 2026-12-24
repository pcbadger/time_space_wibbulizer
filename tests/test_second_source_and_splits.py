#!/usr/bin/env python3
"""Second sources and setting splits (The Dude, 24 Dec 2026). Method: docs/research/second_source_and_splits_v1.py."""
import collections, csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
rd = lambda *p: list(csv.DictReader(open(os.path.join(ROOT, *p), encoding="utf-8-sig")))
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "*.json")):
    if "manifest" not in f:
        for b in json.load(open(f, encoding="utf-8"))["beats"]: B[b["id"]] = b
TAGS = ("Second source (24 Dec 2026)", "Setting split (24 Dec 2026)"); last = {}
for r in csv.reader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_corrections_v1.csv"), encoding="utf-8-sig")):
    if len(r) > 3: last[(r[0], r[1])] = r[3]
mine = lambda i, k: last.get((i, k), "").startswith(TAGS)
S = rd("docs", "research", "second_source_v1.csv"); P = rd("docs", "research", "setting_splits_v1.csv"); K = {"date": "dateRating", "place": "placeRating"}
GONE = {r["legacy beat id"] for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig")) if r["status"].startswith("retired")}
N = len(S); S = [r for r in S if r["id"] not in GONE]   # retired later: nothing left to compare
bad = [r["id"] for r in S if mine(r["id"], "v2." + K[r["field"]]) and B[r["id"]]["v2"].get(K[r["field"]]) != r["rating"]]
check("each second-source decision carries its rating", not bad and len(S) > 70, bad[:5] or len(S))
check("medium only from the story's own text", all(r["basis"] == "the story's own text" for r in S if r["rating"] == "medium"))
bad = [r["id"] for r in S if r["action"] == "support" and any(mine(r["id"], k) and last[(r["id"], k)].startswith(TAGS[0]) for k in (("year", "yearLabel") if r["field"] == "date" else ("location", "y")))]
check("a supported value was not changed", not bad, bad[:5])
bad = [r["id"] for r in S if r["action"] == "apply" and r["field"] == "date" and mine(r["id"], "year") and not int(r["lo"]) <= B[r["id"]]["year"] < int(r["hi"]) + 1]
check("a changed date is inside what the source says", not bad, bad[:5])
g = collections.defaultdict(list)
for r in P:
    if r["host"] not in GONE: g[r["host"]].append(r)   # a host retired later has no split to check
check("every split story keeps its existing beat for exactly one setting", all(sum(r["role"] == "host" for r in v) == 1 and v[0]["host"] in B for v in g.values()), len(g))
bad = []
for h, v in g.items():
    n = 1
    for r in v:
        if r["role"] != "new": continue
        n += 1; b = B.get("SPL-%s-%d" % (h, n))
        if not b or b["storyId"] != B[h]["storyId"] or (mine(b["id"], "location") and b["location"] != r["place"]) or (int(r["band"]) >= 0 and mine(b["id"], "y") and int(b["y"] // 1) != int(r["band"])): bad.append((h, n))
check("every other setting is a new beat of the same story, in its band", not bad, bad[:5])
bad = [h for h, v in g.items() if len({(r["lo"], r["hi"]) for r in v if r["lo"]}) == 1 and any(not r["lo"] for r in v)]
check("a story with one date gives it to all its settings", not bad, bad[:5])
print("RESULT:", "FAIL (%d)" % len(fails) if fails else "PASS"); sys.exit(bool(fails))
