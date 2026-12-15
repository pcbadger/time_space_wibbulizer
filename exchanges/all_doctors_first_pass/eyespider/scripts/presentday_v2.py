#!/usr/bin/env python3
"""Clive Method: present-day versus far-time classifier v2 (15 Dec 2026, after Chas's 18:00 review of v1: nested family-grouped inner splits with the vectorizer fitted inside every fit, an uncalibrated unweighted model to isolate the effect of calibration, fold-local baselines from outer-training prevalence, family bootstrap, and bins to 1.0)
Clive Method: present-day versus far-time classifier v1 (15 Dec 2026), revised after Chas's 16:43 review: plot sections only (plot, summary, publisher's summary, synopsis, part one to six), no introduction, categories, notes, continuity or timeline sections; a wider mask (all digits, number words and ordinals, century and era words, months, weekdays, relative-date words); PR-AUC, Brier score, reliability bins, bootstrap interval for the AUC, and a fold-local majority baseline. Original v0 text follows.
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
X, y, g = [], [], []
for t in pool:
    if not t["f"]["rel"]: continue
    tx = text_of(t)
    if not tx or len(tx) < 600: continue
    X.append(tx + " medium_" + t["r"]["media"].lower()); y.append(int(abs(t["f"]["rel"] - t["y"]) <= tol(t["y"]))); g.append(t["fam"])
y = np.array(y); g = np.array(g); X = np.array(X, dtype=object); print("rows", len(y), "present-day", int(y.sum()), "families", len(set(g)))
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.pipeline import make_pipeline
def pipe(bal): return make_pipeline(TfidfVectorizer(min_df=3, max_df=0.6, sublinear_tf=True), LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced" if bal else None))
def score(m, Xa): return m.decision_function(Xa)
raw = np.zeros(len(y)); bal = np.zeros(len(y)); cal = np.zeros(len(y)); base = np.zeros(len(y))
for tr, te in GroupKFold(5).split(X, y, g):
    base[te] = y[tr].mean()                                              # fold-local constant: outer-training prevalence
    m0 = pipe(False).fit(X[tr], y[tr]); raw[te] = m0.predict_proba(X[te])[:, 1]
    bal[te] = pipe(True).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    oof = np.zeros(len(tr))                                              # inner family-grouped splits on the outer training part only; vectorizer refitted in each inner fit
    for itr, iva in GroupKFold(3).split(X[tr], y[tr], g[tr]):
        oof[iva] = score(pipe(False).fit(X[tr][itr], y[tr][itr]), X[tr][iva])
    pl = LogisticRegression(C=1e6, max_iter=1000).fit(oof.reshape(-1, 1), y[tr])      # Platt map on out-of-fold scores
    cal[te] = pl.predict_proba(score(m0, X[te]).reshape(-1, 1))[:, 1]
fams = np.array(sorted(set(g))); rng = np.random.default_rng(0); idxf = {f: np.where(g == f)[0] for f in fams}
def boot(fn):
    out = []
    for _ in range(500):
        ix = np.concatenate([idxf[f] for f in rng.choice(fams, len(fams))])
        if 0 < y[ix].sum() < len(ix): out.append(fn(ix))
    return [round(float(np.percentile(out, 2.5)), 3), round(float(np.percentile(out, 97.5)), 3)]
def rel(p): return [(round(float(lo), 1), int(((p >= lo) & (p < lo + 0.1 + (1e-9 if lo > 0.85 else 0))).sum()), (round(float(y[(p >= lo) & (p < lo + 0.1 + (1e-9 if lo > 0.85 else 0))].mean()), 2) if ((p >= lo) & (p < lo + 0.1 + (1e-9 if lo > 0.85 else 0))).any() else None)) for lo in np.arange(0, 1.0, 0.1)]
out = {"rows": int(len(y)), "present_day": int(y.sum()), "families": int(len(fams)),
       "auc": {k: round(float(roc_auc_score(y, v)), 3) for k, v in (("unweighted_uncalibrated", raw), ("balanced", bal), ("calibrated", cal))},
       "auc_95_family_bootstrap_calibrated": boot(lambda ix: roc_auc_score(y[ix], cal[ix])),
       "pr_auc_calibrated": round(float(average_precision_score(y, cal)), 3), "pr_auc_chance": round(float(y.mean()), 3),
       "brier": {k: round(float(brier_score_loss(y, v)), 3) for k, v in (("fold_local_constant", base), ("unweighted_uncalibrated", raw), ("balanced", bal), ("calibrated", cal))},
       "brier_gain_over_constant_95_family_bootstrap": boot(lambda ix: brier_score_loss(y[ix], base[ix]) - brier_score_loss(y[ix], cal[ix])),
       "reliability_bins_lo_n_observed_calibrated": rel(cal), "reliability_bins_lo_n_observed_unweighted_uncalibrated": rel(raw)}
json.dump(out, open(OUT + "presentday_v2_summary%s.json" % ("_weak" if WEAK else ""), "w"), indent=1); print(json.dumps(out))
