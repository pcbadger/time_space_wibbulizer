"""Unrated review, pilot batch 1 (The Dude, 22 Dec 2026 11:44; plan: docs/unrated_confidence_plan_v1.md, cleared by Chas on PR 137).
Scope: the beats of the First, Second, Fourteenth, Fifteenth and Sixteenth Doctors, the variants and the spin-offs whose v2.dateRating or v2.placeRating is "unknown" (148 beats on main after PR 139).
One lookup per story, shared by date and place: the Tardis Wiki local dump page and/or the TARDIS.wiki page of the SAME medium, recorded in unrated_pilot_batch1_evidence_v1.csv (short facts only: page title, setting note, years). The two wikis count as one source family.
Rules (the plan's decision rules; the stored value never changes):
 DATE   stated year equals the stored year             -> medium (one source family; high needs a second family or the text itself)
        stored year inside a stated range, decade or century, or within 1% of a stated c. value of 10,000 or more -> low
        a stated year differs from the stored year      -> none, and flagged "wiki disagrees" (listed for a separate decision; never rated up)
        page found, no in-universe year                 -> none
 PLACE  a specific word of our location text is in the page's setting -> medium; only a region word (London, England, Europe, Wales, Ealing) -> low
        the page gives no place                         -> none
        the page gives a place our wording does not match -> skipped: stays unknown (the match needs reading, not guessing)
 SYNTHETIC GL- BEATS (made by the editor timeline migration; corrections cannot reach them) -> skipped: stay unknown
 NO PAGE RETRIEVED (not in the dump, site error)        -> skipped: stays unknown, never rated none ("an unavailable source is not a completed lookup")
Writes unrated_pilot_batch1_decisions_v1.csv, correction rows (v2.dateRating, v2.placeRating and their v2.*RatingReview notes: source, page, date looked at) and ledger rows. Only fields now "unknown" are touched.
Run from a worktree on main (before the pilot rows exist): python3 -I docs/research/unrated_pilot_batch1_v1.py"""
import csv, glob, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_01', 'doctor_02', 'doctor_14', 'doctor_15', 'doctor_16', 'variants_apocrypha', 'spinoffs']
LOOKED = '22 Dec 2026'
GEN = set('the and greater earth planet united kingdom deep space parallel vortex dimensions station base unit headquarters hq far future century near alternate timeline divergent orbit inner solar system world colony city centre center site house road street park school hospital research remote island ancient village manor estate country lost alien sky'.split())
REG = {'london', 'england', 'europe', 'britain', 'wales', 'uk', 'ealing'}


# Second pass (The Dude, 22 Dec 2026: "treat this as a triage and have another go at the skipped ones"). Hand readings of the evidence rows for fields the rules could not judge (mostly place), plus one date given by The Dude.
# Only applied where the rules left the field skipped ("place not matched"). Same ceiling (medium, one source family). low = consistent with the page but less specific than the page or than our wording; none = the page names a different place (listed as a flag); anything not listed stays unknown.
HAND = {
 ('COFD-11-8TH','place'): ('high', 'The Dude (22 Dec 2026): high on his information'),
 ('COFD-12-8TH','place'): ('medium', 'The Dude (22 Dec 2026): no indication of time travel; on the Dalek ship in orbit of Tersurus; medium'),
 ('COFD-13-8TH','place'): ('medium', 'The Dude (22 Dec 2026): same as the previous scene; medium'),
 ('317b1b','place'): ('medium', 'The Dude (22 Dec 2026): the Rani\'s Bone Palace and UNIT Tower HQ on the divergent Earth; medium'),
 ('317b2','place'): ('low', 'The Dude (22 Dec 2026): Underverse / Time Vortex; low'),
 ('317c','place'): ('medium', 'The Dude (22 Dec 2026): Poppy\'s House, London, in the divergent reality; medium'),
 ('317d','place'): ('medium', 'The Dude (22 Dec 2026): the TARDIS in Earth orbit; medium (our stored label says deep space, listed for a decision)'),
 ('310b2','place'): ('medium', 'The Dude (22 Dec 2026): London, in the divergent timeline; medium'),
 ('310b4a','place'): ('low', 'The Dude (22 Dec 2026): New Mexico desert; low'),
 ('311d','date'): ('high', 'The Dude (22 Dec 2026): Bethlehem, 1 AD (c. 4-6 BC); high on his information'),
 ('NOV-15-ANN25','date'): ('low', 'The Dude (22 Dec 2026): low'),
 ('NOV-15-ANN25','place'): ('low', 'The Dude (22 Dec 2026): low'),
 ('NOV-15-03','place'): ('medium', 'The Dude (22 Dec 2026): an alien planet whose proper name is Yewa (Chas\'s source: the Gardens of Kubuntu, Yewa); medium; our stored label says Planet Eden, listed for a decision'),
 ('NOV-12-12DOC','place'): ('medium', 'The Dude (22 Dec 2026): the story is entirely inside the TARDIS (the wiki setting says the Doctor\'s TARDIS); medium; our stored label says London, listed for a decision'),
 ('300e-14','place'): ('medium', 'The Dude (22 Dec 2026): Durdle Door, Dorset; medium'),
 ('NOV-14-UC','place'): ('low', 'The Dude (22 Dec 2026): low; part two of this story is titled Into Control'),
 ('SPIN-BFSJ-105','place'): ('low', 'The Dude (22 Dec 2026): low'),
 ('76.5-ALT','date'): ('low', 'The Dude (22 Dec 2026): low'),
 ('76.5-ALT','place'): ('medium', 'The Dude (22 Dec 2026): Planet Pellon; medium'),
 ('256c','date'): ('medium', 'Chas (round 470), Clive Banks\' episode guide (fetched 22 Dec 2026) and The Dude (22 Dec 2026): the barn scene is the Doctor\'s childhood with no year given; he looks about ten, but as a Time Lord that could be anywhere from about 2 to 75 years old, so it stays "Unspecified Time (Past)"'),
 ('256c','place'): ('medium', 'The Dude (22 Dec 2026): Drylands is on Gallifrey, outside the capital; Chas (round 470) and Clive Banks\' episode guide agree on a barn in the Doctor\'s Gallifreyan childhood'),
 ('211-MC','date'): ('medium', 'The Dude (22 Dec 2026): the Meta-Crisis Tenth Doctor scene is on the parallel Earth of Pete\'s World and is present day relative to the story\'s release and Rose Tyler\'s timeline; the Chakoteya transcript page (fetched 22 Dec 2026) states no year, only the 2008 airdate, so our 2009 is not independently confirmed and is not changed'),
 ('211-MC','place'): ('medium', 'The Dude (22 Dec 2026) and Chas (round 470): the parallel Earth of Pete\'s World; the Chakoteya transcript page (fetched 22 Dec 2026) places the scene on the beach at Bad Wolf Bay, Norway'),
 ('309.5','date'): ('medium', 'The Dude (22 Dec 2026): unlike the other Tales of the TARDIS stories this one has the real Fifteenth Doctor, who goes to the Remembered TARDIS to hide for a while during Empire of Death, so it is dated by that story (2024); the stored label "Unspecified Time" and plotted year are not changed'),
 ('309.5','place'): ('medium', 'The Dude (22 Dec 2026): the Remembered TARDIS, where the Fifteenth Doctor hides during Empire of Death'),
 ('ST-BF-04-8TH','date'): ('none', 'the wiki page (Tardis Wiki dump) sets the story in Keelmouth in 1933 and 1999, not 1842; the 1933 setting is the sibling beat NEW-1-026', 'wiki disagrees'),
 ('ST-BF-04-8TH','place'): ('none', 'the wiki page sets the story in Keelmouth, not the Scottish Highlands', 'wiki names a different place'),
 ('COM-14-LOTD-1','date'): ('none', 'TARDIS.wiki gives the Dalek Dome in 2323 AD as the main setting (the 1966 Wembley opening is the sibling beat COM-14-LOTD-2, rated medium); our beat has a relative label and a plotted 2022', 'wiki disagrees'),
 ('315','date'): ('low', 'TARDIS.wiki: London 2007 and London/Colson 2024 for the dated scenes, present-day London undated; our 2025 is the present-day placement, which the page does not state'),
 ('COFD-9-8TH','date'): ('none', 'Wikipedia (fetched 22 Dec 2026) gives no calendar year for the story (only a century back and spans of centuries); our 1999 is the broadcast year, which is not in-universe evidence'),
 ('COFD-10-8TH','date'): ('none', 'Wikipedia (fetched 22 Dec 2026) gives no calendar year for the story (only a century back and spans of centuries); our 1999 is the broadcast year, which is not in-universe evidence'),
 ('COFD-11-8TH','date'): ('none', 'Wikipedia (fetched 22 Dec 2026) gives no calendar year for the story (only a century back and spans of centuries); our 1999 is the broadcast year, which is not in-universe evidence'),
 ('COFD-12-8TH','date'): ('none', 'Wikipedia (fetched 22 Dec 2026) gives no calendar year for the story (only a century back and spans of centuries); our 1999 is the broadcast year, which is not in-universe evidence'),
 ('COFD-13-8TH','date'): ('none', 'Wikipedia (fetched 22 Dec 2026) gives no calendar year for the story (only a century back and spans of centuries); our 1999 is the broadcast year, which is not in-universe evidence'),
 ('COFD-9-8TH','place'): ('medium', 'Wikipedia (fetched 22 Dec 2026) and Chas: the Master\'s castle on the planet Tersurus'),
 ('COFD-10-8TH','place'): ('low', 'Wikipedia (fetched 22 Dec 2026) and Chas: the sewers of Tersurus beneath the castle; "Zygon" in our wording is not supported there'),
 ('311b3','date'): ('medium', 'TARDIS.wiki lists the Manchester Blitz (1940); Clive Banks\' episode guide puts the 1940 scene in Manchester (fetched 22 Dec 2026); Chas also confirmed 1940'),
 ('311b3','place'): ('none', 'TARDIS.wiki (Manchester Blitz) and Clive Banks\' episode guide (Queens Hotel, Manchester; no Normandy) both say Manchester, not Normandy', 'wiki names a different place'),
 ('311d','place'): ('medium', 'Clive Banks\' episode guide (fetched 22 Dec 2026): the star leads three wise men to Bethlehem; no year is given there, so the date stays unknown'),
 ('312a','place'): ('medium', 'doctorwho.tv story page (fetched 22 Dec 2026): the Belinda scenes are present-day London, a nurse at a London hospital; Chas found the same (round of 22 Dec)'),
 ('312b','place'): ('medium', 'doctorwho.tv story page and Wikipedia (fetched 22 Dec 2026): the planet Missbelindachandra One, its city Missbelindachandraville'),
 ('312b','date'): ('low', 'doctorwho.tv story page and Wikipedia (fetched 22 Dec 2026) give only relative time for the planet (17 and 10 years before the present, no absolute year), so nothing contradicts "Far Future" and nothing dates it; the stored plotting value is an interpolation and is not changed'),
 ('SHALKA-8TH','date'): ('medium', 'Wikipedia (fetched 22 Dec 2026): set in 2003 in the village of Lannet, Lancashire; the month (our "Nov 2003") is not stated there; the prose adaptation has the same setting'),
 ('SHALKA-8TH','place'): ('medium', 'Wikipedia (fetched 22 Dec 2026): the village of Lannet, Lancashire; the prose adaptation has the same setting'),
 ('303b','date'): ('medium', 'The Dude (22 Dec 2026): the story is set at the edge of space and time, outside normal time, which is our label; the 1666 on the page is the Isaac Newton scene, which is the separate beat 303a (1666, Woolsthorpe, rated medium)'),
 ('SS-5-ROT','place'): ('low', 'page setting is Torcaldi, a planet; our wording is planet-level only'),
 ('DEC-2-6TH','place'): ('low', 'page setting is Tarron, a planet; our wording is planet-level only'),
 ('ANN-84-04','place'): ('medium', 'page setting is the Marie Celeste, our wording a ghost ship in the Atlantic'),
 ('ST-BF-16-8TH','place'): ('low', 'page setting is England; our wording is London'),
 ('305a/r13Fift','place'): ('medium', 'page main setting is Baby Station Beta, our wording a space station'),
 ('COM-15-DWM02','place'): ('medium', 'page setting is Mancopolis, our wording Neo-Manchester'),
 ('NOV-15-01','place'): ('none', 'page setting is Lake Peipus (Russia/Estonia), not an English estate', 'wiki names a different place'),
 ('NOV-15-02','place'): ('low', 'page setting is Cavia, a planet; our wording is planet-level only'),
 ('310b1','place'): ('medium', 'page main setting is UNIT HQ, 2024'),
 ('310b4b','place'): ('medium', 'page main setting is UNIT HQ, 2024'),
 ('NOV-15-07','place'): ('none', 'page setting is Northumberland, 1838 (a sinking steamship; the publisher summary says the same), not an ocean colony', 'wiki names a different place'),
 ('SPIN-BFSJ-102','place'): ('none', 'page setting is the Huang Ti Clinic, West Yorkshire, not London', 'wiki names a different place'),
 ('SPIN-BFSJ-103','place'): ('medium', 'page setting is the Tube (London Underground) and Cloots Coombe'),
 ('SPIN-BFSJ-104','place'): ('low', 'page setting is Romania; our wording is Eastern Europe'),
 ('SPIN-BFSJ-204','place'): ('medium', 'page setting is England and Earth orbit'),
 ('SPIN-SJA-00','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-103','place'): ('low', 'page setting is Ealing (London); our wording Greater London'),
 ('SPIN-SJA-104','place'): ('low', 'page setting is an alternative Ealing; our wording a parallel Earth'),
 ('SPIN-SJA-204','place'): ('low', 'page settings include Ealing; our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-206','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-CR09','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJAAUD-05','place'): ('low', 'page settings are Ealing and Wolfenden, England; our wording England'),
 ('SPIN-SJAAUD-06','place'): ('none', 'page setting is Snowdonia, not Ealing', 'wiki names a different place'),
 ('SPIN-SJA-401','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-402','place'): ('low', 'page settings are Ealing and St Jude\'s Hospital; our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-404','place'): ('low', 'page setting is Ealing (London); our wording Greater London'),
 ('SPIN-SJA-406','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJA-503','place'): ('low', 'page setting is Ealing (London); our wording Bannerman Road, Greater London'),
 ('SPIN-SJAAUD-09','place'): ('none', 'page settings are Holcote House and an Eden factory, not Ealing', 'wiki names a different place'),
}

# Stories The Dude could not find anywhere (22 Dec 2026): left unknown, noted as suspected not real; no rating given
CANT_FIND = {'NOV-14-15D', 'NOV-15-08', 'NOV-15-05', 'COM-15-DWM03', 'COM-15-DWM01', 'COM-15-DWM04', 'COM-15-TITAN01', 'COM-15-TITAN02'}

def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def toks(s): return {t for t in re.findall(r"[a-z]{3,}", (s or '').lower().replace('’', "'")) if t not in GEN}
def spans(s): return [tuple(int(x) for x in p.split('-')) for p in s.split(';') if p]

def load_evidence(path=R + 'unrated_pilot_batch1_evidence_v1.csv'):
    ev = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        ev.setdefault((norm(r['story']), r['medium']), []).append(r)
    return ev

def story_medium(b, sibling_media):
    return b['v2'].get('media') or sibling_media.get((b['title']))

SETTING_NOTES = {'303b': 'The Dude (22 Dec 2026): the 1666 on the page is the Isaac Newton scene only; the rest of the story is at the edge of space and time, so a year cannot confirm or contradict the stored date'}

def decide_date(b, rows):
    """-> (rating or None for skip, source text, finding, flag)"""
    if b['id'] in SETTING_NOTES: return (None, rows[0]['source'], SETTING_NOTES[b['id']] + '; left unknown for a reading', 'skipped: multi-setting page')
    S = int(math.floor(b['year'])); best = None
    for r in rows:
        Y = {int(y) for y in r['years stated'].split(';') if y}; RG = spans(r['year ranges stated']); CE = spans(r['century ranges stated'])
        if S in Y: lvl, why = 'medium', '%s states %d' % (r['page'], S)
        elif any(a <= S <= c for a, c in RG + CE): lvl, why = 'low', '%s gives a range or decade that contains %d' % (r['page'], S)
        elif any(y >= 10000 and abs(S - y) / y < 0.01 for y in Y): lvl, why = 'low', '%s gives c. %s; stored %d is within 1%%' % (r['page'], '/'.join(str(y) for y in sorted(Y)), S)
        elif len(Y) > 1: lvl, why = 'multi', '%s states several years (%s), none of them %d: probably another setting of a multi-setting story' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        elif Y: lvl, why = 'conflict', '%s states %s, not %d' % (r['page'], ' and '.join(str(y) for y in sorted(Y)), S)
        else: lvl, why = 'noyear', '%s gives no in-universe year' % r['page']
        rank = {'medium': 3, 'low': 2, 'conflict': 1, 'multi': 0.5, 'noyear': 0}[lvl]
        if best is None or rank > best[0]: best = (rank, lvl, r['source'], why)
    rank, lvl, src, why = best
    return {'medium': ('medium', src, why, ''), 'low': ('low', src, why, ''), 'noyear': ('none', src, why, ''), 'conflict': ('none', src, why + '; stored year not supported', 'wiki disagrees'), 'multi': (None, src, why + '; left unknown for a reading', 'skipped: multi-setting page')}[lvl]

def decide_place(b, rows):
    stored = toks(re.sub(r'\(.*?\)', '', b.get('location') or '')); best = None
    for r in rows:
        txt = r['places stated'] or r['setting note']
        pt = toks(txt); ov = stored & pt
        if not pt: lvl, why = 'noplace', '%s gives no place' % r['page']
        elif ov - REG: lvl, why = 'medium', '%s setting names %s' % (r['page'], ', '.join(sorted(ov - REG)))
        elif ov: lvl, why = 'low', '%s setting matches only the region (%s)' % (r['page'], ', '.join(sorted(ov)))
        else: lvl, why = 'nomatch', '%s names a place our wording does not match' % r['page']
        rank = {'medium': 3, 'low': 2, 'nomatch': 1.5, 'noplace': 1}[lvl]
        if best is None or rank > best[0]: best = (rank, lvl, r['source'], why)
    rank, lvl, src, why = best
    return {'medium': ('medium', src, why, ''), 'low': ('low', src, why, ''), 'noplace': ('none', src, why, ''), 'nomatch': (None, src, why + '; left unknown for a reading', 'skipped: place not matched')}[lvl]

def cohort():
    beats = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            beats.append((fn, b))
    media = {}
    for fn, b in beats:
        if b['v2'].get('media'): media.setdefault((fn, b['title']), b['v2']['media'])
    return [(fn, b, story_medium(b, {b['title']: media.get((fn, b['title']))})) for fn, b in beats if b['v2'].get('dateRating') == 'unknown' or b['v2'].get('placeRating') == 'unknown']

def run(write=True):
    ev = load_evidence(); out = []
    for fn, b, med in cohort():
        rows = [r for r in ev.get((norm(re.sub(r'\s*\[.*', '', b['title'])), med or ''), []) if r['source'] != 'none']
        for field, key, fnc in (('date', 'dateRating', decide_date), ('place', 'placeRating', decide_place)):
            if b['v2'].get(key) != 'unknown': continue
            stored = '%s' % (b['yearLabel'] if field == 'date' else b['location'])
            if b['id'].startswith('GL-'): out.append([b['id'], b['title'], med or '', field, stored[:90], '', '', '', 'synthetic bridging beat made by the timeline migration; the build has no correction route for it', 'skipped: synthetic beat']); continue
            if (b['id'], field) in HAND and not rows:
                h = HAND[(b['id'], field)]; out.append([b['id'], b['title'], med or '', field, stored[:90], h[0], 'outside source (named in the finding)', 'see finding', 'hand reading: ' + h[1], h[2] if len(h) > 2 else '']); continue
            if not rows: out.append([b['id'], b['title'], med or '', field, stored, '', '', '', 'no page retrieved on 22 Dec 2026 (not in the dump, or the TARDIS.wiki page did not load)', 'skipped: no page retrieved']); continue
            rating, src, why, flag = fnc(b, rows)
            if rating is None and (b['id'], field) in HAND:
                h = HAND[(b['id'], field)]; rating, why, flag = h[0], 'hand reading: ' + h[1], (h[2] if len(h) > 2 else '')
            out.append([b['id'], b['title'], med or '', field, stored[:90], rating or '', src, rows[0]['page'] if len(rows) == 1 else ' | '.join(r['page'] for r in rows), why, flag])
    for r in out:   # attribution (Chas, round 476): a hand reading is credited to its real source, never to the wiki metadata that happened to be on file
        if r[5] and str(r[8]).startswith('hand reading: '):
            r[6] = 'The Dude (owner ruling, 22 Dec 2026)' if str(r[8]).startswith('hand reading: The Dude') else 'outside source named in the finding'
    for r in out:
        if not r[5] and r[0] in CANT_FIND and r[3] == 'date': r[8] = 'The Dude (22 Dec 2026) could not find this story anywhere: suspected not real; left unknown, no rating, pending a decision on whether it stays'
    return out

def apply(out):
    corr = []; led = []
    for bid, title, med, field, stored, rating, src, page, why, flag in out:
        if not rating:
            led.append([title, bid, field, stored, why, 'unrated pilot batch 1 (%s): %s' % (LOOKED, src or 'no source'), 'held: unrated pilot, left unknown (%s)' % flag.replace('skipped: ', '')]); continue
        k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating')
        if src.startswith('The Dude'): note = '%s: rated on %s, not a wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        elif src.startswith('outside source'): note = '%s: rated on an %s, not the wiki lookup; %s; the stored value was not changed.%s' % (LOOKED, src, why, ' Flagged: listed for a separate decision.' if flag else '')
        else: note = '%s: looked at %s (%s); %s; the stored value was not changed.%s' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
        reason = 'Unrated review pilot batch 1 (The Dude, 22 Dec 2026; plan cleared on PR 137): %s' % why
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, src, ('held: wiki disagrees with the stored value (rating none, flagged)' if flag else 'applied in unrated pilot batch 1 (rating %s)' % rating)])
    return corr, led

if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_pilot_batch1_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag']); w.writerows(out)
    corr, led = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    p = R + 'story_evidence_ledger_v1.csv'
    with open(p, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    import collections
    c = collections.Counter((r[3], r[5] or 'skipped') for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; flags', sum(1 for r in out if r[9] == 'wiki disagrees'))
