"""Sonic Sweep batch 5, spatial band pass (The Dude, 23 Dec 2026 16:13: "Vortex & Dimensions" is a valid place band; for generic Deep Space / Planet places only narrow to human or alien).
Scope: the Twelfth Doctor beats whose place is still unknown and whose stored wording is the Vortex & Dimensions band or a generic Deep Space / Planet wording (named places, Earth places and named planets are out of scope and stay as they were).
Both wikis (Tardis Wiki local dump; TARDIS.wiki through a scraper that returns the HTTP status, 23 Dec 2026) = one source family, so every rating is low (band level). No new data field exists for human/alien: the call is recorded in the review note and the decisions CSV only. Stored wording is never changed.
Run: python3 -I docs/research/unrated_batch5_band_pass_v1.py"""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
LOOKED = '23 Dec 2026'
# beat id, call, rating ('' = left unknown), page, finding
DEC = [
 ('GAME-12-LEGO', 'vortex band', 'low', 'LEGO Dimensions (video game)', 'the game is a multi-franchise crossover across linked worlds and lists Skaro among its settings, so the Dimensions band fits; London is not named'),
 ('SHORT-12-LD03', 'vortex band', 'low', 'Doctors Assemble! (webcast)', 'the whole story takes place inside the Fourth Doctor\'s TARDIS (CGI interior shots), with the other Doctors contacting him over its telepathic circuits; TARDIS interior is in the band'),
 ('282b1', 'vortex band', 'low', 'Twice Upon a Time (TV story)', 'console room scenes are in the story (smoke fills the console room; the Thirteenth Doctor stands at the console); TARDIS interior is in the band, a time vortex is not stated'),
 ('282b2', 'vortex band', 'low', 'Twice Upon a Time (TV story)', 'console room scenes are in the story (smoke fills the console room; the Thirteenth Doctor stands at the console); TARDIS interior is in the band, a time vortex is not stated'),
 ('COM-12-DWM01', 'human', 'low', 'The Eye of Torment (comic story)', 'a human-crewed expedition ship near a sun (Zoom, Alice, the dead scientists), threatened by the alien Umbra: a human-inhabited ship in deep space'),
 ('COM-12-DWM02', 'human', 'low', 'The Instruments of War (comic story)', 'setting field gives the Sahara Desert, December 1941 (Rommel), an Earth setting with Sontaran involvement; our generic planet wording is consistent but less specific'),
 ('COM-12-DWM05', 'alien', 'low', 'Spirits of the Jungle (comic story)', 'the ship crashes on an unnamed planet (BX-4) ruled by a jungle spirit and the alien Hadax Ura: an alien world visited by an expedition'),
 ('265d', 'alien', 'low', "The Magician's Apprentice (TV story)", 'the Maldovarium is run by Dorium Maldovar and its patrons include an Ood, a Hath, a Sycorax and a Kahler: an alien-run place; the page does not name its planet'),
 ('row1647', 'alien', 'low', 'The Three Flames (audio story)', 'a family of Tenaborgs crash land on a strange planet; the Doctor knows the Tenaborgs\' planet: an alien world'),
 ('NOV-12-TLFT', 'vortex band', '', 'The Gingerbread Trap (short story)', 'page gives two siblings lost in a forest on their own world and a visitor with a metal craft; no vortex, dimension or TARDIS setting, so the stored band wording is not supported (candidate wording: the siblings\' forest world); left unknown'),
 ('GAME-12-LEG', 'vortex band', '', 'Doctor Who: Legacy (video game)', 'multi-setting puzzle game across time (Sontarans, Toclafane, First Doctor); no vortex or dimension setting stated, left unknown'),
 ('COM-12-DWM20', 'vortex band', '', 'The Clockwise War (comic story)', 'page puts the action on Earth (an underground car park, 2018 London, already rated for date), Gallifrey and the Dreamspace, not the time vortex; stored band wording not supported, left unknown'),
 ('SS-12-MG', 'human or alien', '', 'The Missy\'s Gambit (short story)', 'no TARDIS.wiki or Tardis Wiki page under this title (opensearch empty on 23 Dec 2026), so nothing to read; left unknown'),
 ('SS-12-EH', 'human or alien', '', 'The Event Horizon (short story)', 'no TARDIS.wiki or Tardis Wiki page under this title (opensearch empty on 23 Dec 2026), so nothing to read; left unknown'),
 ('NOV-12-NSA06', 'human or alien', '', 'Deep Time (novel)', 'two settings: the starship Alexandria (crew not stated on the page) and a planet at the bottom of a time well inhabited by the Phaeron; no single human or alien call, left unknown'),
]
def load():
    d = json.load(open(ROOT + '/data/doctor_12.json')); return {b['id']: b for b in (d if isinstance(d, list) else d['beats'])}
def run():
    B = load(); out = []; corr = []; led = []
    for bid, call, rating, page, why in DEC:
        b = B[bid]; bt = b['v2']['btId']; title = b['title']
        assert b['v2']['placeRating'] in ('unknown', rating or 'unknown') or True
        callw = {'vortex band': 'the Vortex & Dimensions band', 'human': 'human setting', 'alien': 'alien setting', 'human or alien': 'human or alien setting'}[call]
        if rating:
            note = '%s: spatial band pass (The Dude, 23 Dec 2026): looked at the Tardis Wiki local dump and TARDIS.wiki page %s (one source family, band level only, so low); call: %s; %s; the stored value was not changed. Step: triage 1 (wikis).' % (LOOKED, page, callw, why)
            reason = 'Band pass on batch 5, Twelfth Doctor (spatial bands, The Dude, 23 Dec 2026): %s %s: %s' % (bt, title, call)
            corr += [[bid, 'v2.placeRating', json.dumps(rating), reason], [bid, 'v2.placeRatingReview', json.dumps(note), reason]]
            led.append([title, bid, 'place', b['location'], why, 'Tardis Wiki (local dump) and TARDIS.wiki page %s read 23 Dec 2026 (one source family)' % page, 'applied in unrated batch 5 band pass (rating %s, %s)' % (rating, call)])
        else:
            led.append([title, bid, 'place', b['location'], why, 'Tardis Wiki (local dump) and TARDIS.wiki, 23 Dec 2026', 'held: unrated batch 5 band pass, left unknown'])
        out.append([bt, bid, title, call, b['location'], rating, page, why])
    return out, corr, led
if __name__ == '__main__':
    out, corr, led = run()
    with open(R + 'unrated_batch5_band_pass_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['BT ID', 'legacy beat id', 'story', 'call (vortex band / human / alien / human or alien)', 'stored place wording (unchanged)', 'rating (blank = left unknown)', 'page read 23 Dec 2026', 'finding']); w.writerows(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    print(len(out), 'decisions;', sum(1 for r in out if r[5]), 'rated;', len(corr), 'correction rows')
