"""Sonic Sweep batch 4, spatial band pass (The Dude, 23 Dec 2026, 16:13: 'Vortex & Dimensions is a valid spatial band; for Deep Space and Planet only narrow to human or alien').
Scope: the 38 Thirteenth Doctor beats whose place was still unknown after pass 4. Existing convention: the spatial band is carried by the plotted position y (band 11 = Human Empire, band 12 = Alien Worlds, band -3 = vortex), so no new field is added; the human/alien call is recorded in the review note and in unrated_batch4_band_pass_v1.csv.
Reads wiki pages through the Composio scraper (real HTTP status) and the local Tardis Wiki dump. Writes the decisions CSV and the correction rows for the two beats that could be judged. Run once from the repo root: python3 -I docs/research/unrated_batch4_band_pass_v1.py"""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
WHEN = '23 Dec 2026'
# beat id: (BT id, title, band call, rating or '', source/finding, flag)
V = 'vortex band'; H = 'human'; A = 'alien'
DECIDED = {
 'GAME-13-RUN': ('BT-006554', 'Doctor Who: The Runaway', V, 'low', 'Tardis Wiki local dump infobox setting is the Doctor\'s TARDIS and the TARDIS.wiki page (read 23 Dec 2026) has the whole story aboard the TARDIS flying through a junk field: the TARDIS-interior part of the vortex band, matching our TARDIS Console wording; band-level only, one source family, so low', ''),
 'NOV-13-TK': ('BT-006629', 'The Triple Knife', 'earth (neither band)', 'none', 'TARDIS.wiki page The Triple Knife (short story, The Legends of Ashildr; read 23 Dec 2026): set on Earth, travelling from Marseille to Hamp Town, London the largest city; our wording puts it on a planet or in deep space (alien band), which the page contradicts', 'wiki disagrees'),
}
HELD = {
 'CB-FUG-06': ('BT-006485', 'Castling', 'alien (stored band is human; Shadow Proclamation is alien)', 'TARDIS.wiki page Castling (LiT story, Fugitive Doctor, read 23 Dec 2026) gives no clear setting (UNIT, a Moonbase and Mars cards); left unknown. Note: the stored y (11.88) is the human band but the Shadow Proclamation Citadel is an alien place'),
 'CB-FUG-13': ('BT-006496', 'Short Circuits: Battleships & Get Rich or Die Trying', 'earth', 'TARDIS.wiki anthology page Short Circuits (read 23 Dec 2026): Get Rich or Die Trying is on the Jurassic Coast; stored vortex wording does not match; left unknown for a story-level reading'),
 '297.5': ('BT-006513', 'Lockdown Mini-Episodes', V, 'no story page found (a Lockdown short story page exists for another franchise); left unknown'),
 'GAME-13-DOD': ('BT-006545', 'Doctor Who: Duo of Destruction', V, 'no page under that title (opensearch, status 200, no hit); left unknown'),
 'GAME-13-LIT': ('BT-001387', 'Doctor Who: Lost in Time', V, 'multi-setting game across many eras; no single band; left unknown'),
 'GAME-13-NEM': ('BT-006553', 'Doctor Who: Nemesis', V, 'no page under that title (opensearch, no hit); left unknown'),
 'GAME-13-EOR': ('BT-005347', 'Doctor Who: The Edge of Reality', V, 'Tardis Wiki infobox: London in the 21st and 19th centuries, SS Lucia Minor, Metebelis IV, a Cyber-ship and Mars: multi-setting, not one band; left unknown'),
 'GAME-13-EOT': ('BT-006557', 'Doctor Who: The Edge of Time', V, 'TARDIS.wiki page (read 23 Dec 2026): the TARDIS takes the player through space and time with Weeping Angels and Daleks: multi-setting; left unknown'),
 'NOV-13-AIL3': ('BT-006566', "The TARDIS's Lullaby", V, 'not in the contents of Adventures in Lockdown (TARDIS.wiki page read 23 Dec 2026) and no page under the title; left unknown (not-found candidate)'),
 'NOV-13-AIL2': ('BT-004686', "The Doctor's Diary", V, 'not in the contents of Adventures in Lockdown; the only wiki pages of this title are DWAN short stories of 2014 and 2015 for other Doctors; left unknown'),
 'NOV-13-TSB2': ('BT-006592', "The Solitract's Mirror", 'vortex band (pocket universe)', 'no page under the title (opensearch, no hit); left unknown (not-found candidate)'),
 'NOV-13-15D': ('BT-006607', 'The Hollows of Time', V, 'the only wiki page of this title is a Sixth Doctor audio set in Hollowdean, 1980s England, a different story; no prose page; left unknown'),
 'NOV-13-12AW2': ('BT-006608', "The Kasaavin's Whisper", V, 'not in the contents of Twelve Angels Weeping (TARDIS.wiki, read 23 Dec 2026) and no page under the title; left unknown (not-found candidate)'),
 'MD-13-RW': ('BT-006669', 'The Reality War', V, 'Tardis Wiki infobox setting is 23 May 2025, Conrad\'s World (multi-setting Fifteenth Doctor story); our Thirteenth Doctor cameo wording not matched; left unknown'),
 'MD-13-RW/r177Thir': ('BT-006670', 'The Reality War', V, 'as MD-13-RW; left unknown'),
 'CB-FUG-09': ('BT-006486', 'Moment Mori', 'earth (Jurassic)', 'outside this pass (Earth wording); left unknown'),
 'P31-0518': ('BT-006522', 'Citation Needed', 'alien stored (Pfiig, owner-authoritative)', 'Tardis Wiki infobox setting is the Doctor\'s TARDIS and TARDIS.wiki gives the Target Storybook (story 13, drinks memory) with no planet; the stored Pfiig wording is owner-authoritative, so no change; left unknown for a separate decision'),
 'NOV-13-WTP1': ('BT-006558', 'The Little Dragon of Balthazar', A, 'no page under the title (opensearch, no hit); left unknown (not-found candidate)'),
 'NOV-13-AIL4': ('BT-006559', 'The Lonely Planet', A, 'not in the contents of Adventures in Lockdown; the wiki Lonely Planet is a Tenth Doctor comic (a living planet), a different story; left unknown'),
 'NOV-13-12AW3': ('BT-006561', "The Pting's Feast", H, 'not in the contents of Twelve Angels Weeping; no page under the title; left unknown (not-found candidate)'),
 'NOV-13-AIL5': ('BT-006565', 'The Starlight Messenger', H, 'not in the contents of Adventures in Lockdown; no page under the title; left unknown (not-found candidate)'),
 'CM10-0046': ('BT-005052', 'A Little Help from My Friends', 'earth, London 1969 (stored alien band)', 'Tardis Wiki infobox setting is London, 1969 (Weeping Angels and Autons); the stored Sea Devil Earth wording is owner-authoritative (planet list), so no change; left unknown for a separate decision'),
 'CM01-0476': ('BT-005079', 'Alternating Current', 'earth (Tesla and Edison; stored alien band)', 'wiki infobox empty; characters Tesla and Edison point to Earth, which the owner-authoritative Sea Devil Earth wording does not match; left unknown for a separate decision'),
 'NOV-13-12AW1': ('BT-006666', 'The Redacted', 'unclear', 'the wiki Redacted pieces (Introducing Doctor Who: Redacted) are a transmission to Earth, a different audio; setting not stated; left unknown'),
 'SPIN-ANTH-12AW-R': ('BT-006667', 'The Redacted', 'unclear', 'as BT-006666; left unknown'),
}
EARTH = ['CB-FUG-01', 'CB-FUG-07', 'CB-FUG-10', '282c-13', '289a', 'NOV-13-TSB1', 'GAME-13-DB', 'NOV-13-AIL7', '295b5', 'NOV-13-WTP2', 'NOV-13-AIL6']

def main():
    d = json.load(open(ROOT + '/data/doctor_13.json')); bs = d if isinstance(d, list) else d['beats']
    unk = {b['id']: b for b in bs if b['v2'].get('placeRating') == 'unknown'}
    out = []; corr = []
    for i, b in unk.items():
        if i in DECIDED:
            bt, t, band, rating, why, flag = DECIDED[i]
            out.append([bt, i, t, 'place', b['location'][:90], band, rating, why, flag])
            reason = 'Spatial band pass, batch 4 Thirteenth Doctor (The Dude, 23 Dec 2026): ' + why
            note = '%s: spatial band pass (The Dude, 16:13): %s; band call: %s; the stored value was not changed.%s Step: triage 1 (wikis).' % (WHEN, why, band, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag else '')
            corr += [[i, 'v2.placeRating', json.dumps(rating), reason], [i, 'v2.placeRatingReview', json.dumps(note), reason]]
        elif i in HELD:
            h = HELD[i]; out.append([h[0], i, h[1], 'place', b['location'][:90], h[2], '', h[3], ''])
        elif i in EARTH:
            out.append([b['v2'].get('btId', ''), i, b['title'], 'place', b['location'][:90], 'earth / UK wording (not a band-pass case)', '', 'a named Earth place, outside the vortex / human-alien pass; left unknown', ''])
        else:
            raise SystemExit('unlisted unknown place: ' + i)
    with open(R + 'unrated_batch4_band_pass_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['BT ID', 'legacy beat id', 'story', 'field', 'stored value (unchanged)', 'band call', 'rating', 'finding', 'flag']); w.writerows(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    print(len(out), 'rows;', len(corr) // 2, 'rated')
main()
