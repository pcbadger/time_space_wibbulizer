"""Sonic Sweep batch 10, spatial band pass (The Dude, 23 Dec 2026, 16:13: Vortex & Dimensions is a valid band; generic Deep Space / Planet beats only need narrowing to human or alien).
Scope: the Eighth Doctor beats whose v2.placeRating is still "unknown" and whose stored place is in the Vortex & Dimensions / Time Vortex band or is a generic Deep Space / Planet wording. Other unknowns (named places) are left to the other passes.
Sources: the Tardis Wiki local dump and the TARDIS.wiki page of the same story (read 23 Dec 2026 through a scraper that returns the real HTTP status; a 404 is a page that does not exist under that title). One source family, so low is the ceiling.
No stored place wording is changed. The human/alien call has no data field (placement bands 11 human planets / 12 alien planets are derived from the planets list by the builder, not stored per beat), so the call is recorded only in v2.placeRatingReview and the decisions CSV.
Idempotent: skips rows already appended. Run from the worktree root: python3 -I docs/research/unrated_batch10_band_pass_v1.py"""
import csv, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
LOOKED = '23 Dec 2026'
NOTE = 'Spatial band pass note, batch 10 Eighth Doctor (Sonic Sweep, The Dude, 23 Dec 2026; field left unknown, review note only): '
PLAN = 'Unrated review batch 10, Eighth Doctor (Sonic Sweep, The Dude, 23 Dec 2026, spatial band pass; plan: ladder amended on PR 144): '
SRC = 'Tardis Wiki (local dump) and TARDIS.wiki (one source family)'

# (legacy id, story, page, rating, band call, finding). rating '' = left unknown.
ROWS = [
 ('BF-MR052', 'Scherzo', 'Scherzo (audio story)', 'low', 'vortex & dimensions band', 'the wiki page puts the story in the Divergent Universe, outside our universe, which fits our Vortex & Dimensions band; band-level only'),
 ('BF-MR053', 'The Creed of the Kromon', 'The Creed of the Kromon (audio story)', 'low', 'vortex & dimensions band', 'the wiki page setting is Zone Eutermes and the Interzone in the Divergent Universe, outside our universe, which fits our Vortex & Dimensions band; band-level only'),
 ('BF-DE3-2', 'Dark Eyes 3: The Reviled', 'The Reviled (audio story)', 'low', 'human', 'the wiki page sets it on a world retaken by its native Ramossans from human colonists, with an Earth Alliance Grand Administrator: a human colony world; human, band-level only'),
 ('row1727', 'The Rulers of the Universe', 'The Rulers of the Universe (audio story)', 'low', 'alien', 'the wiki page puts it in deep space where a clandestine society faces an ancient and powerful alien force (the Sanukuma); alien, band-level only (it could be argued either way)'),
 ('EDA-60', 'The Book of the Still', 'The Book of the Still (novel)', '', '', 'the blurb has Anji alone on a doomed planet and the wiki setting lists the Museum of Locks, Lebenswelt and Earth\'s sun, 4009, so our Faction Paradox Archive in the vortex band is not clearly the setting; left unknown'),
 ('EDA-61', 'The Branch', '', '', '', 'no page in the Tardis Wiki dump and no TARDIS.wiki page under the title tried (404); nothing to rate'),
 ('SS-8-TLFT', 'Snow White and the Seven Keys to Doomsday', 'Snow White and the Seven Keys to Doomsday (TLFT short story)', '', '', 'TARDIS.wiki page (200) sets it on the planet Winter, a named planet, not a storybook realm; left unknown, the correct setting is the planet Winter'),
 ('SS-8-TLFT-SB', 'Sleeping Beauty', '', '', '', 'TARDIS.wiki returned 404 for the title tried (Sleeping Beauty (TLFT short story)) and the Tardis Wiki dump has no page; nothing to rate'),
 ('TLV-8TH-02', 'Time Lord Victorious: All Flesh is Grass', 'All Flesh is Grass (novel)', '', '', 'the wiki setting is the planet Birinji (a dead world with a biodome), a named planet, not the vortex band; left unknown'),
 ('TLV-8TH-01', 'Time Lord Victorious: The Knight, The Fool and The Dead', 'The Knight, The Fool and The Dead (novel)', '', '', 'the wiki setting lists Andalia, Mordeela and Chalskal\'s flagship and the Doctor is the Tenth (Chas, 09:38); the vortex-band wording is not supported; left unknown'),
 ('ST-BF-15-8TH', 'The End', 'The End (short story)', '', '', 'the wiki setting is the Institute of Time, not clearly the vortex or outside time; left unknown'),
 ('SS-8-TLFT-SB', 'Sleeping Beauty', '', '', '', ''),
 ('ST-BF-12-8TH', "The Man Who Wasn't There", "The Man Who Wasn't There (audio story)", '', '', 'the wiki setting is Earth (Tanganyika 1859, America 1865, Valencia 1860s, Cairo 1874), not the Divergent Universe; left unknown, the correct setting is historical Earth'),
 ('BF-MR063', 'The Next Life', 'The Next Life (audio story)', '', '', 'the wiki summary gives an island and the richest man in the galaxy, with nothing that places it in the Divergent Universe; left unknown'),
 ('ST-SS-8TH-TVE', 'The Time Vortex Engine', '', '', '', 'no page in the Tardis Wiki dump and none on TARDIS.wiki under the titles tried (404); nothing to rate'),
 ('BF-MR275', 'The End of the Beginning', 'The End of the Beginning (audio story)', '', '', 'the wiki setting lists Syria 1911, Io in the 51st century and London 1999, no single setting (as Chas noted); left unknown'),
 ('BF-DE4-4a', 'Dark Eyes 4: Eye of Darkness', 'Eye of Darkness (audio story)', '', '', 'the TARDIS.wiki page (200) gives no setting for the Dalek flagship; left unknown'),
 ('GAME-8-LEG', 'Doctor Who: Legacy', '', '', '', 'no page found on either wiki under the titles tried (TARDIS.wiki 404); nothing to rate'),
 ('EDA-23', 'Dominion', 'Dominion (novel)', '', '', 'the wiki setting is Sweden, 31 July 1999, so our generic Planet wording is not the setting; left unknown, the correct setting is Earth (human)'),
 ('ST-BF-06-8TH', 'The Price of Everything', 'The Price of Everything (short story)', '', '', 'the TARDIS.wiki page is a Bernice Summerfield short story in Life During Wartime with no Eighth Doctor (already flagged as misfiled); left unknown'),
 ('EDA-69', 'The Bone of Contention', 'The Bone of Contention (audio story)', '', '', 'the TARDIS.wiki page is a Bernice Summerfield audio set on the Clutch, no Eighth Doctor (already flagged as misfiled); left unknown'),
 ('ST-BBC-STS-8TH-B', 'Repercussions', 'Repercussions... (short story)', '', '', 'the TARDIS.wiki page puts the Eighth Doctor and Charley on an airship in the heart of the time vortex, not on a planet, which disagrees with our Planet wording; left unknown and flagged'),
 ('EDA-33', 'Vanishing Point', 'Vanishing Point (novel)', '', '', 'an unnamed planet whose society was built by an exiled human geneticist as a prison for alien souls, so human or alien is genuinely unclear; left unknown'),
 ('BF-MR092', 'Absolution', 'Absolution (BFM audio story)', '', '', 'the wiki setting is Utebbadon-Tarria, not Eutropia as our wording says; left unknown and flagged'),
 ('EDA-26-8THa', 'Interference - Book Two: The Hour of the Geek', 'The Hour of the Geek (novel)', '', '', 'the TARDIS.wiki page splits the story between the Frontier and Earth in 1996, so no single band; left unknown'),
 ('row1485', 'Master!', 'Master! (audio story)', '', '', 'a psychic forest in Gallifrey affairs, no setting line on the page; left unknown'),
 ('BF-DE4-4b', 'Dark Eyes 4: Eye of Darkness', 'Eye of Darkness (audio story)', '', '', 'the TARDIS.wiki page gives no setting for the Gallifrey perimeter; left unknown'),
]


def main():
    seen = set(); rows = []
    for r in ROWS:
        if r[0] in seen: continue
        seen.add(r[0]); rows.append(r)
    ids = {}
    with open(ROOT + '/docs/migration/beat_ids_v1.csv', encoding='utf-8-sig') as f:
        for x in csv.DictReader(f): ids[x['legacy beat id']] = x['beat id']
    d = json.load(open(ROOT + '/data/doctor_08.json', encoding='utf-8')); bs = d if isinstance(d, list) else d['beats']
    B = {b['id']: b for b in bs}
    corr = []; dec = []
    for lid, story, page, rating, call, finding in rows:
        b = B[lid]; v = b['v2']
        assert v.get('placeRating') == 'unknown', (lid, v.get('placeRating'))
        bt = ids.get(lid, '')
        stored = b['location']
        why = PLAN + 'hand reading: ' + (page + ': ' if page else '') + finding + ' (' + SRC + ', read ' + LOOKED + ')'
        why = why.replace('read ' + LOOKED + ')', 'read ' + LOOKED + ')')
        label = f"{bt} {story}" if bt else story
        if rating:
            rev = (f"{LOOKED}: spatial band pass (The Dude): looked at {SRC} (rated {rating}); {story}: {finding}; band call: {call}; the stored value was not changed. Step: triage 1 (wikis).")
            corr.append((lid, 'v2.placeRating', json.dumps(rating), PLAN + 'band call ' + call + ': ' + finding))
            corr.append((lid, 'v2.placeRatingReview', json.dumps(rev), PLAN + 'band call ' + call + ': ' + finding))
            step = 'triage 1 (wikis)'; find = 'hand reading: ' + finding + '; band call: ' + call
        else:
            rev = (f"{LOOKED}: spatial band pass (The Dude): looked at {SRC} (left unknown): {finding}; the stored value was not changed.")
            corr.append((lid, 'v2.placeRatingReview', json.dumps(rev), NOTE + finding))
            step = ''; find = 'band pass, left unknown: ' + finding
        dec.append([lid, story, v.get('media') or '', 'place', stored[:90], rating, SRC if rating else '', page, find, '', step])
    main_path = R + 'unrated_batch10_eighth_decisions_v1.csv'
    with open(main_path, encoding='utf-8') as f: main = list(csv.reader(f))
    if any(r[8].startswith('band pass') or 'band call' in r[8] for r in main[1:] if len(r) > 8 and r[0] in seen and r[3] == 'place'): print('already applied'); return
    n = 0
    for r in main[1:]:
        for d_ in dec:
            if r[0] == d_[0] and r[3] == 'place' and not r[5]:
                if d_[5]: r[5:] = d_[5:]   # rated: rating, source family, page, finding, flag, step
                else: r[8] = r[8] + ' | ' + d_[8]   # left unknown: keep the earlier flag and finding, add the band-pass reading
                n += 1
    with open(main_path, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(main)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerows(corr)
    print(n, 'decision rows updated;', sum(1 for r in dec if r[5]), 'rated')

if __name__ == '__main__':
    main()
