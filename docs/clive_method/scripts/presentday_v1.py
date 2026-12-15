#!/usr/bin/env python3
"""Clive Method: present-day versus far-time classifier v1 (15 Dec 2026), revised after Chas's 16:43 review: plot sections only (plot, summary, publisher's summary, synopsis, part one to six), no introduction, categories, notes, continuity or timeline sections; a wider mask (all digits, number words and ordinals, century and era words, months, weekdays, relative-date words); PR-AUC, Brier score, reliability bins, bootstrap interval for the AUC, and a fold-local majority baseline. Original v0 text follows.
Clive Method: present-day versus far-time classifier v0. Target: label year within tolerance of the release year (present-day class).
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
MASK = re.compile(r"\d+|\b(?:one|two|three|four|five|six|seven|eight|nine|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|sixty|seventy|eighty|ninety|\w+teenth|\w+tieth|\w+th|monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|tomorrow|decade|decades|year|years|era|epoch|age)\b|\b(?:century|centuries|millennium|january|february|march|april|may|june|july|august|september|october|november|december|bc|ad|ce)\b|\b(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|twentieth|twenty|thirty|forty|fifty|hundred|thousand|million|billion)\b", re.I)
def text_of(t):
    pg = t["r"].get("wiki_page"); v = wiki.get(pg) if pg else None
    if not v: return None
    secs = re.split(r"^==+\s*([^=\n]+?)\s*==+\s*$", v, flags=re.M); keep = []
    for i in range(1, len(secs) - 1, 2):
        if re.fullmatch(r"(?i)plot|summary|publisher'?s summary|synopsis|part (one|two|three|four|five|six)|episode \d+", secs[i].strip()): keep.append(secs[i + 1])
    v = "\n".join(keep)                                                         # plot sections only; the introduction, infobox, notes and categories are dropped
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
    if not tx or len(tx) < 600: continue
    X.append(tx + " medium_" + t["r"]["media"].lower()); y.append(int(abs(t["f"]["rel"] - t["y"]) <= tol(t["y"]))); g.append(t["fam"])
y = np.array(y); print("rows", len(y), "present-day", int(y.sum()))
pred = np.zeros(len(y), dtype=int); prob = np.zeros(len(y)); cprob = np.zeros(len(y))
for tr, te in GroupKFold(5).split(X, y, g):
    v = TfidfVectorizer(min_df=3, max_df=0.6, sublinear_tf=True); A = v.fit_transform([X[i] for i in tr]); B = v.transform([X[i] for i in te])
    m = LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced").fit(A, y[tr]); prob[te] = m.predict_proba(B)[:, 1]; pred[te] = m.predict(B)
    # calibrated version: the same model with a sigmoid map fitted on inner folds of the training part only (nested), no class weighting
    from sklearn.calibration import CalibratedClassifierCV
    cm = CalibratedClassifierCV(LogisticRegression(C=1.0, max_iter=1000), method="sigmoid", cv=3).fit(A, y[tr]); cprob[te] = cm.predict_proba(B)[:, 1]
acc = float((pred == y).mean()); maj = float(max(y.mean(), 1 - y.mean()))
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
rng = np.random.default_rng(0); bs = []
for _ in range(500):
    ix = rng.integers(0, len(y), len(y))
    if 0 < y[ix].sum() < len(ix): bs.append(roc_auc_score(y[ix], prob[ix]))
bins = [(round(float(lo), 1), int(((prob >= lo) & (prob < lo + 0.2)).sum()), round(float(y[(prob >= lo) & (prob < lo + 0.2)].mean()), 2) if ((prob >= lo) & (prob < lo + 0.2)).any() else None) for lo in (0.0, 0.2, 0.4, 0.6, 0.8)]
cbins = [(round(float(lo), 1), int(((cprob >= lo) & (cprob < lo + 0.1)).sum()), round(float(y[(cprob >= lo) & (cprob < lo + 0.1)].mean()), 2) if ((cprob >= lo) & (cprob < lo + 0.1)).any() else None) for lo in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)]
extra = {"calibrated_brier": round(float(brier_score_loss(y, cprob)), 3), "calibrated_auc": round(float(roc_auc_score(y, cprob)), 3), "calibrated_reliability_bins_lo_n_observed": cbins, "pr_auc": round(float(average_precision_score(y, prob)), 3), "pr_auc_chance": round(float(y.mean()), 3), "brier": round(float(brier_score_loss(y, prob)), 3), "brier_constant_rate": round(float(y.mean() * (1 - y.mean())), 3),
         "auc_95_interval": [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)] if bs else None, "reliability_bins_lo_n_observed": bins, "families": int(len(set(g)))}
out = {"rows": int(len(y)), "present_day": int(y.sum()), "accuracy": round(acc, 3), "majority_baseline": round(maj, 3), "auc": round(float(roc_auc_score(y, prob)), 3) if 0 < y.sum() < len(y) else None,
       "recall_present_day": round(float(pred[y == 1].mean()), 3) if y.sum() else None, "specificity": round(float(1 - pred[y == 0].mean()), 3)}
out.update(extra); json.dump(out, open(OUT + "presentday_v1_summary%s.json" % ("_weak" if WEAK else ""), "w"), indent=1); print(out)
