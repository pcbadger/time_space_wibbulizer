"""Proxy year v1 (The Dude, 11 Dec 20:05: "If you cannot find any other information then put in a proxy year otherwise proceed").
Applies only to physical_provisional rows with no calendar-bearing date (date_classification_v1). The proxy is a LABELLED publication-year bearing, never a verified or in-story date.
Sources: comics checklist issue numbers converted to cover dates by weekly arithmetic anchored on two checklist dates (TV Comic 885 = 30 Nov 1968; 936 = 22 Nov 1969; derived, about one week); annual or holiday special cover year; audio listing release date; prose publication date column. Rows with no publication information are listed as pending research. Denominator (Chas 7633100935): 168 physical_provisional minus 27 with calendar-bearing text = 141, which includes 3 relative or era-only rows (preserved, separate fallback). Research only."""
import csv, re, datetime, collections
R = '../../../input_data/'
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
E2 = rd('effective_disposition_v2.csv'); D = {x['source_id'] for x in rd('date_classification_v1.csv')}
cw = {r['candidate_row_number_mutable']: r['source_id_in_source_disposition_v3'] for r in rd('audio_row_crosswalk.csv')}
au = {cw[r['audio_row']]: r for r in rd('audio_evidence_v1.csv') if r['audio_row'] in cw}
pr = {r['record ID']: r for r in rd(R + 'doctor_who_pass60_master.csv')}; cm = {r['record_id']: r for r in rd(R + 'doctor_who_comics_pass37_master.csv')}
REL3 = {'P31-1001', 'P31-1279', 'row456'}
ANCH = datetime.date(1969, 11, 22)
def tvc(n): return ANCH - datetime.timedelta(weeks=936 - n)
out = []; pend = []
for x in E2:
    i = x['source_id']
    if x['effective_class'] != 'physical_provisional' or (i in D and i not in REL3): continue
    y = ''; basis = ''; src = ''; kind = ''
    if x['media'] == 'comics':
        note = cm[i]['notes']
        m = re.search(r'TV Comic #(\d+)', note); h = re.search(r'(Holiday Special|Annual) (\d{4})', note)
        if m:
            n = int(m.group(1)); dt = tvc(n); y = str(dt.year); kind = 'publication year (derived cover date)'; basis = 'TV Comic issue %d: derived cover date about %s (weekly arithmetic from checklist anchors 885 = 30 Nov 1968 and 936 = 22 Nov 1969); strip dated by publication, not by story' % (n, dt.isoformat()); src = 'comics_pass37_master notes (checklist match); anchors from Chas readback'
        elif h:
            y = h.group(2); kind = 'publication year (cover year)'; basis = '%s cover year %s: the annual or special is dated by cover year, which can differ from release year' % (h.group(1), y); src = 'comics_pass37_master notes'
        elif 'annual cover year' in note.lower():
            kind = ''; basis = ''
    elif x['media'] == 'audio':
        r = au.get(i); rel = (r or {}).get('listing_released', '')
        mm = re.search(r'(19|20)\d\d', rel)
        if mm: y = mm.group(0); kind = 'publication year (listing release)'; basis = 'listing release date: ' + rel; src = 'audio_evidence_v1.csv'
    elif x['media'] == 'prose':
        pdte = pr[i]['publication date'] if i in pr else ''
        mm = re.search(r'(19|20)\d\d', pdte)
        if mm: y = mm.group(0); kind = 'publication year'; basis = 'publication date column: ' + pdte; src = 'doctor_who_pass60_master.csv'
    row = dict(source_id=i, story_title=x['story_title'], media=x['media'], location=x['location'], proxy_year=y, proxy_kind=kind, proxy_basis=basis, proxy_source=src,
               in_world_risk='proxy is a publication year: for stories set in the past, future or space it does not match the in-story date', verified_date='no', status=('proposed fallback display candidate (research only; not integrated, not verified, not a chronological placement)' if y else 'no publication information held: research needed'), relative_basis_preserved=('yes: relative or era-only basis kept; proxy is a separately labelled fallback only' if i in REL3 else ''))
    (out if y else pend).append(row)
for f, rows in (('proxy_year_v1.csv', out), ('proxy_year_pending_research_v1.csv', pend)):
    with open(f, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
print(len(out), 'proxy rows;', len(pend), 'pending;', collections.Counter(o['media'] for o in out), collections.Counter(o['media'] for o in pend))
