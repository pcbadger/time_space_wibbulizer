"""Spatial band pass, batch 6 Sixth Doctor (The Dude, 23 Dec 2026 16:13, "Yes please" to: rate the Vortex & Dimensions band, and narrow generic Deep Space / Planet places to human or alien).
Only fields now v2.placeRating == "unknown" are touched, and only when the stored band agrees with the call (y 11.x = human worlds, 12.x = alien worlds, about -3 = Vortex). Stored values are never changed here.
Where the wiki and the stored band disagree the beat stays unknown and is listed with the reason. Source: Tardis Wiki local dump and TARDIS.wiki (one source family), so low at most.
Writes unrated_batch6_band_pass_v1.csv, correction rows and ledger rows. Run once from a clean worktree: python3 -I docs/research/band_pass_batch6_v1.py"""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
WHEN = '23 Dec 2026'
V = 'vortex'; H = 'human'; A = 'alien'
# id -> (call, finding, page)
RATE = {
 'MD-6-COM-FORG': (V, 'the museum of the Doctor\'s lives lies in the TARDIS matrix (setting list: TARDIS matrix, the Doctor\'s TARDIS), so the Vortex & Dimensions band holds', 'The Forgotten (comic story)'),
 'MD-6-COM-FORG/r26Sixt': (V, 'the museum of the Doctor\'s lives lies in the TARDIS matrix (setting list: TARDIS matrix, the Doctor\'s TARDIS), so the Vortex & Dimensions band holds', 'The Forgotten (comic story)'),
 'COM-6-DWM04': (V, 'a land of make-believe where nothing is real, entered through the Cabinet of Astrolabus: a pocket reality, so the Vortex & Dimensions band holds', 'Once Upon a Time-Lord (comic story)'),
 'MD-6-COM-MLDW': (V, 'the linking story is set midway through a regeneration, with the Doctor looking back from the TARDIS (setting: the Doctor\'s TARDIS), so the Vortex & Dimensions band holds', 'The Many Lives of Doctor Who (comic story)'),
 'COM-6-DWM18': (H, 'set aboard the Mayflower on 7 January 2321, a human starship, matching our human worlds band', 'Profits of Doom! (comic story)'),
 'COM-6-DWM05': (A, 'on the primitive planet Actinon in the 82nd century with a Draconian\'s quest, an alien world, matching our alien worlds band', 'War-Game (comic story)'),
 'COM-6-DWM11': (A, 'on the planet Sylvaniar, home of large-eyed yellow-skinned humanoids, an alien world, matching our alien worlds band', 'Exodus (comic story)'),
 'COM-6-DWM12': (A, 'in the castle on the planet Sylvaniar, an alien world, matching our alien worlds band', 'Revelation! (comic story)'),
 'COM-6-DWM13': (A, 'in the castle on the planet Sylvaniar, an alien world, matching our alien worlds band', 'Genesis! (comic story)'),
 'COM-6-DWM19': (A, 'at the party of the Lorduke of Zazz on ZazzZazz\'s moon, an alien world, matching our alien worlds band', 'The Gift (comic story)'),
 'SS-3-FV': (A, 'on the leisure world of Krennos, an alien world, matching our alien worlds band', 'Face Value (short story)'),
 'ANN-77-06': (A, 'on the planet Belstar between the warring Deba and Siros species, an alien world, matching our alien worlds band', 'Battle Planet (short story)'),
 'S23-PLAN-2': (A, 'the novel is set on Tranquela (wiki setting), an alien world, matching our alien worlds band', 'The Ultimate Evil (novel)'),
 'NOV-6-GB06b': (A, 'the Rani plans her experiment somewhere deep in the universe (gamebook blurb), an alien-run base, matching our alien worlds band', 'Race Against Time (novel)'),
}
# left unknown, with the reason (stored band and wiki disagree, or the page gives no setting)
HELD = {
 'COM-6-DWM01': 'The Shape Shifter is set on Venus in the 82nd century (human colony, band 09 Inner Solar System), not an alien world; our stored band is 12 alien worlds. Left unknown; band question for The Dude',
 'COM-6-DWM09': 'The Warrior\'s Story is set on Xaos, the oldest planet in Mutter\'s Spiral (an alien world), but our stored band is 11 human worlds (Deep Space tavern). Left unknown; band question for The Dude',
 'COM-6-DWM10': 'Frobisher\'s Story is set on the planet Vespin (an alien world), but our stored band is 11 human worlds (Deep Space tavern). Left unknown; band question for The Dude',
 'GAME-6-RG': 'The Rebel\'s Gamble blurb sends the Doctor to America at the time of the Civil War (Earth), but our stored place is an alien rebel world (band 12). Left unknown; the stored place looks wrong, listed for a separate decision',
 'COM-6-DWM03': 'Polly the Glot is set at a space terminal and on Galena (Ringway Carnival); the wiki does not say whether the people are human or alien. Left unknown',
 'COM-6-DWM07': 'Kane\'s Story mixes an unnamed 82nd century planet and New York 1985 (flashback). Left unknown: not one setting',
 'COM-6-DWM08': 'Abel\'s Story is set on Altair IV in the 82nd century; the wiki does not say human or alien. Left unknown',
 'COM-6-DWM14': 'Nature of the Beast! is set on an unnamed remote planet; the wiki does not say human or alien. Left unknown',
 'COM-6-DWM15': 'Time Bomb: the wiki summary names no setting for the Sixth Doctor strip (the time cannon is not a place). Left unknown',
 'COM-6-DWM06': 'Funhouse: a building with cruel games; the wiki gives no setting that supports the Vortex & Dimensions band. Left unknown',
 'COM-6-DWM16': 'Salad Daze: the wiki says Peri\'s reality-warp vegetables; no place. Left unknown',
 'MD-6-STREP': 'Categorical Imperative: the wiki puts the Fourth Doctor and Sarah at a christening, with no vortex or dimension setting. Left unknown',
 'MD-6-STREP/r65Sixt': 'Categorical Imperative: the wiki puts the Fourth Doctor and Sarah at a christening, with no vortex or dimension setting. Left unknown',
 'MD-6-COM-SOTC': 'Supremacy of the Cybermen: multi-setting (Gallifrey, Karn, prehistoric Earth, Sontar, Cyber-Earth); not the Vortex band. Left unknown',
 'NOV-6-GB01b': 'Search for the Doctor: the Sixth Doctor faces Omega, but neither wiki says Omega\'s domain is the setting. Left unknown',
 'SS-6-BATB': 'Beauty and the Beast: TARDIS.wiki page names no setting (Annual 1986, Sixth Doctor and Peri). Left unknown',
 'SS-6-3LS': 'The Three Little Sontarans: a Rutan and a Sontaran at a power plant; no human or alien call is possible and the wiki gives no Sixth Doctor. Left unknown',
 'DEC-3-7TH': 'Fegovy: both wiki pages give no setting. Left unknown',
 '145d2b': 'The Ultimate Adventure: multi-setting (Skaro, London 1980s, Altair III, Paris 1789 and more). Left unknown',
 'row207': 'The Red House: an unnamed planet with werewolves; the wiki does not say human or alien. Left unknown',
 'row209': 'The Brink of Death: multiple planets (Zastros 9, Plestinious), a split candidate. Left unknown',
 'SS-6-SSK': 'The Star-Seeker: no page on either wiki (opensearch finds nothing on TARDIS.wiki). Left unknown',
 'SS-6-TIS': 'The Infinite Spectrum: no page on either wiki (opensearch finds nothing on TARDIS.wiki). Left unknown',
 'SS-6-CC': 'The Cat\'s Cradle: no page on either wiki (opensearch finds nothing on TARDIS.wiki). Left unknown',
 'MD-6-STXMAS': 'The Feast of Seven... Eight (and Nine): a Short Trips Christmas story; the wiki gives no setting. Left unknown',
 'COM-6-TITAN': 'The Last Word: the wiki page is a Seventh Doctor strip, no Sixth Doctor setting. Left unknown',
 'DEC-1-6TH': 'The Time of Your Life: no page on either wiki under this title. Left unknown',
 'NOV-6-GB02b': 'Crisis in Time: no page on either wiki. Left unknown',
 'NOV-6-GB02a': 'Crisis in Time: no page on either wiki. Left unknown',
 'GAME-6-MOT': 'The Mines of Terror: no page on either wiki. Left unknown',
}
def run():
    beats = {b['id']: b for b in json.load(open(ROOT + '/data/doctor_06.json', encoding='utf-8'))['beats']}
    out = []
    for bid, (call, why, page) in RATE.items():
        b = beats[bid]; assert b['v2']['placeRating'] == 'unknown', bid
        y = b['y']; ok = (call == V and y < 0) or (call == H and 11 <= y < 12) or (call == A and 12 <= y < 13); assert ok, (bid, y, call)
        label = {'vortex': 'Vortex & Dimensions band', 'human': 'human (band 11)', 'alien': 'alien (band 12)'}[call]
        out.append([bid, b['title'], b['v2'].get('media') or '', 'place', b['location'][:90], 'low', 'wiki page already on file (Tardis Wiki dump or TARDIS.wiki; one source family)', page, 'band call: %s; %s' % (label, why), '', call])
    for bid, why in HELD.items():
        b = beats.get(bid)
        if b is None or b['v2']['placeRating'] != 'unknown': continue
        out.append([bid, b['title'], b['v2'].get('media') or '', 'place', b['location'][:90], '', '', '', why, 'skipped: band pass', ''])
    return out
if __name__ == '__main__':
    out = run()
    with open(R + 'unrated_batch6_band_pass_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value (unchanged)', 'rating', 'source family', 'page', 'finding', 'flag', 'band call']); w.writerows(out)
    corr = []; led = []
    for r in out:
        bid, title, med, field, stored, rating, src, page, why, flag, call = r
        if not rating:
            led.append([title, bid, field, stored, why, 'spatial band pass, batch 6 (%s): no support' % WHEN, 'held: band pass, left unknown']); continue
        reason = 'Spatial band pass, batch 6 Sixth Doctor (The Dude, 23 Dec 2026 16:13): %s' % why
        note = '%s: band-level pass (The Dude, 23 Dec 2026); looked at %s (%s) for %s; %s; rated low, the most a one-family band call gives; the stored value was not changed. Step: triage 1 (wikis).' % (WHEN, 'Tardis Wiki (local dump) and TARDIS.wiki, one source family', page, title, why)
        corr += [[bid, 'v2.placeRating', json.dumps('low'), reason], [bid, 'v2.placeRatingReview', json.dumps(note), reason]]
        led.append([title, bid, field, stored, why, 'wiki page already on file (one source family)', 'applied in spatial band pass, batch 6 (rating low, %s)' % call])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    print(sum(1 for r in out if r[5]), 'rated;', sum(1 for r in out if not r[5]), 'held;', len(corr), 'correction rows')
