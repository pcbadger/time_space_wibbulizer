"""Gate 5 draft: classify every date-bearing text in effective_disposition_v2 (Chas 7632708223). No date is called verified.
28 calendar-bearing texts at most (including conflicts, category, anthology, owner-relayed); 3 relative or era-only kept separate.
Proxy (publication-year heuristic from The Dude, 11 Dec 19:15) is a bearing only: candidates listed for review, none applied."""
import csv, collections, re
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
E2 = rd('effective_disposition_v2.csv'); V9 = {r['source_id']: r for r in rd('participation_classification_v9.csv')}
K = {  # source_id: (date_class, flags)
 'P31-0314': ('month_and_year', ''), 'P31-0442': ('century', ''), 'P31-0569': ('year', 'owner-relayed (Lance); scene cast separate'),
 'P31-0603': ('decade', 'plural decade phrase "the 1990s"'), 'P31-0621': ('month_and_year', 'revision page source'), 'P31-0687': ('approximate_year', 'circa as stated'),
 'P31-0836': ('year', 'tied to the Moon landing broadcast'), 'P31-0876': ('wide_range', 'range spans about 15 centuries; not a year'),
 'P31-0886': ('century_part', 'page notes a real-world 1348 for the Black Death: not converted to the story date'),
 'P31-0901': ('year', 'anthology-title risk: 2040 not independently corroborated apart from the anthology title (Chas); Antarctic scene hold and England-only determination remain'),
 'P31-0944': ('character_guess_conflict', 'the Doctor guesses 8th or 9th century; TARDIS coordinates point elsewhere: conflict kept, no date chosen'),
 'P31-0999': ('year', ''), 'P31-1033': ('year', ''), 'P31-1076': ('year_as_written', 'written on the page as 54010; kept as written'),
 'P31-1102': ('year_from_category_tag', 'year taken from a page category tag, not story text'),
 'P31-1142': ('year', 'BC year'), 'P31-1149': ('century', ''),
 'P31-1223': ('split_year_and_relative', '1935 stated for the first strand only; later strands relative; no later Doctor visits inferred'),
 'P31-1748': ('approximate_year', 'reviewer source, spoiler-free review'), 'P38-0001': ('season_and_year', 'owner Solo scope; Susan listed is not scene cast'),
 'CM03-0054': ('decade', ''), 'CM05-0006': ('year', 'owner-relayed (Lance)'), 'CM35-0015': ('approximate_year', 'owner evidence, approximate; London 1953 synopsis kept separate'),
 'CM36-0023': ('century', 'one of several settings listed; not assigned to the Second Doctor visit'),
 'row21': ('year', 'publisher listing'), 'row454': ('year', 'publisher news page'), 'row1596': ('year', 'page text'), 'row1627': ('year', 'two pages state 1908; held until a scene-level check'),
}
REL = {'P31-1001': ('relative_only', 'the day after The Web of Fear; UNIT dating controversy; Scandinavia/1977 conflict kept visible'),
       'P31-1279': ('era_only', 'Korean War era, no year; one strand only'), 'row456': ('relative_only', 'about a hundred years before the companions\' own time')}
assert len(K) == 28 and len(REL) == 3
out = []
for e in E2:
    i = e['source_id']
    if i in K: c, fl = K[i]
    elif i in REL: c, fl = REL[i]
    else: continue
    v = V9[i]
    out.append(dict(source_id=i, story_title=e['story_title'], media=e['media'], date_text=e['date'], date_class=c, date_counts_as='calendar-bearing text (not verified)' if i in K else 'relative or era only (not a calendar date)',
        flags=fl, date_provenance=e['date_provenance'], provenance_url=e['provenance_url_refetched'] or e['source_url'], url_role=e['url_role'],
        evidence_scope=e['evidence_scope'], effective_class=e['effective_class'], carried_holds=e['carried_holds'][:300],
        publication_metadata_separate=v['eff_publication_metadata'], verified_date='no', proxy_applied='none'))
with open('date_classification_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
# proxy candidates: review only
EARTH = re.compile(r'london|england|scotland|reigate|surrey|edinburgh|ireland|paris|wales|earth', re.I)
cand = [dict(source_id=e['source_id'], story_title=e['story_title'], location=e['location'], publication_metadata=V9[e['source_id']]['eff_publication_metadata'], status='review only: needs an Earth-contemporary check first; no proxy applied; not a ruling')
        for e in E2 if e['effective_class'] == 'physical_provisional' and e['location'] and not e['date_counts_as_date'].startswith('yes') and e['source_id'] not in REL and EARTH.search(e['location'])]
with open('date_proxy_candidates_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['source_id', 'story_title', 'location', 'publication_metadata', 'status'], lineterminator='\n'); w.writeheader(); w.writerows(cand)
print(len(out), 'date-bearing rows;', collections.Counter(o['date_class'] for o in out)); print(len(cand), 'proxy candidates (review only)')
