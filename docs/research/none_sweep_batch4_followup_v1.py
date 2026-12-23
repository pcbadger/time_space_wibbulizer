"""None sweep batch 4, follow-up (The Dude, 23 Dec 2026). Owner rulings: 19:47 "Wiki is better than placeholder"; 20:28 "A century is a valid range. Don't assume a planet is alien just because you don't recognise it. There are tests."; 20:29 "Also parallel universe is a valid band".
Revisits the fields batch 4 held as proposals or because a page gave only a decade or century:
 1. DATES: a placeholder date whose single-beat story's page gives exactly one decade or century range (and no year outside it) is entered as that range (v2.yearFrom/yearTo, datePrecision range, plotted at the midpoint; 21st-century ranges stop at 2026), rated low.
 2. PLACES: a placeholder place whose page names one clear place is replaced and rated low. A real-world place takes its band from the build guide (Greater London 1, Home Counties 2, England 3, UK 4, Europe 5, Earth 6) and a y that follows the gazetteer pattern for its neighbours; a named world is classed by the guide's evidence rules (human: permanent human presence, band 11; alien: a named non-human species central, or humans only there by accident, band 12; unknown when the evidence is thin, which stays a question: never assumed alien). The class evidence is the TARDIS.wiki page read free through the MediaWiki API on 23 Dec 2026 (one source family, so low is the ceiling). No parallel-universe setting occurs in this batch.
Writes corrections (append-only; reasons start 'Owner rulings (The Dude, 23 Dec 2026 20:28') and updates the decisions, proposals and questions files. Run once from a clean worktree: python3 -I docs/research/none_sweep_batch4_followup_v1.py [--dry]"""
import csv, hashlib, importlib.util, json, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
_s = importlib.util.spec_from_file_location('n4', R + 'none_sweep_batch4_v1.py'); N4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(N4)
DRY = '--dry' in sys.argv
RULING = 'Owner rulings (The Dude, 23 Dec 2026): 19:47 wiki is better than placeholder; 20:28 a century is a valid range and a planet is not alien just because it is not recognised; 20:29 parallel universe is a valid band. None sweep batch 4 follow-up'
def fh(name, lo=0.1, hi=0.84):
    return round(lo + int(hashlib.sha1(name.lower().encode()).hexdigest()[:6], 16) / 0xFFFFFF * (hi - lo), 2)
EARTH = 'Earth \u2014 place not named in the wiki setting field'
# beat id -> (new location, y, basis: why this band). Real places follow the gazetteer's neighbours (Ealing 1.51, Nottingham 3.55, Essex 2.37 / Southend 2.41, Paris 5.19, Rome 5.48, Prague 5.37, Vienna 5.43, Venice 5.4, Egypt 6.11, African rainforest 6.24, India 6.3, Chicago 6.51).
PLACES = {
 'row916': ('Argentia (a densely populated tax-haven planet; human families and mining wealth)', 11 + fh('argentia'), 'human: TARDIS.wiki page describes a densely populated tax haven with wealthy human families (Carlo and Angelo Mazzini), so a permanent human society in known space (band 11)'),
 'P60-DINO-001': ('Kenya, pre-history', 6.2, 'Earth: Kenya, band 6 (Africa; near the African rainforest 6.24)'),
 'P31-0885': ('Greenford, London', 1.52, 'Earth: Greenford is a London suburb in the Borough of Ealing (page category), band 1 beside Ealing 1.51'),
 'P31-0795': ('An Earth colony (not named in the wiki setting field)', 11 + fh('earth colony'), 'human: an Earth colony is a permanent human presence in known space (band 11)'),
 'row937': ('Cumae, Italy, 63 BC', 5.5, 'Earth: Cumae is in Italy (Europe, band 5), just south of Rome 5.48'),
 'row954': ('Lady Juliana (convict ship), Indian Ocean, 1789', 6.4, 'Earth: a ship at sea in the Indian Ocean (Global Earth, band 6)'),
 'row955': ('Strasbourg, France', 5.27, 'Earth: Strasbourg, France (Europe, band 5; east of Paris 5.19)'),
 'P31-1143': ('Ravenna, Italy', 5.43, 'Earth: Ravenna, Italy (Europe, band 5; between Venice 5.4 and Rome 5.48)'),
 'row1611': ('Mistpuddle, England', 3.5, 'Earth: TARDIS.wiki page says Mistpuddle is a village in England (band 3, region not stated so the England middle 3.5)'),
 'P31-1008': (EARTH, 6.5, 'Earth: the setting field says only "Earth" (Global Earth, band 6, as the other generic Earth beats)'),
 'row917': (EARTH, 6.5, 'Earth: the setting field says only "Earth, 1984" (Global Earth, band 6)'),
 'P31-0834': ('Pretoria, Transvaal', 6.28, 'Earth: Pretoria, South Africa (Global Earth, band 6, beside India 6.3)'),
 'P31-0843': ('Africa', 6.24, 'Earth: Africa (Global Earth, band 6; the African rainforest is 6.24)'),
 'P31-0962': ('Nottinghamshire, England', 3.55, 'Earth: Nottinghamshire, England (band 3; Nottingham 3.55)'),
 'P31-1078': ('Shev planet (home of the one-eyed Shev)', 12 + fh('shev planet'), 'alien: TARDIS.wiki says the Shev are a one-eyed non-human species who hunt human visitors; the human Mark Thorne is there only by accident, so band 12 by the guide'),
 'P31-1108': ('Salzburg, Austria', 5.4, 'Earth: Salzburg, Austria (Europe, band 5; Prague 5.37, Vienna 5.43)'),
 'P31-0562': ('Sair (a village on Earth; country not named)', 6.5, 'Earth: TARDIS.wiki says Sair is a village on 15th-century Earth; the country is not stated, so Global Earth (band 6)'),
 'P31-0783': ('Canvey Island, Essex', 2.42, 'Earth: Canvey Island is in Essex (Home Counties, band 2; Essex 2.37, Southend 2.41)'),
 'V2-THIRTE-0010': (EARTH, 6.5, 'Earth: the setting field says only "Earth" (Global Earth, band 6)'),
 'P31-0356': ('Memphis, Tennessee, United States', 6.55, 'Earth: Memphis, Tennessee (Global Earth, band 6, in the Chicago 6.51 to New York 6.47 range)'),
 'P31-0525': ('Bern, Switzerland', 5.3, 'Earth: Bern, Switzerland (Europe, band 5)'),
 'P31-1779': ('Mexico City, Mexico', 6.62, 'Earth: Mexico City (Global Earth, band 6)'),
 'CM01-0469': ('Bohemia', 5.37, 'Earth: Bohemia (Europe, band 5; Prague 5.37)'),
 'P31-0526': ('Crotone, Italy', 5.52, 'Earth: TARDIS.wiki says Crotone is a city in Italy (Europe, band 5, south of Rome 5.48)'),
 'CM25-0035': ('Brideport, United States', 6.5, 'Earth: the setting field says Brideport, United States (Global Earth, band 6)'),
 'V2-THIRTE-0132': ('Judoon prison (an asteroid-like intergalactic facility)', 12 + fh('judoon prison'), 'alien: TARDIS.wiki says the Judoon prison is an intergalactic maximum-security facility resembling an asteroid, with no human link (band 12)'),
 'row1440': ('London \u2014 UNIT Black Archive, under the Tower of London (2022)', 1.4, 'Earth: owner ruling (The Dude, 23 Dec 2026 18:24): the Black Archive is under the Tower of London, the second UNIT HQ, so Greater London (band 1, London 1.4)'),
}
WEAK = {'year-placeholder', 'year-inferred', 'year-interpolated'}
def rng_of(rows):
    out = set(); yrs = set()
    for r in rows:
        for k in ('year ranges stated', 'century ranges stated'):
            for x in (r[k] or '').split(';'):
                if x: lo, hi = x.split('-', 1) if not x.startswith('-') else (None, None); out.add((int(lo), int(hi)))
        for y in (r['years stated'] or '').split(';'):
            if y: yrs.add(int(y))
    return out, yrs
def label_of(lo, hi, st):
    if hi - lo == 9 and lo % 10 == 0: nm = '%ds' % lo
    elif hi - lo == 99 and lo % 100 == 1: nm = '%d%s century' % ((lo - 1) // 100 + 1, 'th')
    else: nm = 'decade/century range'
    return '%d to %d (%s; midpoint)' % (lo, hi, nm)
def main():
    ev = N4.load_evidence(); dec = list(csv.DictReader(open(R + 'none_sweep_batch4_decisions_v1.csv', encoding='utf-8')))
    hdr = list(dec[0].keys()); byk = {(r['beat id'], r['field']): r for r in dec}
    beats = {}; cnt = {}
    import collections
    for fn in N4.FILES:
        bs = json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']
        c = collections.Counter(N4.norm(re.sub(r'\s*\[.*', '', b['title'])) for b in bs)
        for b in bs: beats[b['id']] = (fn, b); cnt[b['id']] = c[N4.norm(re.sub(r'\s*\[.*', '', b['title']))]
    def rows_for(b, med):
        t = N4.norm(re.sub(r'\s*\[.*', '', b['title']))
        return [r for r in ev.get((t, med or ''), []) if r['source'] != 'none'] or [r for (k, m), v in ev.items() if k == t for r in v]
    corr, led = [], []; applied_d = []; applied_p = []
    # 1. dates
    for r in dec:
        if r['field'] != 'date' or r['outcome'] != 'looked' or r['beat id'] not in beats: continue
        fn, b = beats[r['beat id']]
        if b['v2'].get('dateRating') != 'none' or not N4.ph_date(b) or cnt[b['id']] != 1: continue
        g = N4.good_rows(rows_for(b, r['medium']))
        rs, yrs = rng_of(g)
        if len(rs) != 1: continue
        lo, hi = next(iter(rs))
        if any(not (lo <= y <= hi) for y in yrs): continue
        if lo > 2000 and hi > 2026: hi = 2026
        mid = lo / 2 + hi / 2; st = g[0]['setting note'][:150]
        before = '%s %s (%s)' % (b['year'], b['yearLabel'], b['v2'].get('dateStatus'))
        why = '%s: %s gives only the range %d to %d (setting "%s"); a decade or century is a valid range; entered as that range, plotted at the midpoint, one wiki family' % (RULING, g[0]['page'], lo, hi, st)
        vals = [('year', mid), ('yearLabel', label_of(lo, hi, st)), ('v2.dateStatus', 'researched: one wiki page'), ('v2.dateSource', 'Tardis Wiki infobox setting "%s" (range only); entered as a range under the owner rulings of 23 Dec 2026 (none sweep batch 4 follow-up)' % st), ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
        fl = b.get('flags') or []
        if WEAK & set(fl): vals.append(('flags', [x for x in fl if x not in WEAK]))
        for f_, v_ in vals: corr.append([b['id'], f_, json.dumps(v_) if isinstance(v_, (str, list)) else v_, why])
        note = '23 Dec 2026: looked at %s (one source family, rated low); %s; replaces the placeholder date (was %s). Step: sweep (follow-up).' % (g[0]['source'], why, before[:80])
        corr += [[b['id'], 'v2.dateRating', json.dumps('low'), why], [b['id'], 'v2.dateRatingReview', json.dumps(note), why]]
        led.append([b['title'], b['id'], 'date', b['yearLabel'], '%s (range %d to %d)' % (st, lo, hi), g[0]['source'], 'applied in none sweep batch 4 follow-up (placeholder date replaced by a range, rating low)'])
        r.update({'rating': 'low', 'outcome': 'followup_range', 'finding': why[:300], 'step': 'sweep'}); applied_d.append((b['id'], b['title'], lo, hi))
    # 2. places
    props = list(csv.DictReader(open(R + 'none_sweep_batch4_place_proposals_v1.csv', encoding='utf-8')))
    keep = []
    for p in props:
        bid = p['beat id']
        if bid not in PLACES: keep.append(p); continue
        fn, b = beats[bid]; nl, ny, basis = PLACES[bid]
        g = N4.good_rows(rows_for(b, p['medium'])); src = g[0]['source'] if g else 'Tardis Wiki local dump and TARDIS.wiki'
        before = '%s | y=%s' % (b['location'], b['y'])
        why = '%s: %s; the page setting field says "%s"' % (RULING, basis, (g[0]['setting note'] if g else '')[:120])
        for f_, v_ in [('location', nl), ('y', round(ny, 2)), ('v2.locationStatus', 'researched: one wiki page'), ('v2.locationSource', 'Tardis Wiki / TARDIS.wiki setting field and page (one source family); replaces a placeholder place (owner rulings 23 Dec 2026; none sweep batch 4 follow-up)'), ('v2.locationBeforeCorrection', before)]:
            corr.append([bid, f_, json.dumps(v_) if isinstance(v_, str) else v_, why])
        note = '23 Dec 2026: looked at %s (one source family, rated low); %s; replaces the placeholder place (was %s). Step: sweep (follow-up).' % (src, why, before[:70])
        corr += [[bid, 'v2.placeRating', json.dumps('low'), why], [bid, 'v2.placeRatingReview', json.dumps(note), why]]
        led.append([b['title'], bid, 'place', b['location'], why[:200], src, 'applied in none sweep batch 4 follow-up (placeholder place replaced, rating low)'])
        r = byk[(bid, 'place')]; r.update({'rating': 'low', 'outcome': 'followup_place', 'finding': why[:300], 'step': 'sweep'}); applied_p.append((bid, b['title'], nl))
    print('dates applied', len(applied_d), 'places applied', len(applied_p), 'proposals still open', len(keep))
    for x in applied_d: print('  date', x)
    for x in applied_p: print('  place', x)
    if DRY: return
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    with open(R + 'none_sweep_batch4_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=hdr, lineterminator='\n'); w.writeheader(); w.writerows(dec)
    with open(R + 'none_sweep_batch4_place_proposals_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(props[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(keep)
main()
