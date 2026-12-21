"""Two Thirteenth Doctor lockdown short stories, The Dude, 21 Dec 2026 18:59: "Press Play: TARDIS in vortex, no time or places refs, solo. The Simple Things:
London 1896 with Graham, Ryan, Yaz and Draconians". Press Play (NOV-13-LD02a): location Time Vortex (TARDIS), companions Solo (was Graham, Ryan and Yaz from the old list);
no time reference exists, so the April 2020 release month stays only as a plotting position and is labelled as not a story date. The Simple Things (NOV-13-LD02b): London, 1896,
stated by The Dude (was the Tardis Wiki year 1896 with a Sheffield location); cast Graham, Ryan, Yaz and the Draconians were already recorded and are unchanged. Run from a repo worktree before a build."""
import csv, json
D = 'docs/eyespider_combined_list/'
beats = {b['id']: b for b in json.load(open('data/doctor_13.json'))['beats']}
rows = []
def add(bid, vals, why):
    rows.extend([[bid, f, json.dumps(v) if isinstance(v, str) else v, why] for f, v in vals])
w1 = 'The Dude, 21 Dec 2026 18:59 (stated): "Press Play: TARDIS in vortex, no time or places refs, solo"; not scene-checked against the text'
a = beats['NOV-13-LD02a']
add('NOV-13-LD02a', [('location', 'Time Vortex \u2014 TARDIS'), ('locationConfidence', 'sourced'), ('v2.locationStatus', 'sourced'),
     ('v2.locationSource', 'The Dude, 21 Dec 2026 18:59 (stated: the TARDIS in the vortex, no place reference); y unchanged, the Vortex placement'),
     ('companions', 'Solo'), ('friends', ''),
     ('yearLabel', 'undated: the story has no time reference (The Dude, 21 Dec 2026); plotted at its April 2020 release month, not a story date'),
     ('dateConfidence', 'interpolated'), ('v2.dateStatus', 'interpolated'),
     ('v2.dateSource', 'The Dude, 21 Dec 2026 18:59: no time reference in the story; the April 2020 release month is kept only as a plotting position')], w1)
w2 = 'The Dude, 21 Dec 2026 18:59 (stated): "The Simple Things: London 1896 with Graham, Ryan, Yaz and Draconians"; replaces the wiki year with an owner-stated date and the Sheffield location; not scene-checked'
b = beats['NOV-13-LD02b']
add('NOV-13-LD02b', [('yearLabel', '1896 CE (The Dude, stated: London, 1896; matches the Tardis Wiki infobox year)'), ('dateConfidence', 'high'), ('v2.dateStatus', 'ruling'),
     ('v2.dateSource', 'The Dude, 21 Dec 2026 18:59 (stated: London, 1896); the Tardis Wiki infobox gives the same year'), ('v2.datePrecision', 'year'),
     ('location', 'London, England (1896)'), ('y', 1.4), ('locationConfidence', 'sourced'), ('v2.locationStatus', 'sourced'),
     ('v2.locationSource', 'The Dude, 21 Dec 2026 18:59 (stated: London); y 1.4 is the gazetteer value for central London')], w2)
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
led = [['Press Play', 'NOV-13-LD02a', 'date', '%s %s' % (a['year'], a['yearLabel']), 'The Dude: TARDIS in the vortex, no time or place reference, solo', 'The Dude (stated); neither wiki checked', 'applied (The Dude, 21 Dec 2026)'],
       ['The Simple Things', 'NOV-13-LD02b', 'date', '%s %s' % (b['year'], b['yearLabel']), 'The Dude: London, 1896, Graham, Ryan, Yaz and Draconians', 'The Dude (stated); the Tardis Wiki infobox year agrees', 'applied (The Dude, 21 Dec 2026)']]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(rows), 'correction rows')
