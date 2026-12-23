"""Sonic Sweep batch 9, spatial band pass (23 Dec 2026, The Dude 16:13: Vortex & Dimensions is a valid band; Deep Space and Planet only need a human-or-alien call).
Run once from the worktree: GL_REPO=$PWD python3 -I docs/research/unrated_batch9_seventh_band_pass_v1.py
Both wikis (Tardis Wiki dump, TARDIS.wiki) were read; they are one source family, so low is the most a band-level reading gets here. Short facts only, no page text.
No field for human or alien exists in the data, so the call is recorded in the review text and in the band-pass CSV only."""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep; D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
SRC = 'Tardis Wiki dump and TARDIS.wiki (pages read 23 Dec 2026, one source family)'; LOOKED = '23 Dec 2026'
# rated: (beat id, band call, finding)
RATED = [
 ('MD-7-COM-FORG', 'vortex band', 'The Forgotten (comic story): the Tardis Wiki setting list opens with the TARDIS matrix and TARDIS.wiki has the Doctor in a museum of his own lives, which fits a memory museum inside the TARDIS matrix; band-level only, other settings (Giza, England 1972) are also listed'),
 ('MD-7-COM-FORG/r54Seve', 'vortex band', 'The Forgotten (comic story, second beat for the same story): same reading as the first beat'),
 ('MD-7-COM-MLDW', 'vortex band', 'The Many Lives of Doctor Who (comic story): the Tardis Wiki setting is the Doctor\'s TARDIS and TARDIS.wiki has the Doctor looking back midway through a regeneration; supports a TARDIS-interior band setting'),
 ('NOV-7-RE', 'alien', 'The Ripple Effect (short story): both wikis put it on Skaro, now a centre of learning run by peace-loving Daleks; an alien world'),
 ('COM-7-DWM07', 'alien', 'Planet of the Dead (comic story): both wikis put it on the planet Adeki, in an old city of the metamorphic Adekians; an alien world'),
 ('COM-7-DWM30', 'alien', 'Pureblood (comic story): both wikis put it on Sontara and a Sontaran flagship fleeing the Rutans; an alien setting'),
 ('VNA-13', 'human', 'Deceit (novel): the Tardis Wiki setting is Arcadia in 2573 and TARDIS.wiki has an Earth-run empire and human-held corporations during the Second Dalek War; a human colony'),
]
# held (stay unknown): (beat id, finding, flag)
HELD = [
 ('TLV-7TH-01', 'Time Lord Victorious: The Knight, the Fool and the Dead (BT-003516): no page under this title on either wiki; Chas says it is the Tenth Doctor; band cannot be checked', ''),
 ('MD-7-YB93', 'Echoes of Future Past (short story): Tardis Wiki setting is 76 Totter\'s Lane in 1963, Earth, not the vortex; stored band wording is not supported', 'wiki disagrees'),
 ('MD-7-YB93/r38Seve', 'Echoes of Future Past (second beat): same, Totter\'s Lane 1963', 'wiki disagrees'),
 ('MD-7-STREP', 'Categorical Imperative (short story): a christening on Earth with Sarah; no vortex or dimension setting in the summary', 'wiki disagrees'),
 ('MD-7-STREP/r49Seve', 'Categorical Imperative (second beat): same', 'wiki disagrees'),
 ('SS-11-LD02', 'The Best of Days (short story): Rome, 17 December 47 BC (Saturnalia), not the vortex', 'wiki disagrees'),
 ('NOV-12-LD02', 'The Best of Days (second beat): the wiki setting is Rome, 47 BC (human), not a colony ship on a Deep Space floor', 'wiki disagrees'),
 ('SS-7-TLFT', 'Jak and the Wormhole (short story): publisher summary has a farm and a device whisking Jak away; no setting that settles a vortex band', ''),
 ('COM-7-DWM03', 'The Crossroads of Time (comic story): the TARDIS and Death\'s Head land on an uninhabited moon after colliding in the vortex; a moon, not the band', 'wiki disagrees'),
 ('NOV-7-COT', 'The Crossroads of Time (second beat, same story): same moon', 'wiki disagrees'),
 ('COM-7-DWM13', 'Stairway to Heaven (comic story): the Chardaz Museum of Modern Art and a domed park; a named place, not the band', 'wiki disagrees'),
 ('COM-7-DWM15', 'Train-Flight (comic story): London in 1990, a train sidetracked by the Kalik; not the band', 'wiki disagrees'),
 ('MD-7-COM-SOTC', 'Supremacy of the Cybermen (comic story): many settings (Karn, Gallifrey, Sontar, Cyber-planets); too mixed for the band', ''),
 ('MD-7-COM-SOTC/r148Seve', 'Supremacy of the Cybermen (second beat): same', ''),
 ('COM-7-DH', 'The Incomplete Death\'s Head (comic story): an unknown location reached by matter transporter; no band support', ''),
 ('GAME-DOTDb', 'Destiny of the Doctors (video game): Tardis Wiki setting is Siralos; the corridors are not confirmed', ''),
 ('VNA-04', 'Timewyrm: Revelation (novel): Tardis Wiki setting is Cheldon Bonniface and the Moon in 1992; the mindscape part is not enough for the band', 'wiki disagrees'),
 ('COM-7-DWM25', 'A Glitch in Time (comic story): both wiki summaries are empty', ''),
 ('COM-7-DWM34', 'Uninvited Guest (comic story): an unnamed planet and a ball of Eternals; not the band', 'wiki disagrees'),
 ('SS-4-CE', 'Continuity Errors (short story): Tardis Wiki setting is New Alexandria; not the band', 'wiki disagrees'),
 ('SS-7-RUMP', 'Rumpelstiltskin (Time Lord Fairy Tales): no page under this title on TARDIS.wiki (404) or in the dump; cannot check', ''),
 ('MD-7-STXMAS', 'The Feast of Seven... Eight: the page is The Feast of Seven... Eight and Nine; a Christmas dinner of the Doctors with no setting given; the band is not supported', ''),
 ('COM-7-YB94', 'The Last Word (comic story): mixed settings (TARDIS in the vortex, London 1981, the 57th century); not a single place', ''),
 ('COM-7-DWM01', 'A Cold Day in Hell! (comic story): the luxury planet A-Lux, 40th century, Ice Warriors; neither wiki says whether the inhabitants are human, so no call', ''),
 ('COM-7-DWM02', 'Redemption! (comic story): both wiki summaries are empty', ''),
 ('COM-7-DWM04', 'Claws of the Klathi! (comic story): the Tardis Wiki setting is London on 12 September 1851, human; our wording says a Klathi planet outpost', 'wiki disagrees'),
 ('COM-7-DWM17', 'Fellow Travellers (comic story): Tardis Wiki setting is Smithwood Manor, Earth; our wording says a frontier caravan planet', 'wiki disagrees'),
 ('COM-7-DWM21', 'Party Animals (comic story): travels to Maruthea for a birthday party; neither wiki says whether Maruthea is human or alien', ''),
 ('SS-11-15D', 'The Girl Who Stole the Stars (short story): Tardis Wiki setting is Beltinge in Kent, 21st century, human; our wording says a celestial observatory in deep space', 'wiki disagrees'),
 ('PDA-29-7TH', 'Independence Day (novel): Tardis Wiki setting is Mendeb Two and Three, 30th century; the publisher summary does not say human or alien', ''),
 ('SS-7-TCE', 'The Chaos Engine (short story): no page under this title (the wiki search finds only an unrelated Marvel novel); cannot check', ''),
 ('SS-7-TSB', 'The Darkling (short story): no page found on either wiki; cannot check', ''),
 ('SPIN-ANTH-TSB-D', 'The Darkling (second beat): same', ''),
 ('SS-7-POE', 'The Price of Everything (short story, a Bernice Summerfield story): TARDIS.wiki summary says only "to be added"; no call', ''),
]
def beats():
    return {b['id']: b for b in json.load(open(os.path.join(ROOT, 'data', 'doctor_07.json'), encoding='utf-8'))['beats']}
if __name__ == '__main__':
    B = beats(); corr = []; led = []; out = []
    for bid, call, finding in RATED:
        b = B[bid]; assert b['v2'].get('placeRating') == 'unknown', bid
        note = '%s: spatial band pass (The Dude, 16:13): looked at %s; %s; band call: %s; the stored value was not changed; low because band-level only and one source family. Step: triage 1 (wikis).' % (LOOKED, SRC, finding, call)
        reason = 'Spatial band pass, batch 9 Seventh Doctor (Sonic Sweep, The Dude, 23 Dec 2026): %s' % finding
        corr += [[bid, 'v2.placeRating', json.dumps('low'), reason], [bid, 'v2.placeRatingReview', json.dumps(note), reason]]
        led.append([b['title'], bid, 'place', b['location'], finding, SRC, 'applied in the spatial band pass (rating low, %s)' % call])
        out.append([bid, b['title'], 'place', b['location'], 'low', call, finding, 'applied'])
    for bid, finding, flag in HELD:
        b = B[bid]; assert b['v2'].get('placeRating') == 'unknown', bid
        out.append([bid, b['title'], 'place', b['location'], 'unknown', '', finding, 'held: wiki disagrees with the stored wording' if flag else 'held: no band or human/alien call supported'])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    with open(R + 'unrated_batch9_seventh_band_pass_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'field', 'stored value (unchanged)', 'rating', 'band call (vortex band, human or alien)', 'finding (short facts)', 'outcome']); w.writerows(out)
    print(len(RATED), 'rated;', len(HELD), 'held;', len(corr), 'correction rows')
