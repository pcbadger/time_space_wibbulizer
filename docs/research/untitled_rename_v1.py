#!/usr/bin/env python3
"""Rename 13 unidentified catalogue titles to numbered Untitled beats (The Dude, 23 Dec 2026, 06:38: "we can unpick later").
Appends correction rows (old title kept in v2.titleBeforeCorrection) and writes the crosswalk Chas asked for (PR 159, round 683).
Run on a clean checkout of main's corrections/data/migration; run from the repository root (GL_REPO)."""
import csv, json, os, glob
R = os.environ.get('GL_REPO', '.') + '/'
D = R + 'docs/eyespider_combined_list/'
# (BT id, number, origin class, note)
WORKING = 'known working title (The Dude, 16 Dec 2026, 16:40): placeholder for an untitled entry in a real publication'
UNRES = 'unresolved identity: appears in the appearances list or old JSON; no independent source identified it (Chas and the lookup agents, 23 Dec 2026)'
ITEMS = [
 ('BT-000613', UNRES, 'appearances list: Now We Are Six Hundred (James Goss, 26 Sep 2017), listed under several Doctors; story DW-00265 is shared'),
 ('BT-000625', UNRES, 'appearances list: FASA (Ray Winninger, Sep 1986), listed under several Doctors; story DW-00266 is shared'),
 ('BT-002463', UNRES, 'appearances list: Tales from the TARDIS comic, 31 Jan to 28 Feb 1980'),
 ('BT-003182', WORKING, 'untitled comic in The Doctor Who Fun Book (first-pass CM36-0035, retitled from "Untitled 3")'),
 ('BT-004280', UNRES, 'our slash-title shortening (18 Dec 2026) of "Round Trip part two: After Midnight / Round Trip part one: Before Midnight"; short story'),
 ('BT-004603', UNRES, 'old JSON only (SS-WD-GCS), labelled Fifteen Doctors 15 Stories; no other source'),
 ('BT-004814', UNRES, 'appearances list: The Time Lord Letters (Justin Richards, 29 Sep 2015)'),
 ('BT-004818', UNRES, 'appearances list: The Time Lord Letters (Justin Richards, 29 Sep 2015)'),
 ('BT-004859', UNRES, 'appearances list: Doctor Who The Official Annual 2024 game (7 Sep 2023), listed under the Tenth and the Fourteenth; story DW-03688 is shared'),
 ('BT-004961', WORKING, 'Robert Shearman, "Untitled", Doctor Who Storybook 2007 (Whona contents list, 7 stories, the only story titled Untitled; Chas, 23 Dec 06:41). Wikipedia Tenth Doctor comic stories lists an "Untitled" by Shearman dated 2006 in an unlabelled table: supporting only. First-pass P31-0706 matches the Storybook; numbered owner label kept for now'),
 ('BT-005924', UNRES, 'appearances list: The Brilliant Book 2012 (13 Oct 2011)'),
 ('BT-006402', WORKING, 'untitled backup strip in Titan Twelfth Doctor Year 1 #2 (first-pass CM25-0022, retitled from "Untitled (Titan Twelfth Doctor #2 backup)")'),
 ('BT-006744', UNRES, 'appearances list: Madame Tussauds exhibit (19 Jul 2024)'),
]
def main():
    bt = {x['beat id']: x for x in csv.DictReader(open(R + 'docs/migration/beat_ids_v1.csv', encoding='utf-8-sig'))}
    B = {}
    for f in glob.glob(R + 'data/doctor_*.json'):
        d = json.load(open(f, encoding='utf-8')); d = d if isinstance(d, list) else d['beats']
        for b in d: B[b['id']] = b
    xw = {x['beat id (legacy)']: x for x in csv.DictReader(open(R + 'docs/migration/beat_story_crosswalk_v1.csv', encoding='utf-8-sig'))}
    by_story = {}
    for x in xw.values(): by_story.setdefault(x['story id'], []).append(x['beat id (new)'])
    corr, cw = [], []
    for k, (i, cls, note) in enumerate(ITEMS):
        leg = bt[i]['legacy beat id']; b = B[leg]; new = 'Untitled %04d' % (21 + k); sid = xw[leg]['story id']
        why = 'Renamed to a numbered Untitled to unpick later (The Dude, 23 Dec 2026, 06:38). Origin: %s. Old title kept in v2.titleBeforeCorrection; BT ID and story ID unchanged' % cls
        corr += [[leg, 'v2.titleBeforeCorrection', json.dumps(b['title']), why], [leg, 'title', json.dumps(new), why]]
        sib = [x for x in by_story[sid] if x != i]
        cw.append([i, leg, b['title'], new, sid, sid, len(sib), ' '.join(sib[:12]), ('known working title' if cls is WORKING else 'unresolved identity'), note])
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as fh: csv.writer(fh, lineterminator='\n').writerows(corr)
    with open(R + 'docs/research/untitled_rename_crosswalk_v1.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['BT id', 'legacy beat id', 'old title', 'new title', 'story id before', 'story id after', 'other beats in that story', 'their BT ids (first 12)', 'origin class', 'origin note'])
        w.writerows(cw)
    print(len(corr), 'correction rows;', len(cw), 'crosswalk rows')
if __name__ == '__main__': main()
