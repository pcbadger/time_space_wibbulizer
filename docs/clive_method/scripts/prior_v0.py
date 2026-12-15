#!/usr/bin/env python3
"""Clive Method: statistical prior v0 (15 Dec 2026). Nearest-neighbour prior over out-of-universe and in-universe features from the wiki infobox:
writer, director, range, enemy species/monsters, medium, Doctor, release year. Training labels: stories whose tier is gold, gold (text confirmed), silver or
thin-wiki agreement (AHistory and wiki agree on a year-level date). Leave-one-family-out: a story's own adaptation family is never a neighbour. Fixed
weights (set in advance, not tuned). Output: top-5 clusters with percentages. Scored with the piecewise tolerance on (a) all labelled stories and
(b) the deduction test candidates. Uses the wiki index pickle (trusted local). Writes counts/years only.  Env: GL_REPO, WIKI_INDEX, OUT_DIR"""
import csv, os, re, pickle, collections, json, math
REPO = os.environ.get("GL_REPO", "."); OUT = os.environ.get("OUT_DIR", REPO + "/docs/clive_method/"); WIKI = os.environ.get("WIKI_INDEX", "/tmp/wikiidx.pkl")
def tol(y):
    if 1960 <= y <= 2030: return 1.0
    if 1900 <= y < 1960: return 1.0 + 4.0 * (1960 - y) / 60.0
    if 2030 < y <= 2100: return 1.0 + 4.0 * (y - 2030) / 70.0
    return 0.1 * abs(y - 2000) ** 0.85
def n(s): return re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(.*?\)", "", (s or "").split("|")[-1].lower().replace("&", "and")))
wiki = pickle.load(open(WIKI, "rb"))
idx = collections.defaultdict(list)
for k, v in wiki.items():
    if "Infobox Story SMW" in v: idx[n(k)].append(v)
def box(v):
    m = re.search(r"\{\{Infobox Story SMW(.*?)\n\}\}", v, re.S); o = {}
    if m:
        for f, val in re.findall(r"\n\|\s*([a-zA-Z ]+?)\s*=\s*(.*)", m.group(1)): o[f.strip()] = val.strip()
    return o
def links(s): return {x.strip().lower() for x in re.findall(r"\[\[([^\]|#]+)", s or "")} | {x.strip().lower() for x in re.split(r",| and ", re.sub(r"\[\[|\]\]|\{\{.*?\}\}", "", s or "")) if x.strip() and len(x.strip()) > 2}
def feats(title, media, doctors):
    pages = idx.get(n(title)); f = {"media": {media}, "doctor": {d.strip().lower() for d in re.split(r"[;|,]", doctors) if d.strip()}}
    rel = None
    if pages:
        b = box(pages[0])
        for k in ("writer", "director", "range", "enemy", "producer"): f[k] = links(b.get(k))
        m = re.search(r"(19[5-9]\d|20[0-2]\d)", b.get("release date", "")); rel = int(m.group(1)) if m else None
    f["rel"] = rel; return f
WGT = {"writer": 2.0, "director": 1.0, "range": 3.0, "enemy": 2.0, "producer": 0.5, "media": 1.0, "doctor": 1.5}   # fixed in advance
def sim(a, b):
    s = 0.0
    for k, w in WGT.items():
        A, B = a.get(k, set()), b.get(k, set())
        if A and B: s += w * len(A & B) / len(A | B)
    if a["rel"] and b["rel"]: s += 2.0 * math.exp(-abs(a["rel"] - b["rel"]) / 3.0)
    return s
rows = list(csv.DictReader(open(OUT + "story_tiers_v2.csv", encoding="utf-8")))
def label(r):
    ys = [int(float(x)) for x in re.split(r"[;|, ]+", r["ahistory_years"]) if re.fullmatch(r"-?\d+(\.\d+)?", x)]
    return ys[0] if len(ys) == 1 else None
lab = []
for r in rows:
    if r["tier"] in ("gold candidate", "gold (text confirmed)", "silver candidate", "agreeing, thin wiki page") and label(r) is not None:
        lab.append({"r": r, "y": label(r), "f": feats(r["title"], r["media"], r["doctors"]), "fam": (r["family"].split(";")[0] or n(r["title"]))})
dc = {x["story_id"] for x in csv.DictReader(open(OUT + "deduction_test_candidates_v1.csv", encoding="utf-8"))}
def predict(f, fam, K=12):
    nb = sorted(((sim(f, t["f"]), t["y"]) for t in lab if t["fam"] != fam), reverse=True)[:K]
    c = []
    for s, y in nb:
        for o in c:
            if abs(o["y"] - y) <= tol(o["y"]): o["w"] += s + 0.05; break
        else: c.append({"y": float(y), "w": s + 0.05})
    tot = sum(o["w"] for o in c) or 1.0
    return sorted(([o["y"], o["w"] / tot] for o in c), key=lambda x: -x[1])[:5]
res = []
for t in lab:
    top = predict(t["f"], t["fam"]); hit = lambda y: abs(y - t["y"]) <= tol(t["y"])
    res.append({"story_id": t["r"]["story_id"], "title": t["r"]["title"], "media": t["r"]["media"], "label": t["y"], "deduction_candidate": t["r"]["story_id"] in dc, "top5": " ".join(f"{round(y)}:{round(100 * p)}%" for y, p in top),
                "hit_top1": bool(top and hit(top[0][0])), "hit_top5": any(hit(y) for y, p in top), "has_features": any(t["f"].get(k) for k in ("writer", "range", "enemy"))})
with open(OUT + "prior_test_v0.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(res[0].keys())); w.writeheader(); w.writerows(res)
def s(rs): return {"stories": len(rs), "top1": round(sum(r["hit_top1"] for r in rs) / len(rs), 3) if rs else None, "top5": round(sum(r["hit_top5"] for r in rs) / len(rs), 3) if rs else None}
# baseline: always the most common 5 clusters of all labels (no features)
base = collections.Counter()
for t in lab: base[round(t["y"] / 100) * 100] += 1
summary = {"labelled_stories": s(res), "deduction_candidates": s([r for r in res if r["deduction_candidate"]]), "with_features": s([r for r in res if r["has_features"]]),
           "by_media": {m: s([r for r in res if r["media"] == m]) for m in sorted({r["media"] for r in res})}, "weights": WGT, "k": 12}
json.dump(summary, open(OUT + "prior_test_v0_summary.json", "w"), indent=1); print(json.dumps(summary, indent=1))
