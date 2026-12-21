"""Research batch 2d (21 Dec 2026): The Nightmare Fair (S23-PLAN-1). Tardis Wiki (infobox, Blackpool 1986) and TARDIS.wiki (infobox Blackpool, 1986, also stated in the publisher summary and plot part one) agree; our value was an unrated planning placeholder (~3730).
Two wikis share ancestry, so confidence is medium. Run from a repo worktree."""
import csv, json
D = 'docs/eyespider_combined_list/'
bid = 'S23-PLAN-1'
why = 'Research batch 2d (21 Dec 2026): Tardis Wiki and TARDIS.wiki both give Blackpool, 1986 (TARDIS.wiki repeats the year in the publisher summary and plot part one); replaces an unrated planning placeholder'
rows = [[bid, 'year', 1986, why], [bid, 'yearLabel', json.dumps('1986 CE (Tardis Wiki and TARDIS.wiki infobox setting: Blackpool, 1986)'), why], [bid, 'dateConfidence', json.dumps('medium'), why],
        [bid, 'v2.dateStatus', json.dumps('researched: two wikis'), why], [bid, 'v2.dateSource', json.dumps('Tardis Wiki and TARDIS.wiki infobox setting "Blackpool, 1986"; replaces a planning placeholder'), why],
        [bid, 'v2.datePrecision', json.dumps('year'), why], [bid, 'v2.dateBeforeCorrection', json.dumps('3730 ~3730 CE (Planned S23 #1)'), why]]
with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(rows)
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
for r in old:
    if len(r) > 6 and r[1] == bid: r[2:7] = ['date+place', '~3730 (planned S23 #1)', 'Blackpool, 1986 (Tardis Wiki and TARDIS.wiki infoboxes; TARDIS.wiki also in publisher summary and plot)', 'Tardis Wiki + TARDIS.wiki (both checked)', 'applied in research batch 2d (PR 118); transcript has no year']
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old)
