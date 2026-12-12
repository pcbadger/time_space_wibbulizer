"""Cast draft v2 = v1 + Chas readback 7640690047 (v1 untouched). Research only; nothing verified; cast_list.csv untouched.
Changes: P31-0603 and row20 no longer labelled carried without friends; row20 Brigadier added with publisher source; row92 Jamie and row49 Jamie get publisher evidence (row49 scenes held, Brigadier held);
row1241 Ben/Polly and row1496 Jamie/Zoe moved to held (incarnation-specific evidence needed; Rendition identity hold); P38-0001 owner Solo scope restored; row570 keeps publisher Doctor and Victoria encounter, Jamie and Leela scope held;
foes made explicit (not assessed, not blank); evidence_kind added (band bearings are not evidence)."""
import csv
R = list(csv.DictReader(open('cast_draft_v1.csv', encoding='utf-8')))
PUB = {'row20': ('Brigadier Lethbridge-Stewart'.replace('Brigadier Lethbridge-Stewart', 'Brigadier'), 'publisher page: Doctor and Brigadier investigate at Cape Wrath', 'https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-beyond-war-games-2514'),}
EV = {  # evidence kind overrides for companions already carried
 'row92': ('publisher page: Jamie in the Second Doctor Telos strand', 'https://www.bigfinish.com/releases/v/doctor-who-return-to-telos-944'),
 'row49': ('publisher page: Jamie with the Second Doctor; specific locations and scenes held', 'https://www.bigfinish.com/releases/v/doctor-who-the-third-doctor-adventures-the-annihilators-2515'),
 'row570': ('publisher episode synopsis (Chas audit 0ac10059): Doctor and Victoria physically attend the garden party', ''),
 'P31-0872': ('page supplied by The Dude as an attachment (Jamie and Victoria)', ''),
 'row509': ('Tardis wiki page read (override of listing wording)', ''), 'row522': ('Tardis wiki page read (override of listing wording)', ''),
 'P31-1766': ('Chas gate 6 prose overlay (Zoe story cohort): cohort evidence, not scene evidence', ''),
}
HOLD = {'row1241': 'Ben Jackson; Polly Wright', 'row1496': 'Jamie McCrimmon; Zoe Heriot'}
out = []
for r in R:
    i = r['source_id']; held = [x for x in r['other_named_in_companion_field_for_review'].split('; ') if x]
    friends = [x for x in r['tracked_friends_carried'].split('; ') if x]; kind = 'companion-field text from research files; kind not classified; band bearings are not evidence'; url = ''
    if i in HOLD:
        for n in HOLD[i].split('; '): friends.remove(n); held.append(n)
        kind = 'held: needs incarnation-specific evidence before carry' + ('; Rendition identity hold' if i == 'row1496' else '')
    if i == 'row570':
        friends = ['Victoria Waterfield']; held += ['Jamie McCrimmon (Jamie and Leela shared scene or frame unresolved)']
    if i in EV and i != 'row570' or i == 'row570':
        kind, url = EV[i]
    if i == 'row20':
        friends = ['Brigadier']; kind = PUB[i][1]; url = PUB[i][2]; held = [h for h in held if h != 'Brigadier']
    if i == 'row49' : held = held  # Brigadier stays held
    status = 'story_stated_secondary' if friends else r['cast_status'] if r['cast_status'] in ('not_applicable_anthology',) else 'unknown'
    mode = r['carry_mode'] if friends else ('none: no tracked cast carried; blank is unknown, not Solo' if status == 'unknown' else r['carry_mode'])
    label = 'INFERRED, owner-accepted; not verified' if friends else ''
    exc = r['exceptions']
    if i == 'P38-0001':
        status = 'owner_ruling_solo'; friends = ['Solo (owner ruling)']; mode = 'owner ruling scoped to this story only (page lists five Doctors; Susan listing is not a scene cast)'; kind = 'owner ruling (The Dude, 11 Dec 2026)'; label = 'OWNER RULING; no independent evidence'
    if i in ('row1241', 'row1496'): exc = (exc + ' | ' if exc else '') + 'Ben/Polly or Jamie/Zoe held until incarnation-specific evidence'
    if kind.startswith('companion-field') and friends:
        bf = r['basis_files']
        fam = [n for n, p in (('page-stated companions (location_date_research: wiki or publisher page read)', 'location_date_research'), ('audio listing or publisher synopsis companions', 'audio_'), ('comics listing text companions', 'comics_listing'), ('prose listing text companions', 'prose_listing')) if p in bf]
        kind = '; '.join(fam) + ' (secondary; not verified; band bearings are not evidence)' if fam else kind
    out.append(dict(source_id=i, story_title=r['story_title'], media=r['media'], cast_status=status, tracked_friends_carried='; '.join(friends), foes_status='not assessed: cast_list tracks 7 recurring adversaries; none evidenced in the held text',
                    held_for_review_not_carried='; '.join(sorted(set(held))), mention_level_names_not_carried=r['mention_level_names_not_carried'], carry_mode=mode, exceptions=exc, label=label,
                    evidence_kind=kind if friends or i == 'P38-0001' or held else '', evidence_url=url, basis_files=r['basis_files'], cohort_code=r['cohort_code']))
with open('cast_draft_v2.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
import collections
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
c = collections.Counter(o['cast_status'] for o in out); print(dict(c), 'rows carrying friends:', sum(1 for o in out if o['tracked_friends_carried'] and o['cast_status'] == 'story_stated_secondary'))
k = collections.Counter(o['evidence_kind'][:40] for o in out if o['cast_status'] == 'story_stated_secondary'); print(k.most_common(8))
