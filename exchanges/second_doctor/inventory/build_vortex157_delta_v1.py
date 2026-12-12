"""Evidence delta v1 from Chas 7641186438 (indexed excerpt of Vortex 157 p16, relayed by Chas; I could not fetch the PDF). Writes:
vortex157_evidence_delta_v1.csv, personal_order_window_v9.csv (row577 only), cast_draft_v5.csv (rows 577, 578 only). v4/v8 and the raw Vortex check untouched."""
import csv
D = 'D Jamie and Victoria (The Evil of the Daleks to Fury from the Deep)'
rows = list(csv.DictReader(open('personal_order_window_v8.csv', encoding='utf-8')))
for r in rows:
    if r['source_id'] == 'row577':
        r['cohort_window'] = D; r['cohort_code'] = 'D'; r['band_v2'] = D; r['companions_found'] = 'Jamie; Victoria unknown (not guessed)'
        r['band_kind'] = 'relative candidate: author George Mann sets the story soon after The Evil of the Daleks (Vortex 157 excerpt relayed by Chas; not read by me); no exact date; not E from box ensemble'
        r['band_basis'] = 'Chas 7641186438; secondary; INFERRED'; r['previous_band_v6'] = r['previous_band_v6']
    if r['source_id'] == 'row578':
        r['band_basis'] = r['band_basis']
fn = list(rows[0].keys())
with open('personal_order_window_v9.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fn, lineterminator='\n'); w.writeheader(); w.writerows(rows)
C = list(csv.DictReader(open('cast_draft_v4.csv', encoding='utf-8')))
for r in C:
    if r['source_id'] == 'row577':
        r['cohort_code'] = 'D'; r['effective_story_carry'] = r['tracked_friends_carried'] = 'Jamie McCrimmon'
        r['held_for_review_not_carried'] = 'Zoe Heriot (held: box ensemble only); Victoria Waterfield (unknown, not guessed)'
        r['v3_change'] = 'v5: window relative D candidate (George Mann: soon after Evil of the Daleks); Zoe stays held; Victoria unknown'
    if r['source_id'] == 'row578':
        r['effective_story_carry'] = r['tracked_friends_carried'] = 'Jamie McCrimmon; Zoe Heriot'
        r['held_for_review_not_carried'] = ''
        r['evidence_kind'] = 'publisher magazine excerpt (Vortex 157 p16, relayed by Chas; not read by me): Phantom Piper reunites Jamie and Zoe; story-level candidate, not confirmed same Doctor beat'
        r['v3_change'] = 'v5: Zoe restored as story-level evidenced candidate per Chas 7641186438'
with open('cast_draft_v5.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(C[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(C)
with open('vortex157_evidence_delta_v1.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['source_id', 'story_title', 'evidence', 'source', 'effect', 'status'])
    w.writerow(['row578', 'The Phantom Piper', 'Phantom Piper specifically reunites Jamie and Zoe; writer Martin Day discusses Zoe/Jamie focus', 'Vortex 157 p16 (indexed excerpt relayed by Chas 7641186438; PDF fetch failed for both)', 'Zoe restored as story-level candidate in cast_draft_v5 (not confirmed same Doctor beat)', 'secondary, INFERRED, not verified'])
    w.writerow(['row577', 'The Death of the Daleks', 'author George Mann sets the Second Doctor and Jamie story soon after The Evil of the Daleks', 'Vortex 157 (same relay)', 'personal_order_window_v9: relative D candidate, no exact date; Zoe stays held; Victoria unknown not guessed', 'secondary, INFERRED, not verified'])
