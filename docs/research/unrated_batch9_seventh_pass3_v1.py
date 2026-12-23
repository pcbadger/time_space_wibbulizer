"""Sonic Sweep batch 9, pass 3 (23 Dec 2026, The Dude: "there is more than one wiki"): the second wiki, TARDIS.wiki, read for every flagged or skipped field; rating changes applied as later correction rows (own reason prefix, so the pilot's rows stay as written).
Run once from the worktree: GL_REPO=$PWD python3 -I docs/research/unrated_batch9_seventh_pass3_v1.py
The two wikis are one source family: medium is the ceiling. Short facts only, no page text."""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep; D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
SRC = 'TARDIS.wiki (setting page read 23 Dec 2026)'; LOOKED = '23 Dec 2026'
# (beat id, field, rating, finding, flag)
UPDATES = [
 ('row643','date','medium','The Fires of Vulcan (audio story): TARDIS.wiki gives Pompeii in AD 79 (23 to 24 August) and also 1980; stored 79 CE is supported. The Tardis Fandom dump lists 1980 only, so the first-pass disagreement is withdrawn',''),
 ('VNA-25','date','low','Legacy (novel): TARDIS.wiki gives the Seventh Doctor on Peladon in 3985 (conflicting estimates, 3984 or 3985); the Tardis Fandom dump says 3984; the wikis differ by one year around stored about 3985',''),
 ('COM-7-DWM16','date','none','Doctor Conkerer! (comic story): both wikis set it in Britain in the 5th or 8th century; the first-pass medium matched only the magazine issue number 162, not a year; stored 1990 CE not supported','wiki disagrees'),
 ('VNA-58','date','medium','Eternity Weeps (novel): TARDIS.wiki gives Turkey and Tranquility Base in 2003; matches stored year (earlier private-text count stays in the evidence)',''),
 ('VNA-58','place','medium','Eternity Weeps (novel): TARDIS.wiki lists Tranquility Base on the Moon; the exact words lunar base are not stated','exact label not supported'),
 ('VNA-17b','date','none','Birthright (novel): both wikis give 1909 and the far-future Antykhon (22,000); neither gives about 4950, so the stored far-future year is not supported','wiki disagrees'),
 ('row717','date','medium','The Settling (audio story): TARDIS.wiki sets it at Drogheda, Ireland, in 1649 (siege); matches stored year',''),
 ('row717','place','medium','The Settling (audio story): TARDIS.wiki gives Drogheda, Dundalk and a coastal town in Ireland, 1649; Wexford is not named','exact label not supported'),
 ('row1736','date','low','The Eye of the Storm (audio story): TARDIS.wiki gives London in 1703 during the Great Storm; the day 26 November is not stated',''),
 ('row724','date','medium',"No Man's Land (audio story): TARDIS.wiki gives 1917 at Charnage Hospital, northern France; matches stored year",''),
 ('row268','date','medium','The House (audio story): TARDIS.wiki gives London and Sussex in the 1910s; matches stored decade',''),
 ('row268','place','medium','The House (audio story): TARDIS.wiki gives London and Sussex in the 1910s',''),
 ('row601','date','medium','Animal (audio story): TARDIS.wiki gives Margrave University in 2001; matches stored year',''),
 ('row703','date','medium','Unregenerate! (audio story): TARDIS.wiki gives London on 15 October 1957 and in 2007; stored 1957 is one of the two settings',''),
 ('row703','place','medium','Unregenerate! (audio story): TARDIS.wiki gives London in 1957 and 2007; matches stored England (probably London) 1957, 2007',''),
 ('COM-7-DWM29','place','low','Cat Litter (comic story): TARDIS.wiki sets it entirely inside the TARDIS; supports the TARDIS but not the stray feline or Time Vortex wording','exact label not supported'),
]
def beats():
    B = {}
    for b in json.load(open(os.path.join(ROOT, 'data', 'doctor_07.json'), encoding='utf-8'))['beats']: B[b['id']] = b
    return B
if __name__ == '__main__':
    B = beats(); corr = []; led = []
    for bid, field, rating, finding, flag in UPDATES:
        b = B[bid]; k = 'v2.' + ('dateRating' if field == 'date' else 'placeRating'); stored = b['yearLabel'] if field == 'date' else b['location']
        note = '%s: second-wiki audit (pass 3): looked at %s%s; %s; the stored value was not changed.%s Step: second wiki (triage 1).' % (LOOKED, SRC, ' and the Tardis Wiki dump', finding, ' Flagged: the wikis disagree with the stored value, listed for a separate decision.' if flag == 'wiki disagrees' else '')
        reason = 'Pass 3 second-wiki audit, batch 9 Seventh Doctor (Sonic Sweep, The Dude, 23 Dec 2026): %s' % finding
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
        led.append([b['title'], bid, field, stored, finding, SRC + ' and Tardis Wiki dump (one source family)', ('held: wiki disagrees with the stored value (rating none, flagged)' if flag == 'wiki disagrees' else 'applied in pass 3 second-wiki audit (rating %s)' % rating)])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    print(len(UPDATES), 'updates;', len(corr), 'correction rows')
