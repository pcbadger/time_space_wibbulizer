"""Proxy year v5: v4 + uPVC 1999 (Chas-supplied source, not fetched by me) + A Comedy of Terrors 2016 (publisher catalogue page: Twelve Doctors of Christmas; Doctor not named there) + explicit disposition for every remaining pending key. Earlier docstring: v4: v3 + GL05-0003 Legacy (27 Nov 2013), row1351 The Last Day at Work (December 2018), row1409 Shard of Life (1 Oct 2026). v1-v3 untouched. Earlier v3 docstring: v2 + first-party release metadata and remaining queue work. v1 and v2 files untouched.
- CM01-0129 shares the P55-0003 1967 publication fallback: both source keys retained, one work/plot, no duplicate beat
- row449 The Isos Network: first-party Big Finish release page (January 2016); mysterious unnamed planet with a deserted city recorded as location evidence in location_date_research_addenda_v1.csv
- row20 Wrath of the Ice Warriors and row19: Big Finish Beyond War Games box set page, released July 2022; row22/row23: James Robert McCrimmon box set page, released July 2023 (Green Man 'far future', Shroud no year)
- CM01-0080 Card Conundrum: Titan strip 26 Sept 2018 (earlier evidence file); CM04-0002..0005: Doctor Who Annual 1968/1969 cover years (cover year may differ from release year)
- P31-1766 The Face of Fear: The Adventures After, 23 Oct 2025 (tardis.wiki page)
- exact key partition audit against the 141 keys
Proxies stay labelled publication-year fallback display candidates only; never a narrative year or chronological placement."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
P2 = rd('proxy_year_v4.csv'); N2 = rd('proxy_year_pending_research_v4.csv')
ST = 'proposed fallback display candidate (research only; not integrated, not verified, not a chronological placement)'
FP = 'Big Finish first-party release page (11 Dec 2026)'
NEW = {
 'P31-0302': ('1999', 'publication year (supplied by Chas, 7633303126)', 'uPVC, 1999 fallback; TARDIS internal setting and Seventh Doctor and Ace strand kept separate', 'https://clivebanks.co.uk/Moreshorttrips.htm (supplied by Chas; not fetched by Clive: refused by the session)'),
 'P31-0487': ('2016', 'publication year (anthology year)', 'A Comedy of Terrors in Twelve Doctors of Christmas, 2016 (publisher catalogue lists no Doctor; Second Doctor attribution rests on the ledger)', 'authorwars.com book page (11 Dec 2026); catalogue year only, not a release date'),
}
out = []; pend = []
for r in P2:
    r = dict(r)
    out.append(r)
for r in N2:
    r = dict(r); i = r['source_id']
    if i in NEW:
        y, k, b, s = NEW[i]; r.update(proxy_year=y, proxy_kind=k, proxy_basis=b, proxy_source=s, status=ST, round_added='v5 (round 72)'); out.append(r)
    else: pend.append(r)
keys = [r['source_id'] for r in out] + [r['source_id'] for r in pend]
assert len(keys) == 141 == len(set(keys))
E2 = rd('effective_disposition_v2.csv'); D = {x['source_id'] for x in rd('date_classification_v1.csv')}
want = {x['source_id'] for x in E2 if x['effective_class'] == 'physical_provisional' and (x['source_id'] not in D or x['source_id'] in {'P31-1001', 'P31-1279', 'row456'})}
assert set(keys) == want, (set(keys) ^ want)
DISP = 'no publication information located after searches on 11 Dec 2026 (page not found, or a page without a date); not a negative; no proxy assigned; stays pending'
for r in pend:
    r['status'] = DISP + (' | ' + r['status'].split('; ',1)[1] if r['status'].startswith('no publication information held: research needed;') else '')
flds = list(out[0].keys())
for f, rows in (('proxy_year_v5.csv', out), ('proxy_year_pending_research_v5.csv', pend)):
    with open(f, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=flds, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, '') for k in flds})
with open('proxy_year_partition_audit_v5.csv', 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['source_id', 'story_title', 'partition'])
    for r in out: w.writerow([r['source_id'], r['story_title'], 'proxy proposed'])
    for r in pend: w.writerow([r['source_id'], r['story_title'], 'pending research'])
print(len(out), 'proxy;', len(pend), 'pending; partition equals the 141 physical_provisional keys without calendar-bearing text', collections.Counter(o['media'] for o in pend))
print([r['source_id'] for r in pend])
