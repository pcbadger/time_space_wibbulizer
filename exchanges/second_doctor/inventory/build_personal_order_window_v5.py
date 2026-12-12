"""Personal order window v5 = v4 + The Dude 23:39: The Juror's Story (P38-0001) is multi-Doctor but the Second Doctor travels without a companion, so it goes to Season 6B (consistent with the 23:36 ruling and the Solo scope). Where's the Doctor? (CM35-0015) is an anthology of untitled stories, each with a different Doctor in different times and places, so it is NOT a shared multi-Doctor story and stays out of 6B; its Cyberfactory / c.2300 owner evidence and carried holds are unchanged. v4 untouched. Research only."""
import csv
W = list(csv.DictReader(open('personal_order_window_v4.csv', encoding='utf-8')))
for w in W:
    w['previous_band_v4'] = w['band_v2']
    if w['source_id'] == 'P38-0001':
        w['band_v2'] = 'F Season 6B block (after The War Games, before the regeneration)'
        w['band_kind'] = 'owner ruling (The Dude 23:36 + 23:39): multi-Doctor story, Second Doctor without a companion'
        w['band_basis'] = 'page lists five Doctors; Second Doctor travels solo; previous band kept for reference'; w['season6b_flag'] = 'applied'
    if w['source_id'] == 'CM35-0015':
        w['band_basis'] = "anthology of untitled stories, each with a different Doctor in different times and places (The Dude 23:39); not a shared multi-Doctor story; stays out of 6B; Second Doctor's own untitled story has no established time or place beyond owner evidence"
        w['season6b_flag'] = 'not_applicable_anthology'
f = list(W[0].keys())
with open('personal_order_window_v5.csv', 'w', encoding='utf-8', newline='') as o:
    x = csv.DictWriter(o, fieldnames=f, lineterminator='\n'); x.writeheader(); x.writerows(W)
print(sum(w['season6b_flag'] == 'applied' for w in W), len(W))
