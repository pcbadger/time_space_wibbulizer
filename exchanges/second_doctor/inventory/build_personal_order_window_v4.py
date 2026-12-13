"""Personal order window v4 = v3 + owner ruling (The Dude, 11 Dec 2026, 23:36): put all remaining multi-Doctor stories in Season 6B. v3 untouched. Applied to the 7 keys where the repo evidence shows other Doctors in the story with the Second Doctor present: P31-0430 The Glass Princess, row1241 The Light at the End, row49 The Annihilators, row92 Return to Telos, row586 The Heartless Sea, row1496 Rendition, GL05-0003 Doctor Who: Legacy. Not applied (flagged for The Dude): P38-0001 The Juror's Story (multi-Doctor page but an earlier owner ruling scopes it Solo), P31-0872 The Farmer's Story (Repercussions anthology, no other-Doctor evidence read), row1747 The Houseguest (no other Doctor evidenced), row570 Dumb Waiter (crossover frame not admitted), CM01-0129 and P55-0003 Daleks Invade Zaos (shared story means one plot with two IDs, not multi-Doctor), CM35-0015 Where's the Doctor? (unresolved). Band means the Second Doctor's personal order block after The War Games and before the regeneration (build_guide 7.2); order inside the block is not exact; the previous band is kept as reference only. Research only."""
import csv
RULED = ['P31-0430', 'row1241', 'row49', 'row92', 'row586', 'row1496', 'GL05-0003']
W = list(csv.DictReader(open('personal_order_window_v3.csv', encoding='utf-8')))
assert all(any(w['source_id'] == k for w in W) for k in RULED), [k for k in RULED if not any(w['source_id'] == k for w in W)]
for w in W:
    w['previous_band_v3'] = w['band_v2']
    if w['source_id'] in RULED:
        w['band_v2'] = 'F Season 6B block (after The War Games, before the regeneration)'; w['band_kind'] = 'owner ruling (The Dude 23:36): all remaining multi-Doctor stories in Season 6B'
        w['band_basis'] = 'multi-Doctor story with the Second Doctor present; previous band kept for reference'; w['season6b_flag'] = 'applied'
w0 = list(W[0].keys())
with open('personal_order_window_v4.csv', 'w', encoding='utf-8', newline='') as f:
    x = csv.DictWriter(f, fieldnames=w0, lineterminator='\n'); x.writeheader(); x.writerows(W)
print(sum(1 for w in W if w['season6b_flag'] == 'applied'), len(W))
