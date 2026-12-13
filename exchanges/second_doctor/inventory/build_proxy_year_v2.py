"""Proxy year v2: v1 (63) + publication dates found this round for pending rows (Chas 7633100935 denominators: 141 = 168 - 27; 78 pending incl. 3 relative-only).
Proxy = labelled publication-year bearing, proposed fallback display candidate only (research only; not integrated; never a verified narrative year or chronological placement).
v1 files untouched. Sources: tardis.wiki/Second Doctor/Appearances (release table, fetched 11 Dec 2026; side-by-side columns matched by row), tardis.fandom Series 2 (EA) and The Early Adventures, and each story's tardis.wiki page infobox (publication line)."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V1 = rd('proxy_year_v1.csv'); PEND = rd('proxy_year_pending_research_v1.csv')
S = 'tardis.wiki story page, publication line (11 Dec 2026)'; A = 'tardis.wiki Second_Doctor/Appearances release table (11 Dec 2026; side-by-side columns matched by row)'
P = {  # id: (year, basis, source)
 'P31-0497': ('2017', 'Tales of Terror, 7 September 2017', S), 'P31-0593': ('1998', 'Short Trips, 2 March 1998', S), 'P31-0597': ('1998', 'Short Trips, 2 March 1998', S),
 'P31-0763': ('2002', 'Short Trips: Zodiac, 6 March 2002', S), 'P31-0764': ('2002', 'Short Trips: Zodiac, 6 March 2002', S), 'P31-0789': ('2003', 'Short Trips: A Universe of Terrors, 16 June 2003', S),
 'P31-0812': ('2003', 'Short Trips: Steel Skies, December 2003', S), 'P31-0913': ('2004', 'Short Trips: A Christmas Treasury, 30 December 2004', S), 'P31-0931': ('2004', 'Short Trips: A Christmas Treasury, 30 December 2004', S),
 'P31-0968': ('2005', 'Short Trips: The Solar System, 22 October 2005', S), 'P31-0976': ('2005', 'Short Trips: The Solar System, 22 October 2005', S), 'P31-0994': ('2005', 'Short Trips: The History of Christmas, 26 November 2005', S),
 'P31-1001': ('2006', 'Short Trips: Farewells, 29 April 2006', S), 'P31-1027': ('2006', 'Short Trips: The Centenarian, 18 September 2006', S), 'P31-1068': ('2007', 'Short Trips: Destination Prague, 30 June 2007', S),
 'P31-1071': ('2007', 'Short Trips: Destination Prague, 30 June 2007', S), 'P31-1074': ('2007', 'Short Trips: Snapshots, 30 June 2007 (page also gives the setting as Leeds; no in-story date)', S),
 'P31-1134': ('2008', 'Short Trips: Defining Patterns, March 2008', S), 'P31-1132': ('2008', 'Short Trips: Defining Patterns, March 2008', S), 'P31-1727': ('2022', 'Origin Stories (BBC Books), 29 September 2022 hardback', S),
 'P31-0563': ('1995', 'Decalog 2: Lost Property, 20 July 1995', A), 'P31-1279': ('1994', 'Virgin New Adventures Preludes, 4 August 1994', A),
 'row446': ('2015', 'The Yes Men, 16 September 2015', 'tardis.fandom The Early Adventures (11 Dec 2026)'), 'row447': ('2015', 'The Forsaken, 15 October 2015', 'tardis.fandom The Early Adventures'),
 'row448': ('2015', 'The Black Hole, 17 November 2015', 'tardis.fandom The Early Adventures'), 'row449': ('2016', 'The Isos Network, 13 January 2016', 'tardis.fandom The Early Adventures'),
 'row455': ('2017', 'The Outliers, 12 October 2017', A), 'row456': ('2017', 'The Morton Legacy, 16 November 2017', A), 'row457': ('2017', 'The Wreck of the World, 13 December 2017', A),
 'row612': ('2012', 'The Rosemariners, 19 September 2012', A), 'row614': ('2013', 'The Queen of Time, 29 October 2013', A), 'row615': ('2013', 'Lords of the Red Planet, 15 November 2013', A),
 'row624': ('2024', 'Operation Werewolf, 24 July 2024', A), 'row597': ('2010', 'Prison in Space, December 2010', A), 'row49': ('2022', 'The Annihilators, 8 February 2022', A),
 'row92': ('2015', 'Return to Telos, 11 August 2015', A), 'row19': ('2022', 'The Final Beginning, 6 July 2022', A), 'row1241': ('2013', 'The Light at the End, 23 October 2013', A),
 'row1333': ('2017', 'The Horror of Hy-Brasil, 23 June 2017', A), 'row1373': ('2019', 'The Elysian Blade, 7 February 2019', A), 'row1381': ('2022', 'The Resurrection Plant, 4 August 2022', A),
 'row1405': ('2026', 'The Mind Trap, 8 January 2026', A), 'row1473': ('2025', 'The Krillitane Feint, 21 January 2025', A), 'row1496': ('2026', 'Rendition, 21 May 2026', A), 'row1705': ('2023', 'The Dead Star, 5 January 2023', A),
}
REL3 = {'P31-1001', 'P31-1279', 'row456'}
ST = 'proposed fallback display candidate (research only; not integrated, not verified, not a chronological placement)'
out = []
for r in V1:
    r = dict(r); r['status'] = ST; r['round_added'] = 'v1 (round 68)'; out.append(r)
pend = []
for r in PEND:
    r = dict(r); i = r['source_id']
    if i in P:
        y, b, s = P[i]
        r.update(proxy_year=y, proxy_kind='publication year (release date)', proxy_basis=b, proxy_source=s, status=ST, round_added='v2 (round 69)')
        if i in REL3: r['relative_basis_preserved'] = 'yes: relative or era-only basis kept; proxy is a separately labelled fallback only'
        out.append(r)
    else:
        r['round_added'] = ''
        pend.append(r)
# note on weak candidates not used
NOTE = {'P31-0633': 'table row follows Doctor Who Annual 1969 (September 1968) but states no date or anthology: NOT used', 'P31-0635': 'as Valley of Dragons: NOT used'}
for r in pend:
    if r['source_id'] in NOTE: r['status'] = 'no publication information held: research needed; ' + NOTE[r['source_id']]
flds = list(out[0].keys())
for r in pend:
    for k in flds: r.setdefault(k, '')
with open('proxy_year_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=flds, lineterminator='\n'); w.writeheader(); w.writerows(out)
with open('proxy_year_pending_research_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=flds, lineterminator='\n'); w.writeheader(); w.writerows(pend)
assert len(out) + len(pend) == 141 and len({r['source_id'] for r in out}) == len(out)
print(len(out), 'proxy rows;', len(pend), 'pending;', collections.Counter(o['media'] for o in out), collections.Counter(o['media'] for o in pend))
