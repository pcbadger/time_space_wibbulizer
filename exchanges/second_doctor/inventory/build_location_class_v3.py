"""Location pass v3: v2 + Chas gate 6 proposals (617e1de, chas_gate6_location_delta_v1_copy.csv): CM03-0042 Antarctica (region only), CM03-0025 New York (city level); unknown 78 -> 76. v2 untouched. Earlier: Location pass v2 (Chas 7633746045: uPVC TARDIS-internal from the earlier independent synopsis, not just a tag; Quarks and Mark of Terror splits flagged; location_research_v2 rows applied as separate evidence). v1 untouched. Location pass v1 (The Dude 20:12; Chas 7633303126): for every physical_provisional key, classify the location situation. No coordinates invented.
Classes: stated_place (in-story place stated), page_tag_only (location from a page tag, not story text), tardis_internal, extra_dimensional_or_vortex, space_or_planet_unnamed,
unknown_not_established (no location located; a failed search is not a negative; 'missing actual visit location'). Addenda rows (location_date_research_addenda_v1.csv) are applied as separate evidence. Research only."""
import csv, re, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
E2 = [x for x in rd('effective_disposition_v2.csv') if x['effective_class'] == 'physical_provisional']
AD = {r['source_id']: r for r in rd('location_date_research_addenda_v1.csv')}
CH = {r['source_id']: r for r in rd('chas_gate6_location_delta_v1_copy.csv')}
LR2 = {r['source_id']: r for r in rd('location_research_v2.csv')}
V9 = {r['source_id']: r for r in rd('participation_classification_v9.csv')}
def classify(loc, kind):
    t = (loc + ' ' + kind).lower()
    if not loc.strip(): return 'unknown_not_established'
    if 'page tag' in t or 'location tag' in t or '(page tag' in t: return 'page_tag_only'
    if re.search(r"tardis (internal|control|interior)|the doctor's tardis|inside the tardis|main setting.*tardis", t): return 'tardis_internal'
    if re.search(r'dimension|time vortex|vortex|hulk ship', t): return 'extra_dimensional_or_vortex'
    if re.search(r'unnamed|name not stated|barren planet|alien|minor planet|ovoid planet|mysterious', t): return 'space_or_planet_unnamed'
    return 'stated_place'
out = []
for x in E2:
    i = x['source_id']; a = AD.get(i)
    if i in LR2 and not (a and a['location']): a = dict(location=LR2[i]['location'], location_kind=LR2[i]['location_class'], evidence_scope=LR2[i]['evidence_scope'], source_url=LR2[i]['source_url'])
    loc = a['location'] if a and a['location'] else x['location']; kind = x['location_date_kind'] + ' ' + (a['location_kind'] if a else '')
    src = 'addenda row (separate evidence)' if a and a['location'] else (x['location_basis'] if not (i in CH) else 'Chas gate 6 proposal (secondary source; research only)')
    if i in CH and not loc: loc = CH[i]['proposed_location']
    c = classify(loc, kind)
    if i in CH: c = 'stated_place'
    if i == 'P31-0302': c = 'tardis_internal'
    if i in LR2 and c == 'unknown_not_established': c = LR2[i]['location_class']
    note = ''
    if c == 'unknown_not_established':
        note = 'missing actual visit location: nothing located so far; no invented place or coordinates; a failed search is not a negative'
    elif c == 'page_tag_only': note = 'tag-derived location: upgrade only with story text or publisher synopsis'
    elif c == 'tardis_internal': note = ('earlier independent synopsis establishes the Jamie and Zoe strand as TARDIS internal, not merely a page tag; Seventh Doctor strand separate; ' if i == 'P31-0302' else '') + 'TARDIS-internal: no real-world place; keep separate from a missing location'
    elif c == 'extra_dimensional_or_vortex': note = 'extra-dimensional or vortex setting: no real-world place; keep separate from a missing location'
    elif c == 'space_or_planet_unnamed': note = 'planet or location unnamed on the source: place stated generically; do not name it'
    if i in CH: note = ('Chas gate 6 proposal (%s): %s; scope: %s; hold: %s; transport proposal: %s' % (CH[i]['proposed_location_class'], CH[i]['proposed_location'], CH[i]['scope'], CH[i]['hold'], CH[i]['transport_proposal'] or 'unknown'))
    if i == 'CM03-0040': note += ' | Zebadee and the Scottish castle are different cohorts: no shared location, no chapter split'
    if i == 'CM03-0053': note += ' | Blenhim (18th century) and London (1960s): no shared coordinate or year, no chapter split'
    out.append(dict(source_id=i, story_title=x['story_title'], media=x['media'], location=loc, location_class=c, location_basis=src, note=note,
                    evidence_scope=(a['evidence_scope'] if a else x['evidence_scope']), source_url=(CH[i]['source_url'] if i in CH else (a['source_url'] if a else x['source_url'])), holds=x['carried_holds'][:200], coordinates='none: not invented'))
with open('location_class_v3.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), collections.Counter(o['location_class'] for o in out))
print(collections.Counter((o['media'], o['location_class']) for o in out if o['location_class'] == 'unknown_not_established'))
