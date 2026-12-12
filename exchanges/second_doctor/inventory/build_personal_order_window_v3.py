"""Personal order window v3 = v1 (v2 untouched) + bands for unplaced rows (The Dude 23:31: proceed). v1 and v2 untouched. Windows still constrain PERSONAL ORDER only, order inside a band is NOT exact, never re-sorted by date. Band kinds: logical (follows from named companions); owner-approved assumption (TV Comic print-date bearing against the TV transmission run; unspecific Second Doctor era band). TV transmission dates as independently checked by Chas (7638808499) against sixtiescity.net, tardis wiki list and thetvdb: Power 5 Nov to 10 Dec 1966; Highlanders 17 Dec 1966 to 7 Jan 1967 (Jamie joins at end); Faceless Ones 8 Apr to 13 May 1967 (Ben and Polly leave); Evil 20 May to 1 Jul 1967 (Victoria joins at end); Fury 16 Mar to 20 Apr 1968 (Victoria leaves); Wheel 27 Apr to 1 Jun 1968 (Zoe joins at end); War Games 19 Apr to 21 Jun 1969. Transition serials are not exact cohort boundaries; print dates are bearings only. v2 used a wrong Fury end date (16 Mar 1968) from memory; corrected here. Research only."""
import csv, re, collections, datetime
W = list(csv.DictReader(open('personal_order_window_v1.csv', encoding='utf-8')))
P = {x['source_id']: x for x in csv.DictReader(open('proxy_year_v5.csv', encoding='utf-8-sig'))}
def tvc_band(i):
    p = P.get(i, {}); b = p.get('proxy_basis', ''); m = re.search(r'about (\d{4})-(\d{2})-(\d{2})', b)
    if m:
        d = datetime.date(int(m[1]), int(m[2]), int(m[3]))
        if d <= datetime.date(1967, 1, 7): return 'A to B boundary (Jamie joins at the end of The Highlanders, 7 Jan 1967)', 'derived cover date %s' % d
        if d <= datetime.date(1967, 5, 13): return 'B Ben, Polly and Jamie', 'derived cover date %s' % d
        if d <= datetime.date(1967, 7, 1): return 'C to D Jamie alone then Jamie and Victoria', 'derived cover date %s' % d
        if d <= datetime.date(1968, 4, 20): return 'D Jamie and Victoria', 'derived cover date %s' % d
        if d <= datetime.date(1968, 6, 1): return 'D to E boundary (Zoe joins at the end of The Wheel in Space, 1 Jun 1968)', 'derived cover date %s' % d
        return 'E Jamie and Zoe', 'derived cover date %s' % d
    y = p.get('proxy_year', '')
    return {'1967': ('B to D (Ben and Polly leave in 1967; Victoria joins mid 1967)', 'cover year 1967 only'), '1968': ('D to E', 'cover year 1968 only'), '1969': ('E Jamie and Zoe', 'cover year 1969 only')}.get(y, ('', 'no usable print date'))
out = []; cnt = collections.Counter()
for w in W:
    w = dict(w); r = w['unplaced_reason']; i = w['source_id']
    w['band_v2'] = ''; w['band_kind'] = ''; w['band_basis'] = ''
    if w['cohort_window'].startswith('unplaced'):
        if 'TV Comic' in r:
            b, why = tvc_band(i); w['band_v2'] = b; w['band_kind'] = 'owner-approved assumption (print-date bearing)'; w['band_basis'] = why + '; TV Comic strips tend to follow the TV line-up of the time'
        elif 'only Jamie' in r:
            w['band_v2'] = 'B to E Jamie era (The Highlanders to The War Games)'; w['band_kind'] = 'logical'; w['band_basis'] = 'only Jamie named'
        elif 'conflict' in r:
            w['band_v2'] = 'B to D (Polly named in one source, Victoria in another)'; w['band_kind'] = 'logical (conflict kept)'; w['band_basis'] = r
        elif 'no named' in r:
            w['band_v2'] = 'Second Doctor era, unspecific (any window)'; w['band_kind'] = 'owner-approved assumption (unspecific band)'; w['band_basis'] = 'no companion named in any file'
        cnt[w['band_kind'].split(' (')[0]] += 1
    else:
        w['band_v2'] = w['cohort_window']; w['band_kind'] = 'from v1'; w['band_basis'] = 'unchanged from v1'
    out.append(w)
with open('personal_order_window_v3.csv', 'w', encoding='utf-8', newline='') as f:
    x = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); x.writeheader(); x.writerows(out)
assert len(out) == 168 and all(o['band_v2'] for o in out)
print(dict(cnt), collections.Counter(o['band_v2'][:22] for o in out))
