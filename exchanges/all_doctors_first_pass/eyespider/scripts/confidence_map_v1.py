"""Legacy confidence label -> v2 rating (The Dude 22 Dec 2026, Chas's conditions on PR 137).
One mapping table (docs/eyespider_combined_list/confidence_map_v1.csv). The legacy dateConfidence / locationConfidence labels are never changed.
A beat keeps any v2.dateRating / v2.placeRating already set (editor or correction row, 'none' and 'unknown' included). Otherwise the rating is derived from the legacy label,
with v2.dateRatingBasis / v2.placeRatingBasis recording that it was migrated (a migrated 'none' is not a claim that a fresh lookup took place).
A label with no row in the table is reported, never guessed."""
import csv, os
MAP = os.path.join(os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4)), 'docs', 'eyespider_combined_list', 'confidence_map_v1.csv')
LEVELS = ('high', 'medium', 'low', 'unknown', 'none')
FIELDS = {'date': ('dateConfidence', 'dateStatus', 'dateRating', 'dateRatingBasis'), 'place': ('locationConfidence', 'locationStatus', 'placeRating', 'placeRatingBasis')}

def load_map(path=MAP):
    t = {}
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        assert r['v2 rating'] in LEVELS, r
        k = (r['field'], r['legacy label'])
        assert (k, r['only when status starts with']) not in [(a, s) for a, rows in t.items() for s, _ in rows], 'duplicate mapping row %r' % (r,)
        t.setdefault(k, []).append((r['only when status starts with'], r['v2 rating']))
    for rows in t.values(): rows.sort(key=lambda x: -len(x[0]))   # status-specific rows first
    return t

def derive(table, field, label, status):
    """The v2 rating for a legacy label (and status), or None when the label has no row."""
    for pre, rating in table.get((field, label if label not in (None, '') else '(blank)'), []):
        if str(status or '').startswith(pre): return rating
    return None

def migrate(beats, table=None):
    """Fill blank v2 ratings in place from the legacy labels. Returns (counts, unmapped, kept) where counts[field][rating], unmapped = [(beat id, field, label, status)], kept = explicit ratings left alone."""
    table = table or load_map()
    counts = {f: {} for f in FIELDS}; unmapped = []; kept = {f: 0 for f in FIELDS}
    for b in beats:
        v = b.setdefault('v2', {})
        for f, (lab, st, rk, bk) in FIELDS.items():
            if v.get(rk): v.pop(bk, None); kept[f] += 1; counts[f][v[rk]] = counts[f].get(v[rk], 0) + 1; continue
            r = derive(table, f, b.get(lab), v.get(st))
            if r is None: unmapped.append((b['id'], f, b.get(lab), v.get(st))); continue
            v[rk] = r; v[bk] = "migrated from legacy %s %r (confidence_map_v1.csv); not a fresh lookup" % (lab, b.get(lab) if b.get(lab) not in (None, '') else '(blank)')
            counts[f][r] = counts[f].get(r, 0) + 1
    return counts, unmapped, kept
