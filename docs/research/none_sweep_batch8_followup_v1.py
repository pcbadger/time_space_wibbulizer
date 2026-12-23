"""None sweep batch 8, follow-up (The Dude, 23 Dec 2026). Owner rulings: 19:47 "Wiki is better than placeholder"; 20:28 "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests."; 20:29 "Also parallel universe is a valid band".
What it does for the Ninth and Twelfth Doctor files: (1) a century or decade the wiki gives for a placeholder date is entered as a range (plotted at the midpoint), rated low; (2) a placeholder place whose wiki setting names one place that the gazetteer or the build guide bands (a planet in the planets list, the TARDIS, Earth, England, London, a parallel universe) is replaced, rated low. A planet the planets list, planet_clues_v1.csv and the Tardis Wiki dump cannot class stays a question with class unknown: nothing is assumed alien.
Run once from the batch 8 worktree after the batch script: python3 -I docs/research/none_sweep_batch8_followup_v1.py"""
import csv, json, os, re
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
TAG = 'None sweep batch 8, Ninth and Twelfth Doctors'
OWN = 'Owner rulings (The Dude, 23 Dec 2026): 19:47 wiki is better than placeholder; 20:28 a century is a valid range, no planet is assumed alien; 20:29 parallel universe is a valid band'
BEATS = {}
for fn in ('doctor_09', 'doctor_12'):
    for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']: BEATS[b['id']] = b
BT = {(b.get('btId') or b['v2'].get('btId')): b for b in BEATS.values()}
# date ranges: beat id -> (from, to, label, wiki setting)
DATES = {
 'GL01-0069': (1701, 1800, '1701 to 1800 (18th century; midpoint)', 'England, 18th century'),
 'V2-TWELFT-0141': (1701, 1800, '1701 to 1800 (18th century; midpoint)', 'England, 18th century'),
 'V2-TWELFT-0231': (1980, 1989, '1980 to 1989 (1980s; midpoint)', 'October, 1980s'),
 'CM22-0008': (5101, 5200, '5101 to 5200 (52nd century; midpoint)', "The Doctor's TARDIS, Stormcage Containment Facility, 52nd century"),
}
EARTH = 'Earth \u2014 place not named in the wiki setting field (Earth)'
# places: BT id -> (new wording, y, class or basis)
PLACES = {
 'BT-004651': ('Golgauth (planet)', 12.24, 'Golgauth: planets list type alien (Tardis Wiki natives: the Overcaste), gazetteer band 12'),
 'BT-004532': ('Oblivion (planet)', 12.18, 'Oblivion: planets list type alien (Tardis Wiki natives: Oblivioners), gazetteer band 12'),
 'BT-004533': ('Oblivion (planet)', 12.18, 'Oblivion: planets list type alien (Tardis Wiki natives: Oblivioners), gazetteer band 12'),
 'BT-004640': ('The TARDIS', -3.91, 'TARDIS-only setting: band -3 (build guide: vortex and dimensions, including TARDIS-only travel)'),
 'BT-002055': ('The TARDIS (the Memory TARDIS)', -3.91, 'TARDIS-only setting: band -3 (build guide)'),
 'BT-002056': ('The TARDIS (the Memory TARDIS)', -3.91, 'TARDIS-only setting: band -3 (build guide)'),
 'BT-004691': (EARTH, 6.78, 'Earth only: band 6 (global Earth)'),
 'BT-006369': (EARTH, 6.78, 'Earth only: band 6 (global Earth)'),
 'BT-004812': ('Greater London \u2014 London (the wiki setting field names only London)', 1.4, 'London only: gazetteer band 1'),
 'BT-006287': ('England (the wiki setting field names only England)', 3.5, 'England only: gazetteer band 3'),
 'BT-006288': ('England (the wiki setting field names only England)', 3.5, 'England only: gazetteer band 3'),
 'BT-006365': ('Parallel universe \u2014 forest (the wiki setting field: forest, parallel universe)', -0.51, 'parallel universe: a valid band (owner ruling 20:29), band -1 (parallel Earths and universes)'),
}
def src_of(b):
    return 'TARDIS.wiki' if 'TARDIS.wiki' in (b['v2'].get('dateRatingReview') or b['v2'].get('placeRatingReview') or '') else 'Tardis Wiki (local dump)'
def build():
    corr, dec_upd, audit = [], {}, []
    flags = {}
    for bid, (lo, hi, label, st) in DATES.items():
        b = BEATS[bid]; v = b['v2']; mid = lo / 2 + hi / 2; src = src_of(b)
        reason = '%s (%s): the wiki setting field "%s" gives only a %s, which is a valid range; entered as %d to %d and plotted at the midpoint, rated low (one wiki family)' % (TAG, OWN, st, 'decade' if hi - lo < 50 else 'century', lo, hi)
        note = '23 Dec 2026: looked at %s (rated low, one source family); the stored date (%s) was an inferred placeholder, so it is replaced (owner ruling 20:28: a century is a valid range): the wiki setting field "%s" gives %d to %d; the old label is kept in v2.yearBeforeCorrection and the year is plotted at the midpoint. Second wiki not re-checked (Composio wallet empty). Step: sweep.' % (src, b['yearLabel'], st, lo, hi)
        corr += [[bid, 'year', json.dumps(mid), reason], [bid, 'yearLabel', json.dumps(label), reason], [bid, 'v2.yearBeforeCorrection', json.dumps(b['yearLabel']), reason],
                 [bid, 'v2.yearFrom', lo, reason], [bid, 'v2.yearTo', hi, reason], [bid, 'v2.datePrecision', json.dumps('range'), reason],
                 [bid, 'v2.dateStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.dateSource', json.dumps('%s setting field "%s" (range; owner ruling 23 Dec 2026 20:28)' % (src, st)), reason],
                 [bid, 'v2.dateRating', json.dumps('low'), reason], [bid, 'v2.dateRatingReview', json.dumps(note), reason]]
        flags.setdefault(bid, set()).update(('year-placeholder', 'year-inferred'))
        dec_upd[(bid, 'date')] = ['low', src, 'the stored value is a placeholder; the wiki setting field "%s" gives %d to %d, a valid range (owner ruling 20:28), so it is replaced by the range, plotted at the midpoint' % (st, lo, hi), 'replaced']
        audit.append([b['title'], bid, 'date', '%s: %s' % (src, st), 'second wiki not re-checked (Composio wallet empty; the local dump has no setting field for this page)', 'first wiki only; low is the ceiling'])
    for btid, (loc, y, basis) in PLACES.items():
        b = BT[btid]; bid = b['id']; v = b['v2']; src = src_of(b)
        assert re.search(r'inferred|placeholder|typical', b['location']), (bid, b['location'])
        reason = '%s (%s): %s; the setting names one place only' % (TAG, OWN, basis)
        note = '23 Dec 2026: looked at %s (rated low, one source family); the stored place (%s) was a placeholder, so it is replaced (owner rulings: wiki is better than placeholder; planets are classed by the planets list and the build guide, never assumed alien): %s; the old wording is kept in v2.locationBeforeCorrection and the spatial band follows the new place. Step: sweep.' % (src, b['location'], basis)
        corr += [[bid, 'location', json.dumps(loc), reason], [bid, 'y', json.dumps(y), reason], [bid, 'v2.locationBeforeCorrection', json.dumps(b['location']), reason],
                 [bid, 'v2.locationStatus', json.dumps('researched: one wiki page'), reason], [bid, 'v2.locationSource', json.dumps('%s setting field; %s' % (src, basis)), reason],
                 [bid, 'v2.placeRating', json.dumps('low'), reason], [bid, 'v2.placeRatingReview', json.dumps(note), reason]]
        flags.setdefault(bid, set()).add('placeholder-location')
        dec_upd[(bid, 'place')] = ['low', src, 'the stored place is a placeholder; the wiki setting names one place only (%s): %s' % (loc, basis), 'replaced']
        audit.append([b['title'], bid, 'place', '%s: %s' % (src, loc), 'second wiki not re-checked (Composio wallet empty)', 'first wiki only; low is the ceiling'])
    for bid, rm in flags.items():
        fl = BEATS[bid].get('flags') or []
        if rm & set(fl): corr.append([bid, 'flags', json.dumps([x for x in fl if x not in rm]), '%s (%s): placeholder flags cleared' % (TAG, OWN)])
    return corr, dec_upd, audit
if __name__ == '__main__':
    corr, dec_upd, audit = build()
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'none_sweep_batch8_decisions_v1.csv'
    rows = list(csv.reader(open(p, encoding='utf-8'))); hdr = rows[0]
    for r in rows[1:]:
        u = dec_upd.get((r[0], r[3]))
        if u: r[5], r[6], r[8], r[9] = u[0], u[1], u[2], u[3]
    with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
    with open(R + 'none_sweep_batch8_twowiki_audit_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(audit)
    print(len(DATES), 'date ranges,', len(PLACES), 'places,', len(corr), 'correction rows')
