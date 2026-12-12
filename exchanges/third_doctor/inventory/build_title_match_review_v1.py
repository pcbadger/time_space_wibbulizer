"""Third Doctor gate 2 step: fuzzy title review (research only; proposals, not decisions). Reads source_disposition_draft.csv and data/doctor_03.json.
For every eligible (exact-label) source row without an exact title hit, lists the best fuzzy beat candidates (difflib ratio and token containment). Nothing is matched, no beat edited."""
import csv, json, re, difflib, collections
R = '../../../'
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\(.*?\)', '', s.lower().replace('&', 'and'))).strip()
beats = json.load(open(R + 'data/doctor_03.json'))['beats']
BN = [(b['id'], b['title'], norm(b['title'])) for b in beats]
S = list(csv.DictReader(open('source_disposition_draft.csv', encoding='utf-8')))
out = []; used = set()
for r in S:
    if not r['effective_eligibility'].startswith('eligible') or r['raw_title_match'] != 'unmatched': continue
    n = norm(r['story_title']); toks = set(n.split())
    sc = []
    for bid, bt, bn in BN:
        ratio = difflib.SequenceMatcher(None, n, bn).ratio()
        bt_toks = set(bn.split()); contain = len(toks & bt_toks) / max(1, min(len(toks), len(bt_toks)))
        sc.append((max(ratio, contain * 0.9 if min(len(toks), len(bt_toks)) >= 2 else 0), ratio, contain, bid, bt))
    sc.sort(reverse=True); top = sc[:2]
    best = top[0]
    cls = 'likely same title variant (review)' if best[0] >= 0.9 else ('possible (review)' if best[0] >= 0.75 else 'no close beat title')
    if best[0] >= 0.75: used.add(best[3])
    out.append(dict(source=r['source'], source_id=r['source_id'], csv_row_ordinal=r['csv_row_ordinal'], story_title=r['story_title'],
        best_beat_id=best[3], best_beat_title=best[4], best_score=round(best[0], 3), second_beat_id=top[1][3], second_beat_title=top[1][4], second_score=round(top[1][0], 3),
        review_class=cls, decision='none: proposal only; not matched; not verified'))
with open('title_match_review_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
c = collections.Counter(o['review_class'] for o in out); print(len(out), dict(c), 'distinct beats proposed:', len(used))
for o in out:
    if o['review_class'].startswith('likely'): print(o['source_id'], '|', o['story_title'], '->', o['best_beat_id'], o['best_beat_title'], o['best_score'])
