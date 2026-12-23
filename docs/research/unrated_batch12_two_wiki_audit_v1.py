"""Sonic Sweep batch 12, pass 3 two-wiki audit (The Dude, 23 Dec 2026: "do not forget there is more than one wiki").
Writes unrated_batch12_two_wiki_audit_v1.csv: every field batch 12 rated (BT ID, title, pass, rating) with the wiki(s) the rating used and what the OTHER wiki
(Tardis Fandom live page, or TARDIS.wiki) says, for the stories checked on 23 Dec 2026. Facts only, nothing quoted. The two wikis are one source family: agreement never lifts a rating above medium.
Also applies the two corrections the audit found (append-only rows in beat_corrections_v1.csv, ledger rows):
 - NOV-11-NSA15 The Dalek Generation, date: the earlier 'none' rested on '349', which is the planet Sunlight 349, not a year: no year is given, so the date is unknown again.
 - NOV-11-NSA02 Night of the Humans, date: the year the wiki gives is 250339 (the earlier note said 2503, a truncated read); rating none is unchanged, the note is corrected.
Run once from the batch worktree: python3 -I docs/research/unrated_batch12_two_wiki_audit_v1.py"""
import csv, importlib.util, json, os
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
spec = importlib.util.spec_from_file_location('b12', R + 'unrated_batch12_eleventh_v1.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
REG = {r['legacy beat id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'docs', 'migration', 'beat_ids_v1.csv'), encoding='utf-8-sig'))}
dec = list(csv.DictReader(open(R + 'unrated_batch12_eleventh_decisions_v1.csv', encoding='utf-8')))
P3 = set(M.HAND3)
P2 = set(M.HAND) - P3
# second wiki results (23 Dec 2026): story -> (second wiki, what it gives, outcome)
F = 'Tardis Fandom (live page)'; T = 'TARDIS.wiki'
SECOND = {
 'Night Terrors': (F, 'a council estate flat in England, 2011; no estate is named (filming at Bristol is mentioned)', 'partly agrees: the other wiki names no estate, so the Rowbarton versus Sandringham difference rests on TARDIS.wiki alone'),
 'The Big Bang': (F, 'museum scenes 1996; final scenes 2010', 'agrees'),
 'The Girl Who Waited': (F, 'Apalapucia and the Two Streams Facility; no year', 'agrees (date none)'),
 'The God Complex': (F, 'a 1980s Earth hotel (the disguise); no year for the prison ship', 'agrees (date none)'),
 'A Good Man Goes to War': (F, 'asteroid Demon\'s Run; no year for it', 'agrees'),
 'The Wedding of River Song': (F, '22 April 2011 frozen time; Area 52 (the Great Pyramid)', 'agrees'),
 'The Doctor, the Widow and the Wardrobe': (F, 'a house in Dorset; Christmas Eve 1938, main action about 1941', 'agrees'),
 'Dinosaurs on a Spaceship': (F, '2367 for the Ark; also 21st-century London, early 20th-century Africa', 'agrees'),
 'The Angels Take Manhattan': (F, 'New York City 2012; 1938 Manhattan', 'agrees'),
 'Journey to the Centre of the TARDIS': (F, 'in space, the Van Baalen salvage ship and the TARDIS; no year', 'agrees (date none)'),
 'Nightmare in Silver': (F, 'Hedgewick\'s World of Wonders on a planet; no year stated', 'agrees (date none)'),
 'The End of Time': (T, 'Earth and Gallifrey, 2009 and 2010', 'agrees'),
 'The Doctor\'s Wife': (T, 'bubble universe and the TARDIS; no year in the field', 'agrees'),
 'The Name of the Doctor': (T, 'the Doctor\'s tomb, Trenzalore; no year', 'agrees (date none)'),
 'The Time of the Doctor': (T, 'Clara Oswald\'s flat, 25 December, 21st century; Trenzalore; no specific year', 'agrees (date none)'),
 'The Good, the Bad and the Alien': (T, 'Nevada, 1861', 'agrees'),
 'The Glamour Chase': (T, 'Shalford Heights, 1936', 'agrees'),
 'Dead of Winter': (T, 'Italy, 1783', 'agrees'),
 'Plague of the Cybermen': (T, 'Klimtenburg, 19th century', 'agrees'),
 'The Forgotten Army': (T, 'New York City, 2010 (Fandom live page: New York and Manhattan, no setting field)', 'agrees: both wikis name New York, not London'),
 'The King\'s Dragon': (T, 'Geath (Fandom live page: the city-state of Geath)', 'agrees: both wikis name Geath, not England'),
 'System Wipe': (T, 'Chicago, 2222 and Parallife (Fandom live page: only the virtual world Parallife, no year)', 'agrees that London is not the setting'),
 'The Underwater War': (T, 'the Cosmic Rover and Hydron (Fandom live page: the same, a spaceship orbiting Hydron)', 'agrees: both wikis name Hydron'),
 'Rain of Terror': (T, 'Xirrinda (Fandom live page: the planet Xirrinda, Ortagon City)', 'agrees: both wikis name Xirrinda'),
 'Shroud of Sorrow': (F, '23 November 1963; Totter\'s Lane revisited; Dallas Morning News (TARDIS.wiki: Dallas, 23 November 1963 and Semtis)', 'partly agrees: both wikis put the main action in Dallas, but the Fandom page also has a Totter\'s Lane (England) revisit, so none is the strict reading; listed for a ruling'),
 'Magic of the Angels': (T, 'London, Summer 2012, Eleventh Doctor (Fandom live page: London, no in-story year, only the 2012 release date)', 'agrees that 2011 is not supported; only TARDIS.wiki states 2012'),
 'The Dalek Generation': (T, 'Gethria, Sunlight 349 and Carthedia; no in-story year (the plot is about 90 years after the main events)', 'DISAGREES with the earlier reading: 349 is the planet Sunlight 349, not a year; corrected to unknown'),
 'Night of the Humans': (T, 'the Gyre, 14 March 250339 (Fandom live page: the Gyre, no year)', 'agrees that 3480 is not supported; the year is 250339, not 2503 (note corrected)'),
 'The Golden Ones': (T, 'Tokyo, 2011 (main setting), UNIT HQ; Eleventh Doctor; Doctor Who Magazine 425 to 428, 2010 (Fandom live page: Tokyo, present day)', 'agrees that 3960 is not supported; our label says DWM 615 to 618 (Alan Barnes), which neither wiki gives for this story: identity of the label listed for a ruling'),
 'Deep Breath': (T, 'London, 1890s (Fandom live page: late Victorian London)', 'not contradicted: our beat is the Eleventh Doctor\'s Trenzalore flashforward scene inside the story, which the setting fields do not cover; left unknown'),
# pass 4 (23 Dec 2026)
 'Bad Night': (T, 'the TARDIS; 2011 is the release year only, no in-story date', 'agrees (date none)'),
 'Supernature': (T, 'Basingstoke, a planet; about 2895 per A History of the Universe', 'agrees (date none kept: the year is the history book\'s reckoning, not stated in the strip)'),
 'Apotheosis': (T, 'a space station meant to be Wembley Stadium; intended 2030', 'agrees (date none, place none)'),
 'The Coming of the Terraphiles': (T, 'PeersTM, Calypso V system; year 51007', 'DISAGREES with the stored ~3600 CE: rating stays none, flagged for Chas'),
 'Death Riders': (T, 'Stanalan asteroid, Torajii system; 33rd century, no year', 'agrees (date low, place none)'),
 'The Kchrusivour Gambit': (T, 'a 23rd-century Earth beach', 'DISAGREES with the stored Pirius Voon planet: place stays none, flagged for Chas'),
 'The Silent Stars Go By': (T, 'the planet Hereafter; year 10,000,675 per AHistory third edition', 'DISAGREES with the stored ~3740: rating stays none, flagged for Chas'),
 'The Cornucopia Caper': (T, 'Cornucopia; 2012', 'agrees on place; the 2012 year is the other wiki\'s only, rating stays none, flagged'),
 'Death Is the Only Answer': (F, 'the TARDIS console room; 18 September 1945 (Einstein)', 'DISAGREES with the stored Oct 2011: date stays none, flagged for Chas'),
 'The Inheritance': (T, 'Earth including Research Rig 6; 54th century, no year', 'agrees (date low, place none)'),
 'Daleks Victorious': (T, 'Medruth; no year', 'agrees (date none)'),
 'The History of the Doctor': (T, '2013 mini-episode; the TARDIS, no location', 'agrees (date none)'),
 'The Beast Below': (F, 'Starship UK; 33rd century (the flares in the 29th)', 'agrees'),
 'The Time of Angels': (F, 'Alfava Metraxis and the Delirium Archive; Church in the 51st century, Archive twelve thousand years later', 'agrees'),
 'The Rebel Flesh': (F, 'an island acid-mining monastery; 22nd century, about 2111', 'agrees'),
 'The Great Detective': (F, 'Victorian era; Bristol is the filming location only', 'partly agrees: Victorian date agrees, London is not confirmed by the other wiki'),
 "Nothing O'Clock": (T, 'London, summer 1984', 'agrees'),
 'Borrowed Time': (T, 'London, 2007; honeymoon in the 55th century', 'agrees'),
 'Judoon Monsoon': (T, 'the planet Betul; 2010 is the release year only', 'partly agrees: a planet, but the other wiki names Betul, not a trading port; place stays low'),
 'Heart of Stone': (T, 'England, 21st century', 'agrees'),
 'The Way Through the Woods': (T, 'Foxton, England; 1917 and 2011', 'partly agrees: England and 2011 agree, the other wiki names Foxton; place stays low'),
 'Touched by an Angel': (T, 'Coventry, Rome, London and Chilbury across 1993-2011; London 2011 included', 'agrees'),
}
NOTRETRIEVED = {'Asylum of the Daleks': F, 'The Rings of Akhaten': F, 'Web in Space': F}
ev = {}
for x in csv.DictReader(open(R + 'unrated_batch12_eleventh_evidence_v1.csv', encoding='utf-8')): ev.setdefault(x['story'], x['source'])
out = [['BT ID', 'legacy beat id', 'story', 'field', 'rating', 'pass (1 rule sweep, 2 hand reading, 3 third pass)', 'first source used', 'second wiki checked 23 Dec 2026', 'what the second wiki gives', 'outcome']]
n = {'checked': 0, 'not retrievable': 0, 'not yet checked': 0}
for r in dec:
    if not r['rating']: continue
    k = (r['beat id'], r['field']); ps = '3' if k in P3 else ('2' if k in P2 else '1')
    first = ev.get(r['story'], r['source family'])
    first = 'TARDIS.wiki' if first.startswith('TARDIS') else ('Tardis Fandom (local dump)' if first.startswith('Tardis') else first)
    if r['story'] in SECOND:
        w, g, o = SECOND[r['story']]; n['checked'] += 1
    elif r['story'] in NOTRETRIEVED:
        w, g, o = NOTRETRIEVED[r['story']], 'page did not load (client error) on 23 Dec 2026', 'not checked: other wiki page not retrievable; stays one wiki'; n['not retrievable'] += 1
    else:
        w, g, o = '', '', 'not yet checked on the other wiki'; n['not yet checked'] += 1
    out.append([REG[r['beat id']]['beat id'], r['beat id'], r['story'], r['field'], r['rating'], ps, first, w, g, o])
with open(R + 'unrated_batch12_two_wiki_audit_v1.csv', 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(out)
print(len(out) - 1, 'rated fields;', n)

# the two corrections (skipped if already applied)
cp = D + 'beat_corrections_v1.csv'
have = {(r[0], r[1]) for r in csv.reader(open(cp, encoding='utf-8'))}
WHY = 'Sonic Sweep batch 12 audit, Eleventh Doctor, pass 3 two-wiki audit (The Dude, 23 Dec 2026: "more than one wiki"): '
rows = []; led = []
if ('NOV-11-NSA15', 'v2.dateRating') in {(r[0], r[1]) for r in csv.reader(open(cp, encoding='utf-8'))} and not any(r[0] == 'NOV-11-NSA15' and 'two-wiki audit' in r[3] for r in csv.reader(open(cp, encoding='utf-8'))):
    why = WHY + 'the earlier none rested on the year 349, which is the planet Sunlight 349; TARDIS.wiki gives Gethria, Sunlight 349 and Carthedia with no in-story year, so nothing contradicts the stored label and the date is unknown again'
    note = '23 Dec 2026: two-wiki audit (TARDIS.wiki setting page and the Tardis Fandom page) corrected a misread: the earlier none rested on 349, which is the planet Sunlight 349, not a year. No in-story year is given, so the date goes back to unknown; the stored value was not changed. Step: sweep.'
    rows += [['NOV-11-NSA15', 'v2.dateRating', json.dumps('unknown'), why], ['NOV-11-NSA15', 'v2.dateRatingReview', json.dumps(note), why]]
    led.append(['The Dalek Generation', 'NOV-11-NSA15', 'date', '~3890 CE (BBC NSA #15 — Clara Oswald)', 'two-wiki audit: 349 is the planet Sunlight 349, not a year; no in-story year on either wiki', 'TARDIS.wiki and Tardis Fandom pages (one source family)', 'corrected: rating none withdrawn, date unknown again (unrated batch 12, pass 3 audit)'])
if not any(r[0] == 'NOV-11-NSA02' and 'two-wiki audit' in r[3] for r in csv.reader(open(cp, encoding='utf-8'))):
    why = WHY + 'the year the wiki gives is 250339 (14 March 250339), not 2503 as the earlier note said; rating none unchanged'
    note = '22 Dec 2026: looked at the Tardis Wiki (local dump) page; corrected 23 Dec 2026 after the two-wiki audit (TARDIS.wiki setting page and the Tardis Fandom page, one source family): the setting gives the Gyre on 14 March 250339 (the earlier note read this as 2503); the stored year 3480 is not supported; the stored value was not changed. Flagged: the source disagrees with the stored value, listed for a separate decision. Step: sweep.'
    rows += [['NOV-11-NSA02', 'v2.dateRatingReview', json.dumps(note), why]]
    led.append(['Night of the Humans', 'NOV-11-NSA02', 'date', '~3480 CE (BBC NSA #02)', 'two-wiki audit: the year is 250339, not 2503; stored 3480 not supported', 'TARDIS.wiki and Tardis Fandom pages (one source family)', 'held: wiki disagrees with the stored value (rating none, flagged); note corrected'])
with open(cp, 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
with open(R + 'story_evidence_ledger_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(led)
# decisions CSV: keep it equal to the data
path = R + 'unrated_batch12_eleventh_decisions_v1.csv'
rows_ = list(csv.reader(open(path, encoding='utf-8'))); head = rows_[0]
for r in rows_[1:]:
    if r[0] == 'NOV-11-NSA15' and r[3] == 'date' and r[5]:
        r[5] = ''; r[8] = 'two-wiki audit (23 Dec 2026): 349 is the planet Sunlight 349, not a year; neither wiki gives an in-story year, so the date is unknown again'; r[9] = 'skipped: no year on the page'; r[10] = ''
    if r[0] == 'NOV-11-NSA02' and r[3] == 'date' and r[5]:
        r[8] = 'Night of the Humans (novel) states 250339 (14 March 250339), not 3480; stored year not supported (two-wiki audit 23 Dec 2026: TARDIS.wiki gives the year, the Tardis Fandom page gives none)'
with open(path, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows_)
