"""Research batch 2h (21 Dec 2026): Third Doctor stories whose wiki setting is the generic "1970s", narrowed by the companion and UNIT personnel in the wiki cast list.
The Dude, 21 Dec 14:00: "Inferring the date from the companion is a strong indicator only in the case of the third doctor and the 1970s. It's even stronger if there are other UNIT personnel."
Era brackets (the companion's years with the Third Doctor, as ranges): Liz Shaw 1970 to 1971; Jo Grant 1971 to 1973; the Brigadier alone, with no regular companion, 1970 to 1975 (the whole Third Doctor era).
Status "researched: wiki decade, narrowed by the cast (inferred)" (the editor treats a named source plus a researched status as a sourced range, so the rating is kept): the wiki gives the decade (both wikis, same setting) and the cast narrows it, so this is an inference, not a stated date. Confidence: companion and other UNIT personnel together = medium; one indicator = low.
Held out for the two-wiki check: Intelligence For War (TARDIS.wiki gives no decade), Storm of the Horofax (TARDIS.wiki page could not be read) and AWOL (TARDIS.wiki gives "20th century", Tardis Wiki "1970s": the wikis differ). Held out: multi-setting stories (The Devil's Hoofprints, Numb, Who's Who?, The Children of the Future) and stories with no companion or UNIT in the cast list. Sarah Jane stories are held with the multi-setting ones (none left single-setting). Run from a repo worktree after a build."""
import csv, json, glob
D = 'docs/eyespider_combined_list/'
LIZ, JO, ALL = (1970, 1971), (1971, 1973), (1970, 1975)
R = {  # id: (range, confidence, cast evidence)
 'V2-THIRDD-0004': (LIZ, 'medium', 'Liz Shaw with the Brigadier and Lethbridge-Stewart'),
 'V2-THIRDD-0082': (JO, 'low', 'Jo Grant'),
 'V2-THIRDD-0092': (JO, 'low', 'Jo Grant'),
 'V2-THIRDD-0188': (JO, 'medium', 'Jo Grant with Benton and the Brigadier'),
 'V2-THIRDD-0154': (JO, 'medium', 'Jo Grant with Benton and the Brigadier'),
 'V2-THIRDD-0167': (JO, 'medium', 'Jo Grant with Yates'),
 'V2-THIRDD-0174': (JO, 'medium', 'Jo Grant with Benton, Yates and the Brigadier'),
 'V2-THIRDD-0010': (ALL, 'low', 'the Brigadier (no regular companion)'),
 'V2-THIRDD-0059': (ALL, 'low', 'the Brigadier (no regular companion)'),
 'V2-THIRDD-0322': (ALL, 'low', 'the Brigadier (no regular companion)'),
}
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
rows, led = [], []
for bid, ((lo, hi), conf, ev) in R.items():
    b = beats[bid]; v = b['v2']; mid = lo / 2 + hi / 2
    assert v.get('dateStatus') == 'interpolated', bid
    why = 'Research batch 2h (The Dude, 21 Dec 2026 14:00: the companion is a strong indicator for the Third Doctor and the 1970s, stronger with other UNIT personnel): wiki setting 1970s, narrowed to %d to %d by the cast (%s); plotted at the midpoint' % (lo, hi, ev)
    before = '%s %s (interpolated)' % (b['year'], b['yearLabel'])
    vals = [('year', mid), ('yearLabel', '%d to %d (midpoint; inferred from the cast)' % (lo, hi)), ('dateConfidence', conf), ('v2.dateStatus', 'researched: wiki decade, narrowed by the cast (inferred)'),
            ('v2.dateSource', 'Wiki setting "1970s" (Tardis Wiki, TARDIS.wiki agrees) narrowed by the cast list: %s; an inference from the companion era, not a stated date' % ev),
            ('v2.yearFrom', lo), ('v2.yearTo', hi), ('v2.datePrecision', 'range'), ('v2.dateBeforeCorrection', before)]
    for f, val in vals: rows.append([bid, f, json.dumps(val), why])
    led.append([b['title'], bid, 'date', before, 'wiki "1970s", cast: %s, range %d to %d (inferred)' % (ev, lo, hi), 'Tardis Wiki + TARDIS.wiki setting; companion/UNIT era (The Dude 21 Dec 14:00)', 'applied in research batch 2h'])
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
ids = set(R)
old = [r for r in old if not (len(r) > 6 and r[1] in ids and r[2] == 'date')]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(R), 'beats,', len(rows), 'correction rows')
