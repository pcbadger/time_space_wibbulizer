"""Bulk revision v3 (Chas review of PR30, aa817c8). Run from repo root: python3 exchanges/all_doctors_first_pass/build_first_pass_v3.py
Changes vs v1/v2:
1 every source row kept (no title dedupe, no silent drops); `disposition` column keyed doctor+medium+source_id: new_candidate | matches_existing_beat | same_title_other_source (alias or distinct work, not counted as new beat)
2 War/Fugitive have no existing file: location/y/year left UNKNOWN (blank) instead of false medians
3 keyword and median are leads / graphical placeholders only (flags keyword-lead, placeholder-location)
4 timeline dates: original text and source kept in timeline_date_text; only plain single years/dates are 'exact'; c./Before/After/Between/Early/Late/ranges/wildcards/'or' are approximate (year_approx, flag timeline-date-approx); SOURCE? checked on the entry and following 2 lines; 19XX held; row confidence NOT upgraded
5 participation_hold, split_candidate fields present (blank until set); transit default flagged unverified"""
import csv, re, collections, sys
sys.argv = ['x']; exec(open('exchanges/all_doctors_first_pass/build_first_pass_v1.py').read().split("H = ['doctor'")[0])
OUT = 'exchanges/all_doctors_first_pass/'
MED = {'audio': 'AUDIO', 'prose': 'PROSE', 'comics': 'COMIC', 'games': 'GAME'}
GENERIC = {'christmasspecial'}
lines = open(OUT + 'theory_timeline_extract_v1.txt', encoding='utf-8').read().split('\n'); ents = {}
for i, l in enumerate(lines):
    m = re.match(r'^(.*?) - (TV|AUDIO|PROSE|COMIC|WC|HOMEVID|GAME)[A-Z]*: (.+?)(?: / .*)?$', l)
    if m:
        ctx = ' '.join(lines[i:i + 3])
        ents.setdefault((norm(m.group(3)), m.group(2)), []).append((m.group(1).strip(), 'SOURCE?' in ctx))
def parse(d):
    t = d.replace(',', '')
    if re.search(r'Segment|End of the|Mid-XX|^XX|[A-Za-z]{4,}$', t.strip()) and not re.search(r'\d', t): return None
    if re.search(r'Segment|End of the|Palaeo|Pleisto|Cretac|Ancient|After-universe|few million', d): return None
    if re.search(r'\b19XX\b', t): return 'hold-19XX'
    bc = bool(re.search(r'\bBC\b', t)); approx = bool(re.search(r'\b(c\.|Before|After|Between|Early|Late|Mid|or)\b|c\.|-|XX|\?', t))
    m = re.search(r'(\d+)(X+)', t)
    if m: y = int(m.group(1)) * 10 ** len(m.group(2)) + 5 * 10 ** (len(m.group(2)) - 1)
    else:
        nums = [int(x) for x in re.findall(r'\d+', t)]
        if not nums: return None
        dm = re.match(r'^\d{1,2}(-\d{1,2})? \w+ (\d+)', t.strip())
        y = int(dm.group(2)) if dm else (nums[-1] if re.match(r'^\w+ \d{1,2}$', t.strip()) is None and len(nums) > 1 and nums[0] < 32 and False else nums[0])
    return (-y if bc else y), approx
H = ['doctor', 'source_id', 'title', 'medium', 'collection', 'disposition', 'location', 'y', 'year', 'year_approx', 'yearLabel', 'timeline_date_text', 'timeline_source', 'transit', 'location_basis', 'date_basis', 'transit_basis', 'confidence', 'flags', 'specific', 'participation_hold', 'split_candidate']
disp = []; summary = []
for key, (fn, lab, alab) in DOCS.items():
    titles, ymed, yrmed = load_existing(fn) if fn else (set(), None, None)
    rows = []; firstsid = {}; c = collections.Counter()
    def add(sid, title, medium, coll):
        n = norm(title)
        if not n: disp.append((key, medium, sid, title, 'no_usable_title', '')); return
        row = dict(doctor=key, source_id=sid, title=title, medium=medium, collection=coll, participation_hold='', split_candidate='')
        if n in titles: row['disposition'] = 'matches_existing_beat'
        elif (medium, n) in firstsid: row['disposition'] = 'same_title_other_source'; row['flags'] = 'alias-or-distinct-work-unchecked'
        else: row['disposition'] = 'new_candidate'
        firstsid.setdefault((medium, n), sid)
        k = kw(title + ' ' + coll); fl = ['transit-default-unverified']
        if k: row['location'], row['y'] = k; row['specific'] = 'keyword lead'; row['location_basis'] = 'LEAD ONLY: title/collection keyword; does not establish setting'; fl.append('keyword-lead')
        elif ymed is None: row['location'], row['y'] = 'Unknown', ''; row['specific'] = 'unknown'; row['location_basis'] = 'unknown; no existing beats file for this Doctor to take a placeholder from'; fl.append('location-unknown')
        else: row['location'], row['y'] = "Unnamed location (Doctor's typical placement)", round(ymed, 2); row['specific'] = 'default'; row['location_basis'] = "graphical placeholder: median y of this Doctor's existing beats; not a story setting"; fl.append('placeholder-location')
        row['year_approx'] = ''; row['timeline_date_text'] = ''; row['timeline_source'] = ''
        if yrmed is None: row['year'] = ''; row['yearLabel'] = 'unknown'; row['date_basis'] = 'unknown; no existing beats file for this Doctor'; fl += ['year-unknown']
        else: row['year'] = round(yrmed, 2); row['yearLabel'] = "~%d CE (graphical placeholder year, not a story date)" % int(yrmed); row['date_basis'] = "graphical placeholder: median year of this Doctor's existing TV beats; no story date found"; fl.append('year-placeholder')
        e = ents.get((n, MED.get(medium, '?')))
        if e and n not in GENERIC and len(n) >= 6 and row['disposition'] != 'matches_existing_beat':
            if len(e) > 1: row['timeline_date_text'] = ' ; '.join(x[0] for x in e); row['timeline_source'] = 'Theory: Timeline - Doctor Who universe (multi-entry; not applied)'
            elif e[0][1]: row['timeline_date_text'] = e[0][0]; row['timeline_source'] = 'Theory timeline entry flagged SOURCE?; not applied'
            else:
                p = parse(e[0][0]); row['timeline_date_text'] = e[0][0]
                if p is None or p == 'hold-19XX': row['timeline_source'] = 'Theory timeline date text not usable or UNIT-era 19XX; held, not applied'
                else:
                    y, ap = p; row['timeline_source'] = 'Theory: Timeline - Doctor Who universe (community-compiled, listing-derived; title+medium match only)'
                    if ap: row['year_approx'] = y; fl.append('timeline-date-approx'); row['date_basis'] = 'timeline text "%s" is approximate/bounded/ranged; year_approx is a representative value, year left as placeholder' % e[0][0]
                    else: row['year'] = y; row['yearLabel'] = '%s (Theory timeline listing)' % e[0][0]; row['date_basis'] = 'timeline lists "%s"; not checked against the story' % e[0][0]; fl = [f for f in fl if f != 'year-placeholder'] + ['timeline-date']
        row['transit'] = 'vortex'; row['transit_basis'] = 'default: single beat, TARDIS (owner heuristic, guide 8.6); not verified'
        row['confidence'] = 'low'; row['flags'] = ';'.join(fl + ([row.get('flags')] if row.get('flags') else []))
        rows.append(row); disp.append((key, medium, sid, title, row['disposition'], firstsid[(medium, n)])); c[row['disposition']] += 1
    for r in P:
        if r['doctor'] in lab: add(r['record ID'], r['story title'], 'prose', r['source title'])
    for r in C:
        if r['Doctor'] in lab: add(r['record_id'], r['story title'], 'comics', r['publisher'])
    for r in G:
        if r['doctor'] in lab: add(r['record ID'], r['story title'], 'games', r['medium'])
    for i, r in enumerate(A):
        if r['Doctor'] in alab: add('row%d' % (i + 2), r['story title'], 'audio', r['boxset or collection title'])
    with open(OUT + 'doctor_%s_first_pass_v3.csv' % key, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=H); w.writeheader(); w.writerows(rows)
    summary.append((key, len(rows), c['new_candidate'], c['matches_existing_beat'], c['same_title_other_source'], sum(1 for x in rows if 'timeline-date' in x['flags']), sum(1 for x in rows if 'timeline-date-approx' in x['flags'])))
with open(OUT + 'disposition_v3.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['doctor', 'medium', 'source_id', 'title', 'disposition', 'first_source_id_for_title']); w.writerows(disp)
with open(OUT + 'summary_v3.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['doctor', 'rows', 'new_candidate', 'matches_existing_beat', 'same_title_other_source', 'timeline_exact', 'timeline_approx']); w.writerows(summary)
for s in summary: print(s)
print([sum(s[i] for s in summary) for i in range(1, 7)])
