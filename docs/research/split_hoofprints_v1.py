"""Split of The Devil's Hoofprints (Third Doctor audio, BF 3DA 8; host V2-THIRDD-0410), 21 Dec 2026, under The Dude's multi-setting rule (rule 5).
Settings (Tardis Wiki infobox and TARDIS.wiki both: "Exley St Michael's, 1970s and 9 February 1855"): the 1970s Dewer Tor Superconductivity Laboratory (the Doctor, Sarah and the Brigadier open here in part one; the Brigadier stays here) and 9 February 1855 (the Doctor and Sarah, parts one to four).
Host beat = the opening 1970s setting. The 1970s date is narrowed by the companion rule (The Dude 21 Dec 14:00: Sarah Jane with the Third Doctor, and the Brigadier, 1973 to 1974; inference, medium). 1855: 9 February 1855 is the date on both wikis.
Cast copied from the host beat, not scene-checked. England has no named county: y 3.5 is the median England band (the same placement as the other plain "England" beats). Run from a repo worktree before a build."""
import csv, json
D = 'docs/eyespider_combined_list/'
H = 'V2-THIRDD-0410'
why = "Devil's Hoofprints split (The Dude's multi-setting rule): host beat is the opening 1970s setting, the Dewer Tor Superconductivity Laboratory; the 1970s year is narrowed by the Sarah Jane and Brigadier cast (The Dude 21 Dec 2026 14:00: companion is a strong indicator for the Third Doctor and the 1970s, stronger with UNIT personnel), an inference from the wiki setting '1970s'"
vals = [('year', 1973.5), ('yearLabel', '1973 to 1974 (midpoint; inferred from the cast; wiki infobox setting "Exley St Michael\'s, 1970s")'), ('dateConfidence', 'medium'),
        ('v2.dateStatus', 'researched: wiki decade, narrowed by the cast (inferred)'),
        ('v2.dateSource', 'Wiki setting "1970s" (Tardis Wiki and TARDIS.wiki, setting segment of "Exley St Michael\'s, 1970s and 9 February 1855") narrowed by Sarah Jane and the Brigadier in the cast list; an inference from the companion era, not a stated date; replaces an interpolated 2444'),
        ('v2.yearFrom', 1973), ('v2.yearTo', 1974), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', '2444.0 ~2444 (inferred, not a story date) (interpolated)'),
        ('location', 'Dewer Tor Superconductivity Laboratory, Exley St Michael\'s, England (1970s)'), ('y', 3.5), ('locationConfidence', 'researched, wiki and plot summary'),
        ('v2.locationStatus', 'researched: wiki'), ('v2.locationSource', "Tardis Wiki infobox 'Exley St Michael's' and plot summary (Dewer Tor Superconductivity Lab); TARDIS.wiki agrees; the village has no named county, so England's median band y 3.5")]
rows = [[H, f, json.dumps(v) if isinstance(v, (str, list)) else v, why] for f, v in vals]
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = D + 'split_beats_v1.json'
sp = json.load(open(p, encoding='utf-8'))
assert not any(s['host'] == H for s in sp)
sp.append({
 "host": H, "n": 20, "title": "The Devil's Hoofprints", "location": "Exley St Michael's, England (9 February 1855)", "y": 3.5, "year": 1855.11,
 "yearLabel": "9 February 1855 CE (wiki infobox setting segment \"9 February 1855\")", "band basis": "same place as the other plain England beats (median y of the main band)",
 "setting": "Exley St Michael's, 1970s and 9 February 1855", "source": "Tardis-20261214093326.xml rev 3832947", "page": "The Devil's Hoofprints (audio story)", "tier": "doctor+title+media",
 "dateConfidence": "high", "locationConfidence": "pass 5 split (fan wiki)", "datePrecisionForced": "day",
 "note": "The Devil's Hoofprints is one story with two settings (Tardis Wiki and TARDIS.wiki infobox and plot summary agree), one beat per setting under The Dude's multi-setting rule. 9 February 1855: the Doctor and Sarah spend most of the story here (the Great Devon snowfall, Dewer Tor, Hexworthy Hall, the Wild Hunt), parts one to four. The Brigadier stays in the 1970s laboratory. Cast copied from the host beat and not scene-checked; the Brigadier is not in this setting."})
json.dump(sp, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
open(p, 'a').write('\n') if False else None
print('host corrections', len(rows), 'splits now', len(sp))
