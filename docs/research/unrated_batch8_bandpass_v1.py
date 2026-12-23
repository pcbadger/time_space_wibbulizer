"""Sonic Sweep batch 8, spatial band pass (The Dude, 23 Dec 2026 16:13: "Vortex and other dimensions is a valid place in our spatial bands; deep space and planet only need narrowing to human or alien").
Scope: Fourth Doctor beats whose place is still unknown and whose stored wording is a generic band (Planet, Deep Space, Vortex and Dimensions, Time Vortex, Pocket Universe, Space, Earth Orbit, unnamed world).
Method: the TARDIS.wiki page of the story (read 23 Dec 2026 through a scraper that returns the real HTTP status; 404 means the page does not exist) and the Tardis Wiki local dump evidence already on file; the two wikis are one source family, so the rating is low (band level only).
No field exists for a human or alien call, so it is recorded in the review note and in unrated_batch8_bandpass_v1.csv; the stored place wording is not changed.
Where the wiki names a different place from the stored band, the beat stays unknown and the correct setting is recorded for a separate decision.
Run once from the branch: python3 -I docs/research/unrated_batch8_bandpass_v1.py"""
import csv, json, os, re
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
LOOKED = '23 Dec 2026'
# beat id -> (band call, finding)  : the beats rated low
RATED = {
 'COM-4-DWM05': ('vortex band (other dimension)', 'TARDIS.wiki page for The Time Witch (comic story): the Fourth Doctor and Sharon are sucked into the blank dimension made by a split in time, where Brimo is held; the planet Nefrin is only her origin'),
 'MD-4-S20': ('vortex band (time eddy)', 'TARDIS.wiki page for The Five Doctors: the Fourth Doctor and Romana are trapped in a time eddy in the time vortex; matches our wording'),
 '91': ('human', 'TARDIS.wiki page for The Face of Evil: a jungle planet whose tribes use artefacts the Doctor recognises as from an Earth survey expedition, so a human colony world'),
 'DEC-1-4TH': ('human', 'TARDIS.wiki page for Crimson Dawn: Mars, terraformed and run by the Ares Corporation (human colony), with an Ice Warrior plot; the page names Mars, which our generic wording does not'),
 'ANN-77-03': ('human', 'TARDIS.wiki page for Inter-Galactic Cat: Space Station Alpha, where the supercomputer Genesis III wants to miniaturise humanity (Earth festival, 2957); a human station in deep space'),
 'DISC-4-03': ('human', 'TARDIS.wiki page for Doctor Who Discovers Space Travel: the TARDIS is grazed by Sputnik in 1957 and the story follows human space exploration; Earth orbit and the solar system'),
 'COM-4-DWM02': ('alien', 'TARDIS.wiki page for City of the Damned: the city of Zombos on the planet Zom, ruled by Moderators over the Zomban people; an alien world'),
 'COM-4-DWM09': ('alien', 'TARDIS.wiki page for The Life Bringer!: the TARDIS lands on an uncharted planet where the Doctor finds Prometheus chained; an off-Earth world, no humans named'),
 'ANN-81-01': ('alien', 'TARDIS.wiki page for Reluctant Warriors: the planet Banto, where a televised war is fought between the Yemite and Thrall tribes; an alien world'),
}
# left unknown, with the reason
DIFFERENT = {  # the wiki names a different place from the stored band
 '77b': 'the wiki gives England, 20th century, not the vortex',
 'COM-4-TVC01': 'the wiki gives Suffingham, England, 1970s (Earth, human), not a botanical planet',
 'COM-4-TVC04': 'the Tardis Wiki gives England in the early 19th century (Earth, human), not a deep-space cruiser',
 'SS-6-OF': 'the Tardis Wiki gives Huntington Manor, England, 1764 (Earth, human), not a planet',
 'PDA-48': 'the Tardis Wiki gives Norswood, southern England (Earth, human), not a colony world',
 'MD-4-STREP': 'the TARDIS.wiki summary puts the Doctor and Sarah on Earth far in her future, after a cataclysm (Earth, human), not in the vortex',
 'ANN-76-04': 'the Tardis Wiki gives the Guerner Transport Ship (a ship, not a cavern world)',
 'COM-4-DWM13': 'the TARDIS.wiki summary is an under-city with Guardian Angels on an unnamed world, not a relay station',
 'SS-4-TSB': 'the TARDIS.wiki summary has the Matrix and the Starship Hyperion III, not a between-frames anomaly',
 'COM-4-DWM08': 'the wiki gives the planet Unicepter IV with a dreamscape, so the band is mixed',
 'COM-4-DWM07': 'the TARDIS.wiki page for The Collector names the Eleventh Doctor and Amy (a different strip with the same title), so it cannot confirm this Fourth Doctor beat',
 'COM-4-DWM04': 'the TARDIS.wiki page gives Spacehog, New Earth and a Dalek battlecraft in the 25th century, not a Werelox world',
 'MD-4-COM-SOTC': 'the wiki gives several settings (Gallifrey, a Silurian Ark, Sontar); not one band',
 'MD-4-COM-SOTC/r489Four': 'the wiki gives several settings (Gallifrey, a Silurian Ark, Sontar); not one band',
 'MD-4-COM-FORG': 'the wiki gives several settings (TARDIS matrix, Giza, a space station, England); not one band',
 'MD-4-COM-FORG/r570Four': 'the wiki gives several settings (TARDIS matrix, Giza, a space station, England); not one band',
 'VMA-21': 'the wiki gives a coffin in limbo, London 1613 and Venice 3278; a multi-setting novel',
 'PDA-68': 'the wiki names a planet where murder is legal and the Sumana setting; the stored deep-space stadium is not confirmed and no human or alien call is stated',
 'P31-0606': 'the stored wording already names the planet P\'tarr; the soldiers are cyber-converted humans on a non-Earth planet, so human or alien is ambiguous',
 'COM-4-DWM14': 'the wiki gives the Festival of Five Planets and a spacecraft; no human or alien call is stated',
 'MD-4-COM-MLDW': 'the wiki page only lists linking material about the TARDIS; no setting is stated',
}
def reason(b, has_ev, evnote):
    if b['id'] in DIFFERENT: return 'wiki names a different place: ' + DIFFERENT[b['id']], 'flag: stored band differs'
    if b['id'] in ('COM-4-WEET', 'GAME-4-FASA2', 'GAME-4-FASA7', 'GAME-4-LEG', 'GAME-4-GOTAS', 'COM-4-TVC06', 'COM-4-TVC07', 'SS-4-15D', 'DEC-4-6TH', 'COM-4-ANN82A', 'ANN-82-02', 'PDA-42', 'COM-4-WEET', 'GAME-4-FASA6'):
        return 'no wiki page found: TARDIS.wiki returned 404 or no match under the titles tried (search and suffixes), and no page in the dump', ''
    if b['id'] == 'NOV-4-ROE': return 'TARDIS.wiki page not found under the title tried (404); the Tardis Wiki dump gives only the Heligan Structure', ''
    return 'the wiki page gives no statement of who lives there or what the setting is' + ((' (dump: ' + evnote + ')') if evnote else ''), ''

def main():
    d = json.load(open(D + '../../data/doctor_04.json', encoding='utf-8')); beats = d['beats'] if isinstance(d, dict) else d
    ev = {}
    for r in csv.DictReader(open(R + 'unrated_batch8_fourth_evidence_v1.csv', encoding='utf-8')): ev.setdefault(r['story'], []).append(r)
    gen = re.compile(r'^(Planet|Deep Space|Vortex|Time Vortex|Pocket Universe|Space|Unnamed|TARDIS adrift|Gallifrey Space|Earth Orbit)', re.I)
    out = []; corr = []; led = []
    for b in beats:
        if b['v2'].get('placeRating') != 'unknown' or not gen.match(b['location']): continue
        stored = b['location']
        if b['id'] in RATED:
            call, why = RATED[b['id']]
            note = '%s: spatial band pass (The Dude, 23 Dec 16:13): looked at the TARDIS.wiki page (read 23 Dec 2026, status 200) and the Tardis Wiki dump (one source family, so low is the most a band-level reading gives); %s; band call: %s; the stored value was not changed. Step: triage 1 (wikis).' % (LOOKED, why, call)
            rsn = 'Spatial band pass, batch 8 Fourth Doctor (Sonic Sweep, The Dude, 23 Dec 2026 16:13): %s' % why
            corr += [[b['id'], 'v2.placeRating', json.dumps('low'), rsn], [b['id'], 'v2.placeRatingReview', json.dumps(note), rsn]]
            led.append([b['title'], b['id'], 'place', stored, why, 'TARDIS.wiki page read %s (one source family with the Tardis Wiki dump)' % LOOKED, 'applied in spatial band pass (rating low, band call %s)' % call])
            out.append([b['id'], b['title'], stored[:90], 'low', call, why, 'triage 1 (wikis)'])
        else:
            evn = '; '.join(sorted({r['setting note'][:60] for r in ev.get(b['title'], []) if r['setting note'] and 'page summary' not in r['setting note']}))[:90]
            why, flag = reason(b, bool(ev.get(b['title'])), evn)
            out.append([b['id'], b['title'], stored[:90], '', '', why + (' [' + flag + ']' if flag else ''), ''])
    with open(R + 'unrated_batch8_bandpass_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'stored place (unchanged)', 'rating', 'band call', 'finding or reason left unknown', 'step']); w.writerows(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
    print(len(out), 'candidates;', len(corr) // 2, 'rated;', len(out) - len(corr) // 2, 'left unknown')
if __name__ == '__main__': main()
