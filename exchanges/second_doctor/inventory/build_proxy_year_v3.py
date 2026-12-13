"""Proxy year v3 (Chas 7633212714): v2 + first-party release metadata and remaining queue work. v1 and v2 files untouched.
- CM01-0129 shares the P55-0003 1967 publication fallback: both source keys retained, one work/plot, no duplicate beat
- row449 The Isos Network: first-party Big Finish release page (January 2016); mysterious unnamed planet with a deserted city recorded as location evidence in location_date_research_addenda_v1.csv
- row20 Wrath of the Ice Warriors and row19: Big Finish Beyond War Games box set page, released July 2022; row22/row23: James Robert McCrimmon box set page, released July 2023 (Green Man 'far future', Shroud no year)
- CM01-0080 Card Conundrum: Titan strip 26 Sept 2018 (earlier evidence file); CM04-0002..0005: Doctor Who Annual 1968/1969 cover years (cover year may differ from release year)
- P31-1766 The Face of Fear: The Adventures After, 23 Oct 2025 (tardis.wiki page)
- exact key partition audit against the 141 keys
Proxies stay labelled publication-year fallback display candidates only; never a narrative year or chronological placement."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
P2 = rd('proxy_year_v2.csv'); N2 = rd('proxy_year_pending_research_v2.csv')
ST = 'proposed fallback display candidate (research only; not integrated, not verified, not a chronological placement)'
FP = 'Big Finish first-party release page (11 Dec 2026)'
NEW = {
 'CM01-0129': ('1967', 'publication year (shared with P55-0003)', "Dr Who's Space Adventure Book, 1967 (same work and plot as P55-0003; one beat candidate, no duplicate)", 'tardis.wiki Daleks Invade Zaos page; Chas 7633212714 agreed'),
 'row20': ('2022', 'publication year (release month)', 'The Second Doctor Adventures: Beyond War Games, July 2022', FP + ' bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-beyond-war-games-2514'),
 'row22': ('2023', 'publication year (release month)', 'The Second Doctor Adventures: James Robert McCrimmon, July 2023 (story set in the far future, no year)', FP + ' bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-james-robert-mccrimmon-2618'),
 'row23': ('2023', 'publication year (release month)', 'The Second Doctor Adventures: James Robert McCrimmon, July 2023 (planet Ninevah, no year)', FP + ' bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-james-robert-mccrimmon-2618'),
 'CM01-0080': ('2018', 'publication year', 'Titan Comics strip, 26 September 2018 (Thirteenth Doctor Volume 0)', 'adjudication_evidence_v2.csv; tardis.guide card-conundrum page'),
 'CM04-0002': ('1968', 'publication year (annual cover year)', 'Doctor Who Annual 1968: cover year, which can differ from release year', 'comics_pass37_master (checklist)'),
 'CM04-0003': ('1968', 'publication year (annual cover year)', 'Doctor Who Annual 1968: cover year, which can differ from release year', 'comics_pass37_master (checklist)'),
 'CM04-0004': ('1969', 'publication year (annual cover year)', 'Doctor Who Annual 1969: cover year, which can differ from release year', 'comics_pass37_master (checklist)'),
 'CM04-0005': ('1969', 'publication year (annual cover year)', 'Doctor Who Annual 1969: cover year, which can differ from release year', 'comics_pass37_master (checklist)'),
 'P31-1766': ('2025', 'publication year (release date)', 'The Adventures After, 23 October 2025', 'tardis.wiki The Face of Fear (short story) page, publication line (11 Dec 2026)'),
}
out = []; pend = []
for r in P2:
    r = dict(r)
    if r['source_id'] == 'row449':
        r['proxy_source'] = FP + ' bigfinish.com/releases/v/doctor-who-the-isos-network-1079 (January 2016; the December 2015 Vortex announcement was a schedule, not the release)'
        r['proxy_basis'] = 'The Isos Network, released January 2016'
        r['round_added'] = r['round_added'] + '; source upgraded v3'
    out.append(r)
for r in N2:
    r = dict(r); i = r['source_id']
    if i in NEW:
        y, k, b, s = NEW[i]; r.update(proxy_year=y, proxy_kind=k, proxy_basis=b, proxy_source=s, status=ST, round_added='v3 (round 70)'); out.append(r)
    else: pend.append(r)
keys = [r['source_id'] for r in out] + [r['source_id'] for r in pend]
assert len(keys) == 141 == len(set(keys))
E2 = rd('effective_disposition_v2.csv'); D = {x['source_id'] for x in rd('date_classification_v1.csv')}
want = {x['source_id'] for x in E2 if x['effective_class'] == 'physical_provisional' and (x['source_id'] not in D or x['source_id'] in {'P31-1001', 'P31-1279', 'row456'})}
assert set(keys) == want, (set(keys) ^ want)
flds = list(out[0].keys())
for f, rows in (('proxy_year_v3.csv', out), ('proxy_year_pending_research_v3.csv', pend)):
    with open(f, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=flds, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, '') for k in flds})
with open('proxy_year_partition_audit_v3.csv', 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['source_id', 'story_title', 'partition'])
    for r in out: w.writerow([r['source_id'], r['story_title'], 'proxy proposed'])
    for r in pend: w.writerow([r['source_id'], r['story_title'], 'pending research'])
print(len(out), 'proxy;', len(pend), 'pending; partition equals the 141 physical_provisional keys without calendar-bearing text', collections.Counter(o['media'] for o in pend))
print([r['source_id'] for r in pend])
