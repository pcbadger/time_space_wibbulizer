"""Personal order window proposal v1 (The Dude 23:27: proceed with ordering in the Doctor's timeline). Research only; no production edits. Per build_guide 8.5 and 7: a cohort window constrains PERSONAL ORDER only, says nothing about the calendar year, and order inside a window is NOT exact. Personal order is never re-sorted by date. Windows (from the TV run): A Ben+Polly (Power of the Daleks to The Highlanders), B Ben+Polly+Jamie (The Highlanders to The Faceless Ones), C Jamie alone (The Evil of the Daleks, until Victoria joins at its end), D Jamie+Victoria (The Evil of the Daleks to Fury from the Deep), E Jamie+Zoe (The Wheel in Space to The War Games), F Season 6B block (after The War Games, before the regeneration; multi-Doctor and CIA-era stories per build_guide 7.2). Companions are read from the existing listing and evidence files (named companions only); no companion = unplaced. Multi-Doctor hold rows are flagged as 6B candidates, not placed."""
import csv, re, glob, collections
keys = list(csv.DictReader(open('location_class_v15.csv', encoding='utf-8')))
comp = collections.defaultdict(list)
for f in sorted(glob.glob('*.csv')):
    if f.startswith(('location_class', 'personal_order')): continue
    try: rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
    except Exception: continue
    if not rows or 'source_id' not in rows[0]: continue
    cols = [c for c in rows[0] if re.search('compan', c, re.I)]
    for r in rows:
        for c in cols:
            if r.get(c): comp[r['source_id']].append((f, r[c]))
NAMES = {'Ben': r'\bBen\b', 'Polly': r'\bPolly\b', 'Jamie': r'\bJamie\b', 'Victoria': r'\bVictoria\b', 'Zoe': r'\bZoe\b'}
MULTI = re.compile(r'multi-Doctor|Legacy of Time|Light at the End|Annihilators|First Doctor.s TARDIS|Five Doctors|Three Doctors|crossover|multi-era', re.I)
def window(s):
    b, p, j, v, z = (n in s for n in ('Ben', 'Polly', 'Jamie', 'Victoria', 'Zoe'))
    if (v or z) and (b or p): return 'conflict'
    if v and z: return 'conflict'
    if b or p: return 'B' if j else 'A'
    if v: return 'D'
    if z: return 'E'
    if j: return 'jamie_only_C_or_D_or_E'
    return ''
OVR = {'row509': ('E', ['Jamie', 'Zoe']), 'row522': ('B', ['Ben', 'Jamie', 'Polly']), 'P31-1766': ('E', ['Zoe'])}
OVR_WHY = {'row509': 'override: Tardis wiki page read (Zoe and Jamie); the listing wording said Ben and Jamie', 'row522': 'override: Tardis wiki page read (Jamie, Polly, Ben)', 'P31-1766': 'override: Chas gate 6 prose overlay says Zoe story cohort'}
out = []; cnt = collections.Counter()
for k in keys:
    i = k['source_id']; txt = ' | '.join(t for _, t in comp[i])
    # exclude negated mentions ('not Second Doctor companions', 'Zoe mentioned')
    found = {n for n, pat in NAMES.items() if re.search(pat, txt)}
    if re.search('mention', txt, re.I) and 'Zoe' in found and i == 'GL06-0014': found.discard('Zoe')
    w = window(found)
    ov = OVR.get(i)
    if ov: w, found = ov[0], set(ov[1])
    hold = ' '.join([k.get('original_participation_hold', ''), k['note']])
    s6b = 'candidate' if (MULTI.search(hold) or MULTI.search(txt)) else ''
    tvc = i.startswith('CM0') and re.search('John|Gillian', txt) is not None
    if tvc: w, why = 'unplaced_tvc', 'TV Comic: John and Gillian are TV Comic characters, not tracked companions; the strip run (1967 to 1969) is a bearing only'
    elif w == '' : why = 'no named Second Doctor companion in any source file'
    elif w == 'conflict': why = 'companions from two cohorts named: conflict kept, not resolved'
    elif w == 'jamie_only_C_or_D_or_E': why = 'only Jamie named: could be window C, D or E (or B); not narrowed'
    else: why = ''
    names = {'A': 'A Ben and Polly (Power of the Daleks to The Highlanders)', 'B': 'B Ben, Polly and Jamie (The Highlanders to The Faceless Ones)', 'D': 'D Jamie and Victoria (The Evil of the Daleks to Fury from the Deep)', 'E': 'E Jamie and Zoe (The Wheel in Space to The War Games)'}
    placed = names.get(w, '')
    if s6b: placed = 'F candidate: Season 6B block (not applied); companion cohort not used because the story is multi-Doctor'; why = 'multi-Doctor: other Doctors companions can appear; cohort window not applied'
    if i in OVR_WHY: why = OVR_WHY[i]
    out.append(dict(source_id=i, story_title=k['story_title'], media=k['media'], companions_found='; '.join(sorted(found)), cohort_window=placed or ('unplaced: ' + (why or w)), cohort_code=w if w in 'ABDE' and w else w,
                    season6b_flag=s6b, order_exactness='window only; order inside the window is NOT exact; never re-sorted by date', unplaced_reason=why,
                    reference_only_location_class=k['location_class'], needs_to_settle='a source naming the companion line-up, or a serial the story is said to follow or precede'))
    cnt[placed.split(' ')[0] if placed else 'unplaced'] += 1
with open('personal_order_window_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w_ = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); w_.writeheader(); w_.writerows(out)
assert len(out) == 168 and len({o['source_id'] for o in out}) == 168
print(len(out), dict(cnt), collections.Counter(o['unplaced_reason'][:40] for o in out if o['unplaced_reason']))
