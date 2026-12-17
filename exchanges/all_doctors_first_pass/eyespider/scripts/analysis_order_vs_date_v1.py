"""Order-versus-date analysis and the present-day interpolation funnel (Clive, 16 Dec 2026).
Reproduces numbers quoted to The Dude on 16 Dec 2026 (23:14 to 23:25). Read-only: writes nothing but CSVs to --out.
Run from the repo root:  python3 -I exchanges/all_doctors_first_pass/eyespider/scripts/analysis_order_vs_date_v1.py backwards
                         python3 -I .../analysis_order_vs_date_v1.py funnel --review PATH/broad_class_review_v1.csv --out DIR
The review CSV is the PR 72 broad-class output (scripts/broad_class_v1.py on PR 72's branch); it is not on PR 74's branch,
so give its path. Without it, only `backwards` runs."""
import argparse, csv, glob, json, collections, os

def load():
    B = {}
    for f in sorted(glob.glob('data/*.json')):
        if f.endswith('manifest.json'): continue
        d = json.load(open(f)); d = d['beats'] if isinstance(d, dict) else d
        for b in d: B.setdefault(b['id'], b)
    return B

def num(x):
    try: return float(x)
    except Exception: return None

WEAK = ('inferred', 'interpolated', 'placeholder', 'matched', 'pass 2 fuzzy')
def good_date(b):
    """A date that may serve as an anchor: stored status is not weak and the label carries no weak marker."""
    st = str(b['v2'].get('dateStatus') or '').strip().lower()
    lab = str(b.get('yearLabel') or '').lower()
    return not st.startswith(WEAK) and not any(w in lab for w in ('midpoint', 'inferred', 'placed', 'placeholder'))

def backwards(B):
    """Consecutive TV beats by mainlineOrder whose calendar year runs backwards."""
    tv = sorted(((num(b.get("mainlineOrder")), b) for b in B.values()
                if b['v2'].get('media') == 'TV' and num(b.get('mainlineOrder')) is not None and num(b.get('year')) is not None and abs(num(b["year"])) < 1e7), key=lambda t: t[0])
    n = 0
    for (o1, a), (o2, b) in zip(tv, tv[1:]):
        if num(b['year']) < num(a['year']):
            n += 1; print('%-40s %-10s -> %-40s %s' % (a['title'][:40], a['year'], b['title'][:40], b['year']))
    print('TV beats with mainlineOrder:', len(tv), '| consecutive pairs running backwards in date:', n)
    print('beats with mainlineOrder at all:', sum(num(b.get('mainlineOrder')) is not None for b in B.values()))

def funnel(B, review, out, max_gap=3.0, tol=3.0):
    """Present-day Earth interpolation. Classes earth/present, earth/future, space/present from the PR 72 review CSV.
    Anchors: TV beats (media TV, year 1963-2030, a good date: never a weak or interpolated one, so no chaining) of the same Doctor group, by v2.masterOrder. Linear between the nearest
    anchor before and after. Safe = gap <= max_gap years and the current year within tol years of the bracket."""
    rev = list(csv.DictReader(open(review, encoding='utf-8-sig')))
    target = [r for r in rev if (r['setting'], r['era']) in (('earth', 'present'), ('earth', 'future'), ('space', 'present'))]
    anch = collections.defaultdict(list)
    for b in B.values():
        v = b['v2']; y = num(b.get('year')); o = num(v.get('masterOrder'))
        if v.get('media') == 'TV' and y is not None and o is not None and 1963 <= y <= 2030 and good_date(b):
            anch[v['masterGroup']].append((o, y, b['title'][:30]))
    for g in anch: anch[g].sort()
    rows, skip = [], collections.Counter()
    for r in target:
        b = B[r['beat id']]; v = b['v2']; g = v.get('masterGroup'); o = num(v.get('masterOrder'))
        if o is None or g not in anch: skip['no group or order'] += 1; continue
        prev = [a for a in anch[g] if a[0] < o]; nxt = [a for a in anch[g] if a[0] > o]
        if not prev or not nxt: skip['one-sided'] += 1; continue
        p, n = prev[-1], nxt[0]
        if n[1] < p[1] - 0.01: skip['anchors out of order'] += 1; continue
        y = round(p[1] + (o - p[0]) / (n[0] - p[0]) * (n[1] - p[1]), 2)
        rows.append([r['beat id'], g, b['title'][:34], r['setting'] + '/' + r['era'], b.get('year'), y, p[2], p[1], n[2], n[1], round(n[1] - p[1], 2)])
    safe = []
    for r in rows:
        c = num(r[4]); lo, hi = r[7], r[9]
        if c is not None and not (lo - tol <= c <= hi + tol): continue      # cross-era misfire
        if r[10] > max_gap: continue                                         # anchors too far apart
        safe.append(r)
    print('candidates', len(target), '| proposals', len(rows), '| safe', len(safe), '| skipped', dict(skip))
    os.makedirs(out, exist_ok=True)
    hdr = ['beat id', 'group', 'title', 'class', 'current year', 'proposed year', 'prev TV', 'prev year', 'next TV', 'next year', 'gap years']
    for name, data in (('present_day_interp_proposal.csv', rows), ('present_day_interp_ok.csv', safe)):
        with open(os.path.join(out, name), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(data)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['backwards', 'funnel'])
    ap.add_argument('--review'); ap.add_argument('--out', default='/tmp/analysis_out')
    a = ap.parse_args(); B = load()
    backwards(B) if a.cmd == 'backwards' else funnel(B, a.review, a.out)
