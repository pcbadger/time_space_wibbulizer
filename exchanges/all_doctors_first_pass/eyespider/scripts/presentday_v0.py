#!/usr/bin/env python3
"""Clive Method: present-day versus far-time classifier v0 (15 Dec 2026). Target: label year within tolerance of the release year (present-day class).
Features: bag of words from the wiki page text with every number, year, century word and month masked (so the explicit date clues cannot be used), plus medium.
Logistic regression, grouped cross-validation by family component (GroupKFold, 5), fixed settings, nothing tuned. Compared with the majority-class baseline on the same rows.
Env: GL_REPO, WIKI_INDEX, OUT_DIR. Writes counts and rates only."""
import os, re, csv, json, pickle, collections, importlib.util, sys
os.environ.setdefault("GL_REPO", ".")
src = open(os.path.join(os.environ["GL_REPO"], "docs/clive_method/scripts/prior_v1.py"), encoding="utf-8").read().split("res = []")[0]
exec(src)
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
MASK = re.compile(r"\d+|\b(?:century|centuries|millennium|january|february|march|april|may|june|july|august|september|october|november|december|bc|ad|ce)\b|\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|twentieth|twenty|thirty|forty|fifty|hundred|thousand|million|billion)\b", re.I)
def text_of(t):
    pg = t["r"].get("wiki_page"); v = wiki.get(pg) if pg else None
    if not v: return None
    v = re.sub(r"\{\{Infobox Story SMW.*?\n\}\}", " ", v, flags=re.S)       # drop the infobox so release date and setting are not read
    v = re.sub(r"\[\[([^\]|]+\|)?([^\]]+)\]\]", r"\2", v); v = re.sub(r"\{\{.*?\}\}|<[^>]+>|''+", " ", v, flags=re.S)
    return MASK.sub(" ", v.lower())[:20000]
WEAK = os.environ.get("WEAK") == "1"     # weak labels: also rows where one source agrees with ours (dependent provenance, flagged)
pool = list(lab)
if WEAK:
    seen = {t["r"]["story_id"] for t in lab}
    for r in rows:
        if r["story_id"] in seen or r["tier"] != "one source agrees": continue
        ys = [int(x) for x in re.split(r"[;|, ]+", r["ours_years"]) if re.fullmatch(r"\d{3,4}", x)]
        if len(ys) == 1: pool.append({"r": r, "y": ys[0], "f": feats(r["title"], r["media"], r["doctors"], r.get("wiki_page") or None), "fam": fd("s:" + r["story_id"])})
X, y, g, med = [], [], [], []
for t in pool:
    if not t["f"]["rel"]: continue
    tx = text_of(t)
    if not tx or len(tx) < 400: continue
    X.append(tx + " medium_" + t["r"]["media"].lower()); y.append(int(abs(t["f"]["rel"] - t["y"]) <= tol(t["y"]))); g.append(t["fam"])
y = np.array(y); print("rows", len(y), "present-day", int(y.sum()))
pred = np.zeros(len(y), dtype=int); prob = np.zeros(len(y))
for tr, te in GroupKFold(5).split(X, y, g):
    v = TfidfVectorizer(min_df=3, max_df=0.6, sublinear_tf=True); A = v.fit_transform([X[i] for i in tr]); B = v.transform([X[i] for i in te])
    m = LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced").fit(A, y[tr]); prob[te] = m.predict_proba(B)[:, 1]; pred[te] = m.predict(B)
acc = float((pred == y).mean()); maj = float(max(y.mean(), 1 - y.mean()))
from sklearn.metrics import roc_auc_score
out = {"rows": int(len(y)), "present_day": int(y.sum()), "accuracy": round(acc, 3), "majority_baseline": round(maj, 3), "auc": round(float(roc_auc_score(y, prob)), 3) if 0 < y.sum() < len(y) else None,
       "recall_present_day": round(float(pred[y == 1].mean()), 3) if y.sum() else None, "specificity": round(float(1 - pred[y == 0].mean()), 3)}
json.dump(out, open(OUT + "presentday_v0_summary%s.json" % ("_weak" if WEAK else ""), "w"), indent=1); print(out)
