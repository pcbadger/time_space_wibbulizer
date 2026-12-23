"""None sweep batch 11, follow-up (The Dude, 23 Dec 2026 20:28 and 20:29): a century is a valid range; do not assume a planet is alien because it is not recognised
(classify by the build guide, the planets list and the wiki page); parallel universe is a valid band (-1, Parallel Earths); pocket universes -2; the Matrix and the TARDIS -3.
Applies, from the held proposals, only the settings that can now be classed. Everything else stays a question."""
import csv, json, os, re, sys, hashlib
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'exchanges', 'all_doctors_first_pass', 'eyespider', 'scripts'))
from gazetteer import place_earth
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
R = os.path.join(ROOT, 'docs', 'research') + os.sep
OWNER = 'Owner rulings (The Dude, 23 Dec 2026): 19:47 wiki is better than placeholder; 20:28 a century is a valid range, do not assume a planet is alien, there are tests; 20:29 parallel universe is a valid band'
def fh(name, lo, hi): return round(lo + int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF * (hi - lo), 2)
def earth(loc, lat, lon, reg): b, y, basis = place_earth(loc, lat, lon, reg); return (loc, b, y, 'class human (Earth); ' + basis)
def parallel(loc, key): return (loc, -1, round(-1 - fh(key, 0.30, 0.60), 2), 'parallel universe: band -1 (Parallel Earths, build guide spatial bands); class unknown/parallel Earth')
def generic_earth(key): return ('Earth \u2014 place not named in the wiki setting field (Earth)', 6, round(6 + fh(key, 0.10, 0.84), 2), 'Earth with no named place: band 6 (global Earth)')
# BT ID -> (location, band, y, basis); only settings the wiki gives as ONE place or ONE universe
PLACE = {
 'BT-006821': ('Loch Crag, Scotland', 4, 4.7, 'Scotland: band 4 (gazetteer entry "scotland"); class human (Earth)'),
 'BT-006829': earth('Cambridgeshire, England', 52.4, 0.1, 'england'),
 'BT-006839': generic_earth('BT-006839'),
 'BT-006900': generic_earth('BT-006900'),
 'BT-007137': generic_earth('BT-007137'),
 'BT-006902': earth('Powell Estate, London', 51.5, -0.1, 'london'),
 'BT-006944': earth('Large Hadron Collider, CERN, Geneva', 46.23, 6.05, 'europe'),
 'BT-006983': earth('Reykjavik, Iceland', 64.15, -21.94, 'europe'),
 'BT-006984': earth('Arctic Base Skywatch-7, the Arctic', 78.0, 15.0, 'world'),
 'BT-006988': earth('United States', 39.8, -98.6, 'world'),
 'BT-006990': earth("St James's Palace, London", 51.504, -0.139, 'london'),
 'BT-007015': earth('Hampstead Heath, London', 51.56, -0.16, 'london'),
 'BT-007032': earth('French Riviera, France', 43.7, 7.25, 'europe'),
 'BT-007034': earth('Pacific Ocean', 0.0, -160.0, 'world'),
 'BT-007043': earth('Zanzibar', -6.16, 39.2, 'world'),
 'BT-007044': earth('The Outback, Australia', -25.0, 134.0, 'world'),
 'BT-007047': earth('Northern Territory, Australia', -19.5, 133.4, 'world'),
 'BT-007051': earth('Hampshire, England', 51.05, -1.3, 'england'),
 'BT-007052': earth('Royal Arsenal, Woolwich, London', 51.49, 0.06, 'london'),
 'BT-007067': earth('Charmouth, Dorset, England', 50.74, -2.9, 'england'),
 'BT-007151': earth('SS Jolly Wanderer, Mediterranean Sea', 35.0, 18.0, 'europe'),
 'BT-007154': earth('Holy Island, Northumberland, England', 55.67, -1.8, 'england'),
 'BT-007155': earth('Manaus, Brazil', -3.12, -60.02, 'world'),
 'BT-007164': earth('Bundaberg, Queensland, Australia', -24.87, 152.35, 'world'),
 'BT-007178': ('Leadworth, England', 3, 3.5, 'England: band 3 (gazetteer entry "england"); Leadworth is a village in England'),
 'BT-007182': ('Leadworth, England', 3, 3.5, 'England: band 3 (gazetteer entry "england"); Leadworth is a village in England'),
 'BT-004469': earth('Verbier Museum of the Impossible, Verbier, Switzerland', 46.1, 7.23, 'europe'),
 'BT-004470': earth('Verbier Museum of the Impossible, Verbier, Switzerland', 46.1, 7.23, 'europe'),
 'BT-007161': ('The Capitol, E-Space', -2, -2.5, 'E-Space (pocket universe): band -2 (build guide), the wiki setting says E Space'),
 'BT-007143': ('The bottle universe (pocket universe)', -2, round(-2 - fh('bottle universe', 0.10, 0.84), 2), 'pocket universe: band -2 (build guide); the wiki setting names the bottle universe'),
 'BT-007189': parallel('London, parallel universe', 'BT-007189'),
 'BT-007191': parallel('Parallel universe', 'BT-007191'),
 'BT-007192': parallel('Peckham, London, parallel universe', 'BT-007192'),
 'BT-007193': parallel('London, parallel universe', 'BT-007193'),
 'BT-007194': parallel('London, parallel universe', 'BT-007194'),
 'BT-007195': parallel('London, parallel universe', 'BT-007195'),
 'BT-007196': parallel('Parallel universe', 'BT-007196'),
 'BT-007198': parallel('The Dome, Great Britain, parallel universe', 'BT-007198'),
 'BT-007250': parallel("Parallel universe (Auld Mortality's universe)", 'BT-007250'),
 'BT-007293': parallel("London, Pete's World (parallel Earth)", 'BT-007293'),
 'BT-007294': parallel("A Zeppelin, Pete's World (parallel Earth)", 'BT-007294'),
 'BT-007297': ("The Matrix and the Valeyard's TARDIS", -3, round(-3 + fh('matrix valeyard', 0.0, 0.84) * -1, 2), 'Vortex and dimensions: band -3 (the Matrix is a dimension, the TARDIS is TARDIS-only travel)'),
 'BT-007298': ("The Matrix and the Valeyard's TARDIS", -3, round(-3 + fh('matrix valeyard', 0.0, 0.84) * -1, 2), 'Vortex and dimensions: band -3 (the Matrix is a dimension, the TARDIS is TARDIS-only travel)'),
 'BT-007309': ('The Matrix', -3, round(-3 + fh('matrix', 0.0, 0.84) * -1, 2), 'Vortex and dimensions: band -3 (the Matrix is a dimension)'),
 'BT-007291': ('Gallifrey', 13, 13.18, 'Gallifrey: band 13 (gazetteer entry "gallifrey"); the wiki setting names Gallifrey and the Needle, both on Gallifrey'),
}
# BT ID -> decade/century range (a century or decade is a valid range): (label, from, to, year)
DATE = {'BT-007188': ('the 2020s', 2020, 2029, 2024.5)}
LOOKED = '23 Dec 2026'
def main():
    props = list(csv.DictReader(open('/home/claude/questions/ns11_proposals.csv', encoding='utf-8')))
    data = {}
    for fn in ('spinoffs', 'variants_apocrypha'):
        x = json.load(open(os.path.join(ROOT, 'data', fn + '.json'))); data[fn] = x if isinstance(x, list) else x['beats']
    byid = {b['id']: b for bs in data.values() for b in bs}
    corr, applied, left, acts = [], {'date': 0, 'place': 0}, [], {}
    for r in props:
        k = list(r.keys()); field = r['field']; bt = r['BT ID']; bid = r['beat id']; b = byid[bid]
        if field == 'place' and bt in PLACE and (not b['location'].lower().startswith('unknown location (inferred')): left.append(r); continue
        if field == 'place' and bt in PLACE and PLACE[bt]:
            loc, band, y, basis = PLACE[bt]
            why = '%s: %s' % (OWNER, r[k[6]][:120])
            note = '%s: looked at %s (follow-up after the 20:28 rulings; one source family, so low is the ceiling); %s. Owner rulings (The Dude, 23 Dec 2026: "Wiki is better than placeholder"; "Don\'t assume a planet is alien just because you don\'t recognise it. There are tests."; "parallel universe is a valid band"): the stored place was a placeholder, so "%s" is applied and rated low. Classed from the wiki setting and the build guide: %s (band %d, y %s). The previous placeholder is kept in v2.locationBeforeCorrection.' % (LOOKED, r['wikis'], r[k[6]], loc, basis, band, y)
            corr += [[bid, 'location', json.dumps(loc), why], [bid, 'y', json.dumps(y), why], [bid, 'v2.locationBeforeCorrection', json.dumps(b['location']), why], [bid, 'v2.locationStatus', json.dumps('ruling'), why], [bid, 'v2.placeRating', json.dumps('low'), why], [bid, 'v2.placeRatingReview', json.dumps(note), why]]
            applied['place'] += 1; acts[(bid, 'place')] = {'location': loc, 'band': band, 'y': y, 'matched': basis}
        elif field == 'date' and bt in DATE and b['yearLabel'] and 'inferred' in b['yearLabel']:
            lab, f, t, y = DATE[bt]
            why = '%s: %s' % (OWNER, r[k[6]][:120])
            yl = '%s range %d to %d (Tardis Wiki and TARDIS.wiki setting; owner ruling: a century or decade is a valid range)' % (lab, f, t)
            note = '%s: looked at %s (follow-up after the 20:28 rulings; one source family, so low is the ceiling); %s. Owner rulings (The Dude, 23 Dec 2026: "Wiki is better than placeholder"; "A century is a valid range"): the stored date was a placeholder, so %s (%d to %d) is applied as a range, plotted at the midpoint, and rated low. The previous placeholder is kept in v2.yearBeforeCorrection.' % (LOOKED, r['wikis'], r[k[6]], lab, f, t)
            corr += [[bid, 'year', json.dumps(y), why], [bid, 'yearLabel', json.dumps(yl), why], [bid, 'v2.yearBeforeCorrection', json.dumps(b['yearLabel']), why], [bid, 'v2.dateStatus', json.dumps('ruling'), why], [bid, 'v2.yearFrom', json.dumps(f), why], [bid, 'v2.yearTo', json.dumps(t), why], [bid, 'v2.datePrecision', json.dumps('range'), why], [bid, 'v2.dateRating', json.dumps('low'), why], [bid, 'v2.dateRatingReview', json.dumps(note), why]]
            applied['date'] += 1; acts[(bid, 'date')] = {'year': y, 'from': f, 'to': t, 'label': lab}
        else: left.append(r)
    if '--apply' in sys.argv:
        with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
        dp = R + 'none_sweep_batch11_decisions_v1.csv'
        rows = list(csv.reader(open(dp, encoding='utf-8'))); hd = rows[0]; oi, ri, ai = hd.index('outcome'), hd.index('rating (after)'), hd.index('applied value')
        for row in rows[1:]:
            a = acts.get((row[0], row[4]))
            if a: row[oi], row[ri], row[ai] = 'applied', 'low', json.dumps(a)
        with open(dp, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
        with open(R + 'none_sweep_batch11_followup_left_v1.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(list(props[0].keys())); w.writerows([[r[h] for h in props[0].keys()] for r in left])
    print(applied, 'left', len(left))
if __name__ == '__main__': main()
