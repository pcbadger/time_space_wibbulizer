"""v10 = v9 + row1241 The Light at the End: The Dude (22:13) bearing that the Second Doctor location is quite likely the same as the other Doctors' beats of the same story. Applied as INFERRED, low-to-medium: Totton, Hampshire (Bob Dovie's home), 23 Nov 1963, shared story location, plus the Eighth Doctor beat's 1963 time-vortex anchor noted. A bearing, not a ruling; not verified; Second Doctor scene-level presence per scene unread; no coordinates; transport unknown. v9 untouched."""
import csv, collections
r = list(csv.DictReader(open('location_class_v9.csv', encoding='utf-8')))
for x in r:
    if x['source_id'] == 'row1241':
        x.update(location="Totton, Hampshire (Bob Dovie's home), 23 Nov 1963: shared story location; the Eighth Doctor beat of the same story is at a 1963 time-vortex anchor",
                 location_class='stated_place', location_basis='INFERRED (The Dude 22:13 bearing): same story, other Doctors share the location; listing synopsis says all Doctors are drawn to Bob Dovie\'s home on 23 Nov 1963',
                 inference_confidence='low-medium', candidate_setting_not_applied='',
                 note='inferred from other incarnations\' beats of the same story; Second Doctor appears in the First Doctor\'s TARDIS per listing synopsis; per-scene presence unread; not verified; carried multi-Doctor hold stays',
                 evidence_scope='listing synopsis plus other Doctors\' beats (secondary), not verified')
w = csv.DictWriter(open('location_class_v10.csv', 'w', encoding='utf-8', newline=''), fieldnames=list(r[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(r)
print(len(r), collections.Counter(x['location_class'] for x in r))
