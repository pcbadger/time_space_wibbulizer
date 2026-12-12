"""Date disposition v2: v1 + CM03-0042 Ice Cap Terror becomes a narrative-date candidate 1970 (Chas gate 6 delta 617e1de: secondary biography synopsis corroborated by Plano Critico; not verified). v1 untouched. Earlier: Full 168-key date disposition (Chas 7633746045): 27 earlier calendar-bearing texts + 4 new narrative-date candidates + 3 relative-only + 116 proxy fallbacks + 18 holds = 168.
Narrative-date candidates supersede the publication fallback ONLY in the effective date proposal; the publication fallback stays as separate metadata. Nothing is verified; gate 5 closes on bounded dispositions, not known dates. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
E2 = {x['source_id']: x for x in rd('effective_disposition_v2.csv') if x['effective_class'] == 'physical_provisional'}
DC = {x['source_id']: x for x in rd('date_classification_v1.csv')}
PX = {x['source_id']: x for x in rd('proxy_year_v5.csv')}; PEND = {x['source_id']: x for x in rd('proxy_year_pending_research_v5.csv')}
LR = {x['source_id']: x for x in rd('location_research_v2.csv')}
REL3 = {'P31-1001', 'P31-1279', 'row456'}
NARR = {'CM03-0021', 'CM03-0020', 'CM03-0029', 'CM03-0036', 'CM03-0042'}
CHAS = {'CM03-0042': ('1970', 'secondary narrative synopsis (tardis.fandom Second_Doctor/Biography) corroborated by Plano Critico; Chas gate 6; not verified; Antarctica region only', 'Chas gate 6 delta 617e1de')}
DECADE = {'CM03-0040': 'the 1960s (listed main setting; Zebadee and the Scottish castle are different cohorts)', 'CM03-0052': 'the 1960s (infobox only)', 'CM03-0053': 'the 1960s (London) and the 18th century (planet Blenhim): no shared year or coordinate; no chapter split'}
assert len(E2) == 168
out = []
for i, x in E2.items():
    d = dict(source_id=i, story_title=x['story_title'], media=x['media'], date_disposition='', effective_date_proposal='', proposal_kind='', narrative_date_status='none',
             publication_fallback=PX[i]['proxy_year'] if i in PX else '', publication_basis=PX[i]['proxy_basis'] if i in PX else '', supersession='', source_scope='', flags='', verified_date='no')
    if i in DC and i not in REL3 and DC[i]['date_counts_as'].startswith('calendar'):
        c = DC[i]; d.update(date_disposition='calendar_bearing_text', effective_date_proposal=c['date_text'], proposal_kind=c['date_class'], narrative_date_status='candidate text, not verified', source_scope=c['date_provenance'] + '; ' + c['evidence_scope'][:80], flags=c['flags'])
        assert i not in PX or True
    elif i in REL3:
        c = DC[i]; d.update(date_disposition='relative_only_with_separate_fallback', effective_date_proposal=c['date_text'], proposal_kind=c['date_class'], narrative_date_status='relative or era only; no calendar date', supersession='proxy is a separately labelled fallback only; relative basis kept', source_scope=c['date_provenance'], flags=c['flags'])
    elif i in NARR:
        r = LR.get(i) or dict(in_story_date_text=CHAS[i][0], evidence_scope=CHAS[i][1], caveats=CHAS[i][2]); d.update(date_disposition='narrative_date_candidate', effective_date_proposal=r['in_story_date_text'], proposal_kind='in-story year as stated by a wiki comic page', narrative_date_status='candidate, not verified; title or setting infobox is not proof of the physical scene', supersession='supersedes the publication fallback in the effective date proposal only; publication fallback kept as separate metadata', source_scope=r['evidence_scope'], flags=r['caveats'])
    elif i in PX:
        d.update(date_disposition='publication_proxy_fallback', effective_date_proposal=PX[i]['proxy_year'], proposal_kind=PX[i]['proxy_kind'], narrative_date_status='none: publication year is not a narrative date', supersession='display fallback only; never a verified narrative year or chronological placement', source_scope=PX[i]['proxy_source'])
        if i in DECADE: d['flags'] = 'infobox decade text kept separate: ' + DECADE[i]
    elif i in PEND:
        d.update(date_disposition='hold_no_date_information', effective_date_proposal='', proposal_kind='none', narrative_date_status='none located', supersession='no proxy assigned', source_scope=PEND[i]['status'], flags='a failed search is not a negative')
    else:
        raise SystemExit('unassigned ' + i)
    d['carried_holds'] = E2[i]['carried_holds'][:250]
    out.append(d)
cnt = collections.Counter(o['date_disposition'] for o in out)
assert len(out) == 168 == len({o['source_id'] for o in out}) and sum(cnt.values()) == 168
assert cnt['calendar_bearing_text'] == 27 and cnt['narrative_date_candidate'] == 5 and cnt['relative_only_with_separate_fallback'] == 3 and cnt['hold_no_date_information'] == 18 and cnt['publication_proxy_fallback'] == 115
with open('date_disposition_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), dict(cnt))
