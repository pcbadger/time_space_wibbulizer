"""Gate 7 cast DRAFT v1 (The Dude 12 Dec 2026 00:56: proceed with cast checks). Research only; no production edits; cast_list.csv untouched.
Rules: cast_rules_v2.csv. Story-stated companions (the companion columns of the research files) are carried across all of this Doctor's beats in the story (INFERRED, owner-accepted, not verified).
Names found only in other research text are recorded separately as mention-level (not carried). Multi-Doctor and 6B stories: only the Second Doctor's own scene cast, no other Doctor's companions.
Blank = unknown, never Solo. Tracked characters only (docs/cast_list.csv). Nothing here is verified."""
import csv, re, glob, collections
D = '../../../'
cl = list(csv.DictReader(open(D + 'docs/cast_list.csv', encoding='utf-8-sig')))
tracked = {c['dataset_key_or_id']: c for c in cl if 'Doctor' not in c['role_or_group'] and c['dataset_key_or_id'].strip()}
ALIAS = {'Ben Jackson': r'\bBen\b', 'Polly Wright': r'\bPolly\b', 'Jamie McCrimmon': r'\bJamie\b', 'Victoria Waterfield': r'\bVictoria\b', 'Zoe Heriot': r'\bZoe\b',
         'Brigadier': r'\bBrigadier\b|Lethbridge', 'Sergeant Benton': r'\bBenton\b', 'Captain Mike Yates': r'\bYates\b', 'Madame Vastra': r'\bVastra\b', 'Jenny Flint': r'\bJenny\b',
         'Strax': r'\bStrax\b', 'The Master': r'\bMaster\b|\bMissy\b', 'Davros': r'\bDavros\b', 'The Monk': r'\bThe Monk\b', 'Sil': r'\bSil\b', 'The Rani': r'\bThe Rani\b',
         'Sarah Jane Smith': r'Sarah Jane', 'Bessie': r'\bBessie\b', 'Borusa': r'\bBorusa\b', 'Rassilon': r'\bRassilon\b', 'K9 Mark III': r'\bK9\b', 'Kate Stewart': r'Kate Stewart',
         'Osgood': r'\bOsgood\b'}
ALIAS = {k: v for k, v in ALIAS.items() if k in tracked or k == 'Osgood'}
FOES = {k for k, c in tracked.items() if 'Adversary' in c['role_or_group']}
keys = list(csv.DictReader(open('location_class_v17.csv', encoding='utf-8')))
win = {w['source_id']: w for w in csv.DictReader(open('personal_order_window_v8.csv', encoding='utf-8'))}
comp = collections.defaultdict(list); other = collections.defaultdict(list)
for f in sorted(glob.glob('*.csv')):
    if f.startswith(('location_class', 'personal_order', 'cast_draft', 'date_')): continue
    try: rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
    except Exception: continue
    if not rows or 'source_id' not in rows[0]: continue
    ccols = [c for c in rows[0] if re.search('compan', c, re.I)]
    tcols = [c for c in rows[0] if re.search('hold|note|scene_cast|cast|synopsis|caveat', c, re.I) and c not in ccols]
    for r in rows:
        for c in ccols:
            if r.get(c): comp[r['source_id']].append((f, r[c]))
        for c in tcols:
            if r.get(c): other[r['source_id']].append((f, r[c]))
def hits(txt):
    return {k for k, p in ALIAS.items() if re.search(p, txt)}
out = []; cnt = collections.Counter()
for k in keys:
    i = k['source_id']; w = win[i]
    ctxt = ' | '.join(t for _, t in comp[i])
    stated = hits(ctxt)
    if i == 'GL06-0014': stated.discard('Zoe Heriot')            # Zoe only mentioned (round 83 finding)
    otxt = ' | '.join(t for _, t in other[i]) + ' ' + k['story_title'] + ' ' + k.get('name_cue', '') + ' ' + k.get('note', '')
    mention_only = hits(otxt) - stated
    multi = w['season6b_flag'] == 'applied' or bool(re.search('multi-Doctor|multi-era|Light at the End|Five Doctors|Three Doctors', ' '.join([k.get('holds', ''), k.get('original_participation_hold', '')]), re.I))
    tvc = i.startswith('CM0') and re.search('John|Gillian', ctxt) is not None
    if i == 'CM35-0015': status, mode = 'not_applicable_anthology', 'none: anthology of separate untitled stories; no shared cast'; stated = set()
    elif i == 'row1747': status, mode = 'unknown', 'none: solo not verified; Paternoster Gang named in listing text only (mention-level)'; stated = set()
    elif stated: status = 'story_stated_secondary'; mode = 'carry across all this Doctor\'s beats in the story (INFERRED, owner-accepted)'
    else: status = 'unknown'; mode = 'none: no tracked cast evidenced; blank is unknown, not Solo'
    # carried companions = the reviewed window companions (page-read overrides and Chas-checked); anything else named in a companion field is held for review, not carried
    WNAMES = {'Ben': 'Ben Jackson', 'Polly': 'Polly Wright', 'Jamie': 'Jamie McCrimmon', 'Victoria': 'Victoria Waterfield', 'Zoe': 'Zoe Heriot'}
    wc = {WNAMES[n] for n in WNAMES if re.search(r'\b' + n + r'\b', w['companions_found']) and not w['companions_found'].startswith('unknown')}
    if i in ('CM35-0015', 'row1747'): wc = set()
    review = sorted(stated - wc)
    stated = stated & wc if status == 'story_stated_secondary' else stated
    if wc and status == 'unknown': status = 'story_stated_secondary'; mode = 'carry across all this Doctor\'s beats in the story (INFERRED, owner-accepted)'
    friends = sorted(s for s in wc if s not in FOES); foes = []
    exc = []
    if multi: exc.append('multi-Doctor or 6B story: Second Doctor\'s own scene only; no other Doctor\'s companions carried')
    if tvc: exc.append('TV Comic: John and Gillian are story characters not in cast_list; not tracked')
    if i == 'GL06-0014': exc.append('Zoe only mentioned; not carried')
    if review: exc.append('names in a companion field but outside the reviewed window line-up are held for review, not carried')
    cnt[status] += 1
    out.append(dict(source_id=i, story_title=k['story_title'], media=k['media'], cast_status=status, tracked_friends_carried='; '.join(f for f in friends), tracked_foes_named='; '.join(foes),
                    mention_level_names_not_carried='; '.join(sorted(mention_only)), other_named_in_companion_field_for_review='; '.join(review), carry_mode=mode, exceptions=' | '.join(exc), label='INFERRED, owner-accepted; not verified' if status == 'story_stated_secondary' else '',
                    basis_files='; '.join(sorted({f for f, _ in comp[i]})), cohort_code=w['cohort_code']))
with open('cast_draft_v1.csv', 'w', encoding='utf-8', newline='') as f:
    x = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); x.writeheader(); x.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(len(out), dict(cnt), sum(1 for o in out if o['tracked_foes_named']), 'rows with a tracked foe;', sum(1 for o in out if o['mention_level_names_not_carried']), 'with mention-level names')
