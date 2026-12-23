"""None sweep batch 1, follow-up (The Dude, 23 Dec 2026 20:28 and 20:29): "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests." and "Also parallel universe is a valid band".
Applies, over inferred placeholders and rated low (one wiki family), the rows batch 1 had held that these rulings settle: century and consecutive-year ranges, and places the build guide's classes can place (human colony band 11, alien band 12, solar-system bodies, Earth, parallel Earths band -1, the TARDIS band -3, Gallifrey band 13). Unnamed or unlisted worlds stay unclassified (never assumed alien).
Run once from the worktree after a build; appends corrections and rewrites the decisions file. Companion to none_sweep_batch1_v1.py."""
import csv, json, os, re, sys, hashlib
ROOT = os.environ.get('GL_REPO') or os.getcwd()
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
TAG = 'None sweep batch 1'
RULING = 'None sweep batch 1 follow-up (The Dude, 23 Dec 2026 20:28: "A century is a valid range. Don\'t assume a planet is alien just because you don\'t recognise it. There are tests."; 20:29: "parallel universe is a valid band"; 19:47: wiki is better than placeholder)'
def fh(name, lo=0.1, hi=0.84):
    return round(lo + int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF * (hi - lo), 2)
# date: bt -> (plotting year, from, to, label, basis)
DATE = {
 'BT-000344': (1877.28, None, None, '10-12 April 1877 CE', 'infobox setting "Pretoria, Transvaal, 10-12 April 1877"'),
 'BT-000822': (2000.5, 1901, 2100, 'the 20th and 21st centuries', 'centuries 20 and 21 stated on the page'),
 'BT-001200': (2550.5, 2501, 2600, 'the 26th century', 'infobox setting "26th century"'),
 'BT-001209': (1950.5, 1901, 2000, 'the 20th century', 'infobox setting "Earth, 20th century"'),
 'BT-001265': (2050.5, 2001, 2100, 'the 21st century', 'infobox setting "21st century"'),
 'BT-006701': (2023.0, None, None, '2023 CE', 'infobox setting "London, 2023"'),
}
# place: bt -> (location text, y, class and basis)
PLACE = {
 'BT-000542': ('Inside the TARDIS', -3.12, 'the TARDIS: band -3 (vortex and dimensions), median of the 33 beats already placed in the TARDIS', 'infobox setting "The Doctor\'s TARDIS"'),
 'BT-000605': ('Gallifrey', 13.18, 'Gallifrey: band 13 (gazetteer)', 'infobox setting "Post-War universe; Gallifrey"'),
 'BT-000633': ('Earth \u2014 place not named in the wiki setting field', 6.35, 'generic Earth: band 6, median of the 299 beats already placed on Earth in that band', 'infobox setting "Earth"'),
 'BT-006803': ('Earth \u2014 place not named in the wiki setting field', 6.35, 'generic Earth: band 6, median of the 299 beats already placed on Earth in that band', 'infobox setting "Earth"'),
 'BT-000660': ('Earth \u2014 an unnamed nation', 6.35, 'generic Earth: band 6, median of the 299 beats already placed on Earth in that band', 'infobox setting "An unnamed nation, Earth, the 20th century"'),
 'BT-000799': ('Tiestus \u2014 a 22nd-century human colony', round(11 + fh('tiestus'), 2), 'human colony (TARDIS.wiki page for Tiestus: a 22nd-century human colony): human, band 11, name-hash fraction', 'infobox setting "Tiestus, July 2114"'),
 'BT-000800': ('Tiestus \u2014 a 22nd-century human colony', round(11 + fh('tiestus'), 2), 'human colony (TARDIS.wiki page for Tiestus: a 22nd-century human colony): human, band 11, name-hash fraction', 'infobox setting "Tiestus, July 2114"'),
 'BT-001176': ('Frenko Bazaar \u2014 an alien intergalactic trading post', round(12 + fh('frenko bazaar'), 2), 'alien (TARDIS.wiki page for the Frenko Bazaar: an alien intergalactic trading post, no human link): alien, band 12, name-hash fraction', 'infobox setting "Frenko Bazaar"'),
 'BT-001203': ('Space Station Artemis \u2014 Saturn system', 10.3, 'solar-system body: Saturn system, band 10 (TARDIS.wiki page for Space Station Artemis: in the Saturn system, human natives)', 'infobox setting "Space Station Artemis, early 22nd century"'),
 'BT-001238': ('Parallel Earth \u2014 simulated England, 1963 (alternate reality)', -0.51, 'parallel Earth: band -1, median of the 12 beats already placed in that band', 'infobox setting "Simulated Earth, 1963; England, 1963, Alternate reality"'),
 'BT-001239': ('Parallel Earth \u2014 simulated England, June 1963 (alternate reality)', -0.51, 'parallel Earth: band -1, median of the 12 beats already placed in that band', 'infobox setting "Simulated Earth, 1963; England, June, 1963, Alternate reality"'),
 'BT-001240': ('Parallel Earth \u2014 England, 1963 (alternate reality)', -0.51, 'parallel Earth: band -1, median of the 12 beats already placed in that band', 'infobox setting "England, 1963, Alternate reality"'),
 'BT-006755': ('Pacifico Del Rio \u2014 Baby Station Beta', 11.33, 'human (gazetteer: Pacifico Del Rio, planets list type human): band 11', 'infobox setting "Baby Station Beta, Pacifico Del Rio, 21506"'),
 'BT-006760': ('Copenhagen, Denmark and the Faroe Islands', 5.35, 'Europe: band 5 (gazetteer, Copenhagen)', 'infobox setting "Copenhagen and the Faroe Islands, June 19th century"'),
}
def load():
    B = {}
    for fn in sorted(os.listdir(ROOT + '/data')):
        if fn.endswith('.json') and fn != 'manifest.json':
            for b in json.load(open(ROOT + '/data/' + fn, encoding='utf-8'))['beats']: B[b['id']] = b
    return B
def main():
    B = load(); BT = {}
    for b in B.values(): BT.setdefault((b.get('v2') or {}).get('btId') or b.get('btId'), []).append(b)
    dec = list(csv.DictReader(open(R + 'none_sweep_batch1_decisions_v1.csv', encoding='utf-8')))
    hdr = list(dec[0].keys()); corr = []; n = {'date': 0, 'place': 0}
    for r in dec:
        field, bt = r['field'], r['BT ID']
        if r['flag'] == 'applied' or 'doctor mismatch' in r['flag']: continue
        tab = DATE if field == 'date' else PLACE
        if bt not in tab: continue
        b = B[r['beat id']]; v = b['v2']; add = []
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        why = RULING + '; ' + r['finding'][:160]
        if field == 'date':
            yr, a, z, lab, basis = tab[bt]
            newlab = '%s (TARDIS.wiki %s%s)' % (lab, basis, '; range %d to %d, midpoint %s' % (a, z, yr) if a else '')
            add += [['year', yr], ['yearLabel', newlab], ['v2.yearBeforeCorrection', b.get('yearLabel')], ['v2.dateStatus', 'wiki: owner ruling "wiki is better than placeholder" (The Dude 23 Dec 2026)']]
            if a: add += [['v2.yearFrom', a], ['v2.yearTo', z], ['v2.datePrecision', 'range']]
            what = 'the stored inferred date (%s) is replaced by %s' % ((b.get('yearLabel') or '')[:40], newlab)
        else:
            loc, y, cls, basis = tab[bt]
            add += [['location', loc], ['v2.locationBeforeCorrection', b.get('location')], ['y', y], ['v2.locationStatus', 'wiki: owner ruling "wiki is better than placeholder" (The Dude 23 Dec 2026); class by the build guide, not assumed']]
            what = 'the stored inferred place (%s) is replaced by %s, y %s (%s)' % ((b.get('location') or '')[:40], loc, y, cls)
        note = '23 Dec 2026: looked at TARDIS.wiki and the Tardis Wiki local dump (one source family, so low is the most it can give); %s; applied under the owner rulings "wiki is better than placeholder" (19:47), "a century is a valid range; don\'t assume a planet is alien" (20:28) and "parallel universe is a valid band" (20:29). The earlier value is kept in the before-correction field. Step: none sweep (wikis).' % what
        add += [[k, 'low'], [k + 'Review', note]]
        for f, val in add: corr.append([r['beat id'], f, json.dumps(val), RULING if f == add[0][0] else RULING])
        r['rating'] = 'low'; r['flag'] = 'applied'; r['finding'] = 'page value applied over an inferred placeholder (owner rulings 23 Dec 2026 19:47 and 20:28): ' + r['finding'].split('; our stored')[0]; n[field] += 1
    # corrections reasons must start with the batch tag so the test sees them as this batch's
    corr = [[a, b, c, TAG + ' follow-up: ' + d] for a, b, c, d in corr]
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'none_sweep_batch1_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=hdr, lineterminator='\n'); w.writeheader(); w.writerows(dec)
    print(n, len(corr), 'correction rows')
if __name__ == '__main__': main()
